#!/usr/bin/env python3
"""Zero-CAIN-import verifier for RSI-COMP-3 (cost-aware backward selection).

Recomputes per-family arm means, selection costs, total-cost ratios, the five frozen
flags and the verdict from raw rows; checks the prereg SHA, selected bundles, the
decline on family B, and that no external replication is claimed.
"""
import hashlib
import json
import math
import pathlib
import statistics as st
import sys

HERE = pathlib.Path(__file__).resolve().parent
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
FAMS = ("A_depth3", "B_depth2", "C_residual")
ARMS = ("ALL10", "SELECTED", "FWD", "LODO", "ORACLE_MIN", "RAND_SAME", "CM")
N = 24


def fail(m):
    print("FAIL:", m); print("COMP3 VERIFY FAILED"); raise SystemExit(1)


def main():
    pre_b = (HERE / "COMP3_PREREGISTRATION.json").read_bytes()
    pre = json.loads(pre_b)
    res = json.loads((HERE / "COMP3_RESULTS.json").read_text())
    if hashlib.sha256(pre_b).hexdigest() != res["prereg_sha256"]:
        fail("prereg sha")
    if res["status_line"] != STATUS:
        fail("status")
    if res["external_replications"] != 0:
        fail("external claim")

    rows = res["raw_rows"]
    if len(rows) != len(FAMS) * len(ARMS) * N:
        fail(f"rows {len(rows)}")
    tv = {(r["family"], r["seed"], r["arm"]): r for r in rows}
    means = {}
    for fam in FAMS:
        seeds = sorted({r["seed"] for r in rows if r["family"] == fam})
        if len(seeds) != N:
            fail(f"seeds {fam}")
        means[fam] = {}
        for a in ARMS:
            s = st.fmean(tv[(fam, sd, a)]["solve"] for sd in seeds)
            o = st.fmean(tv[(fam, sd, a)]["ops"] for sd in seeds)
            if abs(s - res["arms"][fam][a]["solve"]) > 1e-4:
                fail(f"mean {fam}/{a}")
            if abs(o - res["arms"][fam][a]["ops"]) > 0.1:
                fail(f"ops {fam}/{a}")
            means[fam][a] = (s, o)

    def total(fam, a):
        sel = res["selection_ops"][fam] if a == "SELECTED" else 0
        return means[fam][a][1] * N + sel

    sel = {f: set(res["selected"][f]) for f in FAMS}
    H = {
        "H1": len(sel["A_depth3"]) <= 2 and means["A_depth3"]["SELECTED"][0] >= 0.97
              and total("A_depth3", "SELECTED") <= 0.5 * total("A_depth3", "ALL10"),
        "H2": sel["B_depth2"] == set(pre["design"]["selected"]["B_depth2"]) and len(sel["B_depth2"]) == 10,
        "H3": len(sel["C_residual"]) <= 2 and means["C_residual"]["SELECTED"][0] >= 0.97
              and total("C_residual", "SELECTED") <= 0.5 * total("C_residual", "ALL10"),
        "H4": (total("A_depth3", "FWD") > total("A_depth3", "SELECTED")
               and total("C_residual", "FWD") > total("C_residual", "SELECTED")),
        "H5": len({tuple(sorted(sel[f])) for f in FAMS}) > 1,
    }
    for k in ("H1", "H2", "H3", "H4", "H5"):
        if res["flags"][k] != H[k]:
            fail(f"flag {k}: {res['flags'][k]} vs {H[k]}")
    v = "COST_AWARE_SELECTION_SUPPORTED" if all(H[k] for k in ("H1", "H2", "H3", "H5")) else "NOT_SUPPORTED"
    if v != res["verdict"]:
        fail(f"verdict {res['verdict']} vs {v}")

    for fam in FAMS:
        tr = res["traces"][fam]
        if fam != "B_depth2" and not tr["accepted"]:
            fail(f"{fam} should have accepted")
        if fam == "B_depth2" and tr["accepted"]:
            fail("B should have declined")
        if tr["selection_ops"] != res["selection_ops"][fam]:
            fail("selection ops trace")

    print(f"prereg {res['prereg_sha256'][:16]} rfc3161 {res['rfc3161_verified']}")
    for fam in FAMS:
        print(f"{fam}: ALL10 {means[fam]['ALL10'][0]:.3f}/total {total(fam,'ALL10'):.0f}  "
              f"SELECTED {means[fam]['SELECTED'][0]:.3f}/total {total(fam,'SELECTED'):.0f}  "
              f"ratio {total(fam,'SELECTED')/total(fam,'ALL10'):.3f}  "
              f"bundle {sorted(sel[fam]) if len(sel[fam])<4 else 'ALL10'}")
    print("flags", H, "verdict", v)
    print("COMP3 VERIFIED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
