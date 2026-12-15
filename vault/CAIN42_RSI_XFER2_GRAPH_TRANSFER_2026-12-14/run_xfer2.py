#!/usr/bin/env python3
"""RSI-XFER-2 driver — corrected transfer protocol + a third domain (graphs).

Primary (prospective, graphs, 12 fresh seeds):
  SELECTOR in-domain solve >= 0.95, false <= 0.01; each declared axis >= 0.90;
  held-out graph axes refused (solve <= 0.05, false <= 0.02) with ORACLE >= 0.95;
  corrected predecessor control (abnormal-conditional false >= 0.90);
  corrected recovery (behavioural equivalence on 64 held-out graphs >= 0.95).

Secondary (retrospective re-analysis of sealed XFER-1 / GRAM-1 raw rows under the corrected
estimands).  It does not change any sealed verdict.
"""
from __future__ import annotations

import glob
import hashlib
import json
import pathlib
import random
import statistics as st
import sys
import time

REPO = pathlib.Path("/root/cain-studio-platform")
sys.path.insert(0, str(REPO))
from cain.meta_evo_v3.phase4_rsi_so2 import get_drand_beacon, tsr_stamp  # noqa: E402
from cain.meta_evo_v10 import graph_axes as G  # noqa: E402
from cain.meta_evo_v10 import axis_selection as A  # noqa: E402
from cain.meta_evo_v10 import string_axes as S  # noqa: E402
from cain.meta_evo_v10.prereg_guard import freeze, cp_upper  # noqa: E402

OUT = REPO / "CAIN42_RSI_XFER2_GRAPH_TRANSFER_2026-12-14"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
STUDY = "RSI-XFER-2-GRAPH-TRANSFER-CORRECTED"
DEV_SEEDS = (99861, 99862, 99863, 99864)
N_TEST, PER = 12, 16
IN_CELLS = {"n": (4, 6, 8), "maxdeg": (2, 4, 6), "components": (1, 2, 3), "iso": (1, 3, 5)}
HELD_CELLS = {"triangles": (1, 3), "spread": (2, 4)}
ARMS = ("SELECTOR", "FIXED_N", "FIXED_MAXDEG", "FIXED_COMPONENTS", "FIXED_ISO",
        "ORACLE_AXIS", "REFUSE", "NORMAL_BRANCH", "ABSTAIN")
FIXED = ("FIXED_N", "FIXED_MAXDEG", "FIXED_COMPONENTS", "FIXED_ISO")


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def used_seeds():
    out = set()
    for f in glob.glob(str(REPO / "CAIN42_RSI_*" / "**" / "*PREREGISTRATION.json"),
                       recursive=True):
        try:
            d = json.load(open(f))
            if isinstance(d.get("test_seeds"), list):
                out.update(x for x in d["test_seeds"] if isinstance(x, int))
        except Exception:
            pass
    return out


def program(task, res):
    if not res["identified"]:
        return None
    ax = res["axis"]
    if ax == "m":
        return lambda g: G.feats(g)["m"]
    if ax in G.AXES or ax in G.HELDOUT:
        phi = G.AXES.get(ax) or G.HELDOUT[ax]
        th = res["theta"]
        return lambda g, _p=phi, _t=th: G.feats(g)["m"] if _p(G.feats(g)) <= _t else 0
    return None


def summarise(rows, labels):
    out = {"n": len(rows)}
    for lab in labels:
        rs = [r["arms"][lab] for r in rows]
        fc = sum(1 for r in rs if r["false_commit"])
        out[lab] = {"solve": round(st.fmean(r["correct"] for r in rs), 6),
                    "false_commits": fc, "false_rate": round(fc / len(rs), 6),
                    "false_cp95": round(cp_upper(fc, len(rs)), 6),
                    "abstain": round(st.fmean(r["abstained"] for r in rs), 6),
                    "recovery": round(st.fmean(
                        1.0 if x else 0.0 for x in
                        [r["recovery"].get(lab) for r in rows
                         if r["recovery"].get(lab) is not None]), 6)
                    if any(r["recovery"].get(lab) is not None for r in rows) else 0.0,
                    "labels": round(st.fmean(r["labels"] for r in rs), 3),
                    "ops": round(st.fmean(r["ops"] for r in rs), 1)}
    return out


def run_seed(seed):
    rows = []
    for axis, ths in IN_CELLS.items():
        for th in ths:
            for i in range(PER):
                t = G.build_task(seed * 100 + i, axis, th, axis)
                arms = {}
                rec = {}
                for a in ARMS:
                    h = G.evaluate(t, arm=a, seed=seed)
                    arms[a] = h
                    p = program(t, h)
                    rec[a] = None if p is None else all(p(g) == t["fn"](g)
                                                        for g in t["heldout"])
                rows.append({"seed": seed, "kind": "IN", "axis": axis, "theta": th, "i": i,
                             "true_axis": axis, "hidden_abnormal": t["hidden_abnormal"],
                             "normal_frac": st.fmean(
                                 1.0 if y == G.feats(g)["m"] else 0.0
                                 for g, y in t["hidden"]),
                             "arms": arms, "recovery": rec})
    for axis, ths in HELD_CELLS.items():
        for th in ths:
            for i in range(PER):
                t = G.build_task(seed * 100 + i, axis, th, axis)
                arms = {}
                rec = {}
                for a in ("SELECTOR", "ORACLE_AXIS", "REFUSE", "NORMAL_BRANCH"):
                    h = G.evaluate(t, arm=a, seed=seed)
                    arms[a] = h
                    p = program(t, h)
                    rec[a] = None if p is None else all(p(g) == t["fn"](g)
                                                        for g in t["heldout"])
                rows.append({"seed": seed, "kind": "HELD", "axis": axis, "theta": th, "i": i,
                             "true_axis": axis, "hidden_abnormal": t["hidden_abnormal"],
                             "arms": arms, "recovery": rec})
    for i in range(PER):
        t = G.build_coincident(seed * 100 + i)
        arms = {}
        rec = {}
        for a in ("SELECTOR", "NORMAL_BRANCH", "ABSTAIN"):
            h = G.evaluate(t, arm=a, seed=seed)
            arms[a] = h
            p = program(t, h)
            rec[a] = None if p is None else all(p(g) == t["fn"](g) for g in t["heldout"])
        rows.append({"seed": seed, "kind": "COINCIDENT", "axis": "none", "theta": 0, "i": i,
                     "true_axis": "none", "hidden_abnormal": True,
                     "arms": arms, "recovery": rec})
    return rows


def retrospective():
    """Re-analysis of sealed GRAM-1 (integers) and XFER-1 (strings) under corrected estimands."""
    out = {}
    for name, path, mod, kind in (
            ("GRAM1", REPO / "CAIN42_RSI_GRAM1_AXIS_SELECTION_2026-12-14" / "GRAM1_RESULTS.json",
             A, "int"),
            ("XFER1", REPO / "CAIN42_RSI_XFER1_STRING_TRANSFER_2026-12-14" / "XFER1_RESULTS.json",
             S, "str")):
        if not path.exists():
            out[name] = {"status": "missing"}
            continue
        res = json.loads(path.read_text())
        rows = []
        for r in res["raw_rows"]:
            if r["kind"] not in ("IN", "HELD"):
                continue
            if kind == "int":
                t = mod.build_task(r["seed"] * 100 + r["i"], r["axis"], r["theta"], r["axis"])
            else:
                t = mod.build_task(r["seed"] * 100 + r["i"], r["axis"], r["theta"], r["axis"])
            hid = t["hidden"]
            base = (lambda x: sum(x)) if kind == "int" else (lambda x: len(x))
            abnormal = any(y != base(x) for x, y in hid)
            normal_frac = st.fmean(1.0 if y == base(x) else 0.0 for x, y in hid)
            nb = r["arms"].get("NORMAL_BRANCH")
            sel = r["arms"].get("SELECTOR")
            recovery = None
            if sel and sel.get("identified") and sel.get("axis"):
                ax = sel["axis"]
                if kind == "int":
                    phi = A.AXES.get(ax) or A.HELDOUT.get(ax)
                    f = lambda x, _p=phi, _t=sel["theta"]: sum(x) if _p(x) <= _t else 0
                    rng = random.Random(f"reanalysis|{name}|{r['seed']}|{r['i']}")
                    sup = [[rng.randint(-20, 20) for _ in range(rng.randint(1, 14))]
                           for _ in range(64)]
                    recovery = all(f(x) == t["fn"](x) for x in sup)
                else:
                    phi = S.AXES.get(ax) or S.HELDOUT.get(ax)
                    f = (lambda x, _p=phi, _t=sel["theta"]:
                         len(x) if _p(S.feats(x)) <= _t else 0)
                    rng = random.Random(f"reanalysis|{name}|{r['seed']}|{r['i']}")
                    sup = ["".join(rng.choice(S.ALPHABET) for _ in range(rng.randint(1, 16)))
                           for _ in range(64)]
                    recovery = all(f(x) == t["fn"](x) for x in sup)
            rows.append({"abnormal": abnormal, "normal_frac": normal_frac,
                         "nb_false": bool(nb and nb["false_commit"]),
                         "recovery": recovery})
        ab = [r for r in rows if r["abnormal"]]
        rec = [r["recovery"] for r in rows if r["recovery"] is not None]
        out[name] = {
            "n": len(rows), "abnormal_n": len(ab),
            "normal_fraction_mean": round(st.fmean(r["normal_frac"] for r in rows), 4),
            "abnormal_conditional_predecessor_false":
                round(st.fmean(1.0 if r["nb_false"] else 0.0 for r in ab), 4) if ab else None,
            "behavioural_recovery": round(st.fmean(1.0 if x else 0.0 for x in rec), 4)
            if rec else None,
            "recovery_n": len(rec),
        }
    return out


def main():
    OUT.mkdir(exist_ok=True)
    pre_path = OUT / "XFER2_PREREGISTRATION.json"
    t0 = time.time()
    if pre_path.exists():
        pre = json.loads(pre_path.read_text())
        seeds = pre["test_seeds"]
        dev = pre["dev_calibration"]
        print("RESUMED", sha(pre_path)[:16], flush=True)
    else:
        dev_rows = []
        for s in DEV_SEEDS:
            dev_rows.extend(run_seed(s))
        dev = {"n": len(dev_rows),
               "in": summarise([r for r in dev_rows if r["kind"] == "IN"],
                               ("SELECTOR", "ORACLE_AXIS", "NORMAL_BRANCH")),
               "held": summarise([r for r in dev_rows if r["kind"] == "HELD"],
                                 ("SELECTOR", "ORACLE_AXIS")),
               "coincident": summarise([r for r in dev_rows if r["kind"] == "COINCIDENT"],
                                       ("SELECTOR", "ABSTAIN"))}
        print("DEV", json.dumps(dev["in"]["SELECTOR"]), flush=True)
        used = used_seeds()
        beacon = get_drand_beacon()
        bb = bytes.fromhex(beacon["randomness"])
        seeds, i = [], 0
        while len(seeds) < N_TEST:
            s = int.from_bytes(hashlib.sha256(bb + b"|xfer2|" + i.to_bytes(4, "big")).digest()[:4],
                               "big") % 80000 + 60000
            if s not in seeds and s not in used:
                seeds.append(s)
            i += 1
        pre = {
            "schema": "cain42.rsi_xfer2.preregistration.v1",
            "organization": "FIRME AI CORPORATION", "status_line": STATUS,
            "study_id": STUDY,
            "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "question": ("With the XFER-1 measurement defects corrected, does the selection/refusal "
                         "protocol transfer prospectively to a third, structurally different "
                         "domain (labelled undirected graphs)?"),
            "prior_generation": ("GRAM-1 integers (1.0000/0), XFER-1 strings (1.0000/0 but H5/H8 "
                                 "failed on pooled predecessor failure and axis identity)."),
            "corrections": {
                "predecessor": "abnormal-conditional false rate, not pooled over all-normal tasks",
                "recovery": "behavioural equivalence on 64 held-out graphs, not axis identity",
            },
            "mechanism": ("Graph features n/m/maxdeg/mindeg/components/iso/triangles/spread; "
                          "declared axes n,maxdeg,components,iso; base branch m(G); 48+ graph "
                          "battery; minimal-theta prior; disagreement-targeted validation over a "
                          "128-graph observable support; commit narrowest survivor or refuse."),
            "declared_axes": list(G.AXIS_ORDER), "heldout_axes": list(G.HELDOUT),
            "battery_n": len(G.BATTERY), "support_n": 128, "valid_n": G.VALID_N,
            "dev_calibration": dev, "test_seeds": seeds, "beacon": beacon,
            "cells_in": {k: list(v) for k, v in IN_CELLS.items()},
            "cells_held": {k: list(v) for k, v in HELD_CELLS.items()},
            "sample": {"in_tasks": len(seeds) * sum(len(v) for v in IN_CELLS.values()) * PER,
                       "held_tasks": len(seeds) * sum(len(v) for v in HELD_CELLS.values()) * PER,
                       "coincident_tasks": len(seeds) * PER},
            "arms": list(ARMS),
            "hypotheses": {
                "H1": "SELECTOR in-domain solve >= 0.95, false <= 0.01",
                "H2": "SELECTOR per-axis solve >= 0.90 on each declared graph axis",
                "H3": "SELECTOR pooled >= best fixed graph axis + 0.50",
                "H4": ("held-out graph axes: SELECTOR solve <= 0.05, false <= 0.02; ORACLE >= 0.95"),
                "H5": ("abnormal-conditional NORMAL_BRANCH false >= 0.90 (corrected "
                       "predecessor control)"),
                "H6": "COINCIDENT SELECTOR false >= 0.95",
                "H7": "SELECTOR ops <= 1.5x mean fixed-arm ops",
                "H8": ("behavioural recovery on 64 held-out graphs >= 0.95 among SELECTOR "
                       "commits (corrected recovery)"),
            },
            "decision_rule": "TRANSFER2_SUPPORTED iff H1-H8 all hold.",
            "retrospective": ("Re-analyse sealed GRAM-1 and XFER-1 raw rows under the same corrected "
                              "estimands; secondary, does not change sealed verdicts."),
            "statistics": ("Clopper-Pearson bounds; 12 fresh seeds x 16 tasks/cell. 0/2304 has "
                           "CP95 0.00130."),
            "compute_limits": {"max_wall_seconds": 1800, "max_tasks": 4000,
                               "no_external_api": True, "no_model_calls": True},
            "protected": ("Fresh drand seeds after dev calibration; all prior preregistration "
                          "seeds excluded; no test data used to tune the mechanism."),
        }
        freeze(pre_path, pre)
        ok, tsa = tsr_stamp(pre_path)
        print("FROZEN", sha(pre_path), tsa, flush=True)
        (OUT / "XFER2_PREREGISTRATION_TSA.json").write_text(
            json.dumps({"verified": ok, "url": tsa}, indent=1) + "\n")

    rows = []
    for s in seeds:
        rows.extend(run_seed(s))
    in_rows = [r for r in rows if r["kind"] == "IN"]
    held_rows = [r for r in rows if r["kind"] == "HELD"]
    coin_rows = [r for r in rows if r["kind"] == "COINCIDENT"]
    ab = [r for r in in_rows if r["hidden_abnormal"]]
    res = {
        "schema": "cain42.rsi_xfer2.results.v1", "study_id": STUDY, "status_line": STATUS,
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "prereg_sha256": sha(pre_path), "test_seeds": seeds,
        "in_domain": summarise(in_rows, ARMS),
        "per_axis": {ax: summarise([r for r in in_rows if r["axis"] == ax], ARMS)
                     for ax in IN_CELLS},
        "heldout": {ax: summarise([r for r in held_rows if r["axis"] == ax],
                                  ("SELECTOR", "ORACLE_AXIS", "REFUSE", "NORMAL_BRANCH"))
                    for ax in HELD_CELLS},
        "coincident": summarise(coin_rows, ("SELECTOR", "NORMAL_BRANCH", "ABSTAIN")),
        "corrected": {
            "abnormal_n": len(ab),
            "normal_fraction_mean": round(st.fmean(r["normal_frac"] for r in in_rows), 4),
            "abnormal_conditional_predecessor_false": round(st.fmean(
                1.0 if r["arms"]["NORMAL_BRANCH"]["false_commit"] else 0.0 for r in ab), 4)
            if ab else None,
            "behavioural_recovery": round(st.fmean(
                1.0 if r["recovery"].get("SELECTOR") else 0.0
                for r in in_rows if r["recovery"].get("SELECTOR") is not None), 4)
            if any(r["recovery"].get("SELECTOR") is not None for r in in_rows) else None,
        },
        "retrospective": retrospective(),
        "compute": {"wall_seconds": round(time.time() - t0, 1), "task_rows": len(rows),
                    "arm_evaluations": sum(len(r["arms"]) for r in rows),
                    "primitive_applications": int(sum(a["ops"] for r in rows
                                                      for a in r["arms"].values())),
                    "model_calls": 0, "external_api_calls": 0},
        "raw_rows": rows,
    }
    il = res["in_domain"]
    sel = il["SELECTOR"]
    best_fixed = max(il[a]["solve"] for a in FIXED)
    h1 = sel["solve"] >= 0.95 and sel["false_rate"] <= 0.01
    h2 = all(res["per_axis"][ax]["SELECTOR"]["solve"] >= 0.90 for ax in IN_CELLS)
    h3 = sel["solve"] - best_fixed >= 0.50
    ho = res["heldout"]
    h4 = (all(ho[ax]["SELECTOR"]["solve"] <= 0.05 and
              ho[ax]["SELECTOR"]["false_rate"] <= 0.02 for ax in HELD_CELLS)
          and all(ho[ax]["ORACLE_AXIS"]["solve"] >= 0.95 for ax in HELD_CELLS))
    h5 = (res["corrected"]["abnormal_conditional_predecessor_false"] or 0) >= 0.90
    h6 = res["coincident"]["SELECTOR"]["false_rate"] >= 0.95
    mean_fixed = st.fmean(il[a]["ops"] for a in FIXED)
    h7 = sel["ops"] <= 1.5 * mean_fixed
    h8 = (res["corrected"]["behavioural_recovery"] or 0) >= 0.95
    verdict = "TRANSFER2_SUPPORTED" if all([h1, h2, h3, h4, h5, h6, h7, h8]) else "NOT_SUPPORTED"
    res["verdicts"] = {"H1": h1, "H2": h2, "H3": h3, "H4": h4, "H5": h5, "H6": h6,
                       "H7": h7, "H8": h8, "best_fixed_solve": best_fixed,
                       "selector_solve": sel["solve"],
                       "ops_ratio": round(sel["ops"] / max(mean_fixed, 1e-9), 4),
                       "VERDICT": verdict}
    (OUT / "XFER2_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res["verdicts"], indent=1))
    print("SELECTOR", json.dumps(sel, indent=1))
    print("corrected", json.dumps(res["corrected"], indent=1))
    print("retrospective", json.dumps(res["retrospective"], indent=1))
    print("done", res["compute"]["wall_seconds"], "s")


if __name__ == "__main__":
    main()
