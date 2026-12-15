#!/usr/bin/env python3
"""Zero-CAIN-import verifier for RSI-PRIM-33."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import pathlib
import shutil
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"

BASE = {"sum": lambda x: sum(x), "len": lambda x: len(x),
        "sum_sq": lambda x: sum(v * v for v in x),
        "max": lambda x: max(x) if x else 0, "min": lambda x: min(x) if x else 0,
        "range": lambda x: (max(x) - min(x)) if x else 0}


def ev_expr(expr, x):
    prod = 1
    for tok in expr.split("*"):
        tok = tok.strip()
        if not tok:
            continue
        if "//" in tok:
            a, b = tok.strip("()").split("//", 1)
            va, vb = BASE[a](x), BASE[b](x)
            prod *= int(va) // int(vb) if vb else 0
        else:
            prod *= BASE[tok](x)
    return prod


def ev_program(p, x):
    k = p.get("kind", "monomial")
    if k == "monomial":
        return ev_expr(p["expr"], x)
    if k == "linear":
        return int(sum(int(c) * ev_expr(e, x) for e, c in p["terms"]))
    raise ValueError(k)


def matches(p, pairs):
    try:
        return all(ev_program(p, x) == y for x, y in pairs)
    except Exception:
        return False


def sign_test(w, l):
    n = w + l
    if n == 0:
        return 1.0
    return min(1.0, 2.0 * sum(math.comb(n, i) for i in range(min(w, l) + 1)) / 2 ** n)


def aggregate(rows):
    out = {}
    for arm, ms in rows.items():
        out[arm] = {
            "solve_rate": sum(m["solve_rate"] for m in ms) / len(ms),
            "ops_per_task": sum(m["ops_per_task"] for m in ms) / len(ms),
            "false_alarm_rate": sum(m["false_alarm_rate"] for m in ms) / len(ms),
            "detections": sum(len(m.get("detections", [])) for m in ms) / len(ms),
            "false_positives": sum(m["false_positives"] for m in ms) / len(ms),
            "n": len(ms),
        }
    return out


def check_prereg(study, errors):
    pre = json.loads((study / "PRIM33_PREREGISTRATION.json").read_text())
    payload = dict(pre)
    stored = payload.pop("prereg_payload_sha256", None)
    calc = hashlib.sha256(json.dumps(payload, sort_keys=True,
                                     separators=(",", ":")).encode()).hexdigest()
    if stored != calc:
        errors.append({"issue": "prereg payload hash mismatch"})
    return stored == calc, pre


def check_source(pre, errors):
    repo = HERE.parent
    ok = True
    for p, h in pre.get("code_hashes", {}).items():
        fp = repo / p
        if fp.exists():
            got = hashlib.sha256(fp.read_bytes()).hexdigest()
            if got != h:
                ok = False
                errors.append({"issue": f"source hash mismatch {p}"})
    return ok


def check_aggregates(results, rows, errors):
    for fam in ("hold", "indep", "s5"):
        rec = aggregate(rows[fam])
        for arm, stored in results["aggregates"][fam].items():
            for k in ("solve_rate", "ops_per_task", "false_alarm_rate",
                      "detections", "false_positives"):
                if abs(rec[arm][k] - stored[k]) > 1e-9:
                    errors.append({"issue": f"aggregate mismatch {fam}.{arm}.{k}",
                                   "recomputed": rec[arm][k], "stored": stored[k]})


def check_paired(results, rows, errors):
    for fam, key in (("hold", "hold_solve_AW_vs_S2"),
                     ("indep", "indep_solve_AW_vs_S2"),
                     ("s5", "s5_solve_AW_vs_S2"),
                     ("s5", "s5_solve_AW_vs_global128")):
        b_arm = "S2_DEFAULT" if key.endswith("S2") else "T3DR_GLOBAL128"
        a, b = rows[fam]["AW"], rows[fam][b_arm]
        w = l = t = 0
        for x, y in zip(a, b):
            if x["solve_rate"] > y["solve_rate"]:
                w += 1
            elif x["solve_rate"] < y["solve_rate"]:
                l += 1
            else:
                t += 1
        s = results["paired"][key]
        if (w, l, t) != (s["wins"], s["losses"], s["ties"]):
            errors.append({"issue": f"paired mismatch {key}", "recomputed": [w, l, t],
                           "stored": [s["wins"], s["losses"], s["ties"]]})


def check_fp(study, results, errors):
    p = HERE.parent / "CAIN42_RSI_PRIM32_COVERAGE_HARD_BUDGET_2026-12-13" / "PRIM32_FAILURE_TASKS.json"
    if p.exists():
        for d in json.loads(p.read_text()):
            t = d["task"]
            prog = d["spurious_linear_program"]
            if not matches(prog, t["train"] + t["test"]):
                errors.append({"issue": "spurious linear no longer fits visible"})
            if matches(prog, t["hidden_eval"]):
                errors.append({"issue": "spurious linear unexpectedly generalizes"})
    if not all(not r["fp"] for r in results["fp_probe"]):
        errors.append({"issue": "failure probe has a false positive"})


def check_gates(results, errors):
    a = results["aggregates"]
    h, i, s = a["hold"], a["indep"], a["s5"]

    def ok(a1, b1, margin, fa_gain):
        return (a1["solve_rate"] >= b1["solve_rate"] - margin
                and (a1["false_alarm_rate"] <= b1["false_alarm_rate"] - fa_gain
                     or a1["solve_rate"] >= b1["solve_rate"] + 0.02))
    h1 = ok(h["AW"], h["S2_DEFAULT"], 0.01, 0.05)
    h2 = ok(i["AW"], i["S2_DEFAULT"], 0.02, 0.05)
    h3 = ok(s["AW"], s["S2_DEFAULT"], 0.02, 0.05)
    h4 = (s["AW"]["solve_rate"] >= s["T3DR_GLOBAL128"]["solve_rate"] + 0.05
          or (abs(s["AW"]["solve_rate"] - s["T3DR_GLOBAL128"]["solve_rate"]) <= 0.01
              and s["AW"]["false_alarm_rate"]
              <= s["T3DR_GLOBAL128"]["false_alarm_rate"] - 0.05))
    h5 = all(not r["fp"] for r in results["fp_probe"])
    rec = {"H1_preserve_S1S2": h1, "H2_independent_S3": h2, "H3_new_S5": h3,
           "H4_recover_vs_global128": h4, "H5_fp_probe": h5}
    if rec != results["decision"]["gates"]:
        errors.append({"issue": "gate decision mismatch", "recomputed": rec,
                       "stored": results["decision"]["gates"]})


def verify(study):
    errors = []
    ok_pre, pre = check_prereg(study, errors)
    ok_src = check_source(pre, errors)
    results = json.loads((study / "PRIM33_RESULTS.json").read_text())
    rows = json.loads((study / "PRIM33_ROWS.json").read_text())
    if results.get("external_replications") != 0:
        errors.append({"issue": "external_replications must be 0"})
    if results.get("status_line") != STATUS:
        errors.append({"issue": "status line changed"})
    check_aggregates(results, rows, errors)
    check_paired(results, rows, errors)
    check_fp(study, results, errors)
    check_gates(results, errors)
    checks = {"prereg_payload_hash": ok_pre, "source_hashes": ok_src,
              "aggregates_recomputed": not any("aggregate" in e["issue"] for e in errors),
              "paired_recomputed": not any("paired" in e["issue"] for e in errors),
              "failure_cases_verified": not any("spurious" in e["issue"] or
                                                "failure probe" in e["issue"] for e in errors),
              "gates_recomputed": not any("gate decision" in e["issue"] for e in errors),
              "external_replications_zero": results.get("external_replications") == 0,
              "status_line": results.get("status_line") == STATUS}
    return {"schema": "cain42.rsi_prim33.offline_verify.v1", "checks": checks,
            "errors": errors, "n_errors": len(errors),
            "verified": all(checks.values()) and not errors}


def tamper(study):
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="prim33tamper_"))
    names = ("PRIM33_PREREGISTRATION.json", "PRIM33_RESULTS.json", "PRIM33_ROWS.json")
    cases = []
    try:
        for n in names:
            shutil.copy(study / n, tmp / n)
        p = tmp / "PRIM33_PREREGISTRATION.json"
        d = json.loads(p.read_text()); d["hypotheses"]["H1_preserve_S1S2"] += " "
        p.write_text(json.dumps(d)); cases.append(("T1_prereg_edit", verify(tmp)["verified"]))
        shutil.copy(study / "PRIM33_PREREGISTRATION.json", p)
        p = tmp / "PRIM33_RESULTS.json"
        d = json.loads(p.read_text()); d["aggregates"]["s5"]["AW"]["solve_rate"] += 0.1
        p.write_text(json.dumps(d)); cases.append(("T2_aggregate_edit", verify(tmp)["verified"]))
        shutil.copy(study / "PRIM33_RESULTS.json", p)
        p = tmp / "PRIM33_RESULTS.json"
        d = json.loads(p.read_text()); d["fp_probe"][0]["fp"] = True
        p.write_text(json.dumps(d)); cases.append(("T3_fp_flag", verify(tmp)["verified"]))
        shutil.copy(study / "PRIM33_RESULTS.json", p)
        p = tmp / "PRIM33_RESULTS.json"
        d = json.loads(p.read_text()); d["external_replications"] = 1
        p.write_text(json.dumps(d)); cases.append(("T4_forged_replication", verify(tmp)["verified"]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    out = [{"id": n, "caught": not v} for n, v in cases]
    return {"schema": "cain42.rsi_prim33.tamper_tests.v1", "total": len(out),
            "caught": sum(c["caught"] for c in out),
            "all_caught": all(c["caught"] for c in out), "cases": out}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--study-dir", default=str(HERE))
    ap.add_argument("--tamper-test", action="store_true")
    args = ap.parse_args()
    study = pathlib.Path(args.study_dir)
    out = verify(study)
    print(json.dumps(out, indent=1))
    if args.tamper_test:
        t = tamper(study)
        (study / "TAMPER_TEST_RESULTS.json").write_text(json.dumps(t, indent=1) + "\n")
        print(json.dumps(t, indent=1))
    if not out["verified"]:
        sys.exit(1)
    print("PRIM33 VERIFIED")


if __name__ == "__main__":
    main()
