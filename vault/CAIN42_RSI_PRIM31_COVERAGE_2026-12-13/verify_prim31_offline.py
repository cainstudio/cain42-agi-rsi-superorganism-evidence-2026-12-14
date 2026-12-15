#!/usr/bin/env python3
"""Zero-CAIN-import verifier for RSI-PRIM-31.

Checks the frozen preregistration, recomputes controller aggregates and paired
tests from the raw per-stream rows, replays every sub-invention program on
regenerated D4 new-factor-pair tasks, recomputes the gate decisions, and runs
adversarial tamper tests.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import pathlib
import random
import shutil
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"

BASE = {
    "sum": lambda x: sum(x), "len": lambda x: len(x),
    "sum_sq": lambda x: sum(v * v for v in x),
    "max": lambda x: max(x) if x else 0, "min": lambda x: min(x) if x else 0,
    "range": lambda x: (max(x) - min(x)) if x else 0,
}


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
    if k == "compose":
        v = ev_program(p["inner"], x)
        op = p["op"]
        if op == "AFF":
            return v * v + v
        if op == "SQ":
            return v * v
        if op == "ADD":
            return v + ev_expr(p["u"], x)
        if op == "MUL":
            return v * ev_expr(p["u"], x)
        if op == "NEST2":
            return v * v * ev_expr(p["u"], x)
        raise ValueError(op)
    if k == "primitive":
        raise ValueError("primitive replay not needed for PRIM-31 sub-invention")
    raise ValueError(k)


def matches(p, pairs):
    try:
        return all(ev_program(p, x) == y for x, y in pairs)
    except Exception:
        return False


def build_task(fn, seed, tag, n_train=12, n_test=12, n_hidden=16):
    rng = random.Random(f"prim30|{tag}|{seed}")
    tr = [[rng.randint(-9, 9) for _ in range(rng.randint(3, 16))] for _ in range(n_train)]
    te = [[rng.randint(-9, 9) for _ in range(rng.randint(3, 16))] for _ in range(n_test)]
    hi = [[rng.randint(-9, 9) for _ in range(rng.randint(5, 22))] for _ in range(n_hidden)]
    return {"tag": tag, "seed": seed,
            "train": [(x, fn(x)) for x in tr],
            "test": [(x, fn(x)) for x in te],
            "hidden_eval": [(x, fn(x)) for x in hi]}


def nested_aff(a, b, level):
    def fn(x):
        z = BASE[a](x) * BASE[b](x)
        if level == 1:
            return z * z
        z = z * z + z
        for _ in range(level - 2):
            z = z * z + z
        return z
    return fn


NEW_PAIRS = [("sum", "max"), ("min", "range"), ("sum_sq", "len"), ("max", "sum_sq")]


def sign_test(w, l):
    n = w + l
    if n == 0:
        return 1.0
    return min(1.0, 2.0 * sum(math.comb(n, i) for i in range(min(w, l) + 1)) / 2 ** n)


def holm(ps):
    items = sorted(ps.items(), key=lambda kv: kv[1])
    m = len(items)
    out, prev = {}, 0.0
    for i, (k, p) in enumerate(items):
        adj = min(1.0, max(prev, (m - i) * p))
        out[k] = adj
        prev = adj
    return out


def check_prereg(study, errors):
    pre = json.loads((study / "PRIM31_PREREGISTRATION.json").read_text())
    payload = dict(pre)
    stored = payload.pop("prereg_payload_sha256", None)
    calc = hashlib.sha256(json.dumps(payload, sort_keys=True,
                                     separators=(",", ":")).encode()).hexdigest()
    if stored != calc:
        errors.append({"issue": "prereg payload hash mismatch"})
    return stored == calc, pre


def check_source_hashes(pre, errors):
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


def aggregate(rows):
    out = {}
    for arm, ms in rows.items():
        out[arm] = {
            "solve_rate": sum(m["solve_rate"] for m in ms) / len(ms),
            "ops_per_task": sum(m["ops_per_task"] for m in ms) / len(ms),
            "false_alarm_rate": sum(m["false_alarm_rate"] for m in ms) / len(ms),
            "false_positives": sum(m["false_positives"] for m in ms) / len(ms),
            "n": len(ms),
        }
    return out


def check_aggregates(results, rows, errors):
    for fam in ("hold", "indep", "s4"):
        rec = aggregate(rows[fam])
        stored = results["aggregates"][fam]
        for arm in stored:
            for k in ("solve_rate", "ops_per_task", "false_alarm_rate",
                      "false_positives"):
                if abs(rec[arm][k] - stored[arm][k]) > 1e-9:
                    errors.append({"issue": f"aggregate mismatch {fam}.{arm}.{k}",
                                   "recomputed": rec[arm][k], "stored": stored[arm][k]})


def check_paired(results, rows, errors):
    for fam, key in (("hold", "hold_solve_T3C_vs_S2"),
                     ("indep", "indep_solve_T3C_vs_S2"),
                     ("s4", "s4_solve_T3C_vs_S2")):
        a = rows[fam]["T3C"]; b = rows[fam]["S2_DEFAULT"]
        w = l = t = 0
        for x, y in zip(a, b):
            if x["solve_rate"] > y["solve_rate"]:
                w += 1
            elif x["solve_rate"] < y["solve_rate"]:
                l += 1
            else:
                t += 1
        stored = results["paired"][key]
        if (w, l, t) != (stored["wins"], stored["losses"], stored["ties"]):
            errors.append({"issue": f"paired mismatch {key}", "recomputed": [w, l, t],
                           "stored": [stored["wins"], stored["losses"], stored["ties"]]})


def check_sub(results, rows, errors):
    for r in rows["sub_invention"]:
        t = build_task(nested_aff(*NEW_PAIRS[r["target"]], 4), r["seed"] + 1,
                       f"SI|D4new|{r['target']}")
        vis = t["train"] + t["test"]
        acc = matches(r["program"], vis) if r["program"] else False
        hid = bool(acc and matches(r["program"], t["hidden_eval"]))
        if acc != r["accepted"] or hid != r["solved"]:
            errors.append({"issue": "sub-invention replay mismatch",
                           "seed": r["seed"], "target": r["target"],
                           "arm": r["arm"], "recomputed": [acc, hid],
                           "stored": [r["accepted"], r["solved"]]})
    sub = results["sub_invention"]
    if sub["LIB_TRIGGER"]["solve_rate"] < 0.80 or sub["LIB_ONLY"]["solve_rate"] > 0.05:
        errors.append({"issue": "sub-invention H5 numbers changed"})


def check_gates(results, errors):
    a = results["aggregates"]
    h = a["hold"]; i = a["indep"]; s = a["s4"]
    h1 = (h["T3C"]["solve_rate"] >= h["S2_DEFAULT"]["solve_rate"] - 0.01 and
          (h["T3C"]["false_alarm_rate"] <= h["S2_DEFAULT"]["false_alarm_rate"] - 0.10
           or h["T3C"]["solve_rate"] >= h["S2_DEFAULT"]["solve_rate"] + 0.02))
    h2 = (i["T3C"]["solve_rate"] >= i["S2_DEFAULT"]["solve_rate"] - 0.02 and
          (i["T3C"]["false_alarm_rate"] <= i["S2_DEFAULT"]["false_alarm_rate"] - 0.10
           or i["T3C"]["solve_rate"] >= i["S2_DEFAULT"]["solve_rate"] + 0.02))
    h3 = (s["T3C"]["solve_rate"] >= s["S2_DEFAULT"]["solve_rate"] - 0.02 and
          (s["T3C"]["false_alarm_rate"] <= s["S2_DEFAULT"]["false_alarm_rate"] - 0.10
           or s["T3C"]["solve_rate"] >= s["S2_DEFAULT"]["solve_rate"] + 0.02))
    frozen_ops = min(v["ops_per_task"] for k, v in h.items() if k.startswith("FROZEN"))
    budget_arms = {k: v for k, v in h.items() if k.startswith("BUDGET")}
    best_budget = None
    for k, v in budget_arms.items():
        if v["ops_per_task"] <= 2.0 * frozen_ops:
            if best_budget is None or v["solve_rate"] > best_budget[1]["solve_rate"]:
                best_budget = (k, v)
    h4 = bool(best_budget and best_budget[1]["solve_rate"] >=
              max(v["solve_rate"] for k, v in h.items() if k.startswith("FROZEN")) + 0.05)
    sub = results["sub_invention"]
    h5 = (sub["LIB_TRIGGER"]["solve_rate"] >= 0.80 and
          sub["LIB_ONLY"]["solve_rate"] <= 0.05 and
          sub["LIB_TRIGGER"]["mean_ops"] <= 1.20 * sub["FLAT"]["mean_ops"])
    h6 = all(h[a]["false_positives"] == 0 for a in ("T3C",)) and \
        all(i[a]["false_positives"] == 0 for a in ("T3C",)) and \
        all(s[a]["false_positives"] == 0 for a in ("T3C",))
    rec = {"H1_preserve_S1S2": h1, "H2_independent_S3": h2, "H3_new_S4": h3,
           "H4_budget_2x": h4, "H5_sub_invention": h5, "H6_soundness": h6}
    if rec != results["decision"]["gates"]:
        errors.append({"issue": "gate decision mismatch", "recomputed": rec,
                       "stored": results["decision"]["gates"]})


def verify(study):
    errors = []
    ok_pre, pre = check_prereg(study, errors)
    ok_src = check_source_hashes(pre, errors)
    results = json.loads((study / "PRIM31_RESULTS.json").read_text())
    rows = json.loads((study / "PRIM31_ROWS.json").read_text())
    if results.get("external_replications") != 0:
        errors.append({"issue": "external_replications must be 0"})
    if results.get("status_line") != STATUS:
        errors.append({"issue": "status line changed"})
    check_aggregates(results, rows, errors)
    check_paired(results, rows, errors)
    check_sub(results, rows, errors)
    check_gates(results, errors)
    checks = {"prereg_payload_hash": ok_pre, "source_hashes": ok_src,
              "aggregates_recomputed": not any("aggregate" in e["issue"] for e in errors),
              "paired_recomputed": not any("paired" in e["issue"] for e in errors),
              "sub_invention_replayed": not any("sub-invention" in e["issue"] for e in errors),
              "gates_recomputed": not any("gate decision" in e["issue"] for e in errors),
              "external_replications_zero": results.get("external_replications") == 0,
              "status_line": results.get("status_line") == STATUS}
    out = {"schema": "cain42.rsi_prim31.offline_verify.v1",
           "checks": checks, "errors": errors, "n_errors": len(errors),
           "verified": all(checks.values()) and not errors}
    return out


def tamper(study):
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="prim31tamper_"))
    cases = []
    try:
        for n in ("PRIM31_PREREGISTRATION.json", "PRIM31_RESULTS.json",
                  "PRIM31_ROWS.json"):
            shutil.copy(study / n, tmp / n)
        # T1 prereg edit
        p = tmp / "PRIM31_PREREGISTRATION.json"
        d = json.loads(p.read_text()); d["hypotheses"]["H1_preserve_S1S2"] += " "
        p.write_text(json.dumps(d))
        cases.append(("T1_prereg_edit", verify(tmp)["verified"]))
        shutil.copy(study / "PRIM31_PREREGISTRATION.json", p)
        # T2 flip a sub-invention solved flag
        p = tmp / "PRIM31_ROWS.json"
        d = json.loads(p.read_text())
        for r in d["sub_invention"]:
            if r["solved"]:
                r["solved"] = False
                break
        p.write_text(json.dumps(d))
        cases.append(("T2_sub_solved", verify(tmp)["verified"]))
        shutil.copy(study / "PRIM31_ROWS.json", p)
        # T3 forge a solve rate
        p = tmp / "PRIM31_RESULTS.json"
        d = json.loads(p.read_text())
        d["aggregates"]["hold"]["T3C"]["solve_rate"] += 0.1
        p.write_text(json.dumps(d))
        cases.append(("T3_aggregate_edit", verify(tmp)["verified"]))
        shutil.copy(study / "PRIM31_RESULTS.json", p)
        # T4 forge external replication
        p = tmp / "PRIM31_RESULTS.json"
        d = json.loads(p.read_text()); d["external_replications"] = 1
        p.write_text(json.dumps(d))
        cases.append(("T4_forged_replication", verify(tmp)["verified"]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    out = []
    for name, verified in cases:
        out.append({"id": name, "caught": not verified})
    return {"schema": "cain42.rsi_prim31.tamper_tests.v1", "total": len(out),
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
    print("PRIM31 VERIFIED")


if __name__ == "__main__":
    main()
