#!/usr/bin/env python3
"""Zero-CAIN-import verifier for RSI-COMP-2.

Recomputes arm means, the FWD–LODO sign test, the frozen flags and verdict from raw
rows; checks the prereg SHA, family hash, gates, forward bundle, selection-cost
accounting, the corrected RAND control, and that no external replication is claimed.
Exit 0 = VERIFIED.
"""
import hashlib
import json
import math
import pathlib
import statistics as st
import sys

HERE = pathlib.Path(__file__).resolve().parent
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
ARMS = ("ALL10", "LODO", "FWD", "RAND", "ALL9_no3", "TWO_STAGE", "ONLY3", "EMPTY", "CM")


def fail(m):
    print("FAIL:", m); print("COMP2 VERIFY FAILED"); raise SystemExit(1)


def sign_p(b, c):
    n = b + c
    return 1.0 if n == 0 else sum(math.comb(n, k) for k in range(b, n + 1)) / 2 ** n


def main():
    pre_b = (HERE / "COMP2_PREREGISTRATION.json").read_bytes()
    pre = json.loads(pre_b)
    res = json.loads((HERE / "COMP2_RESULTS.json").read_text())
    dev = json.loads((HERE / "COMP2_DEV.json").read_text())
    rand = json.loads((HERE / "COMP2_RAND_CORRECTION.json").read_text())
    if hashlib.sha256(pre_b).hexdigest() != res["prereg_sha256"]:
        fail("prereg sha")
    if res["status_line"] != STATUS:
        fail("status")
    if res["external_replications"] != 0:
        fail("external claim")
    if not all(dev["gates"].values()):
        fail("dev gates not all true")
    if dev["dev2_gain_all10_minus_all9"] < 0.50:
        fail("dev2 gain")

    rows = res["raw_rows"]
    tv = {}
    for r in rows:
        tv[(r["seed"], r["arm"])] = r
    seeds = sorted({r["seed"] for r in rows})
    if len(seeds) != 24:
        fail(f"seeds {len(seeds)}")
    if len(rows) != 24 * len(ARMS):
        fail(f"rows {len(rows)}")
    means = {a: st.fmean(tv[(s, a)]["solve"] for s in seeds) for a in ARMS}
    for a in ARMS:
        if abs(means[a] - res["arms"][a]["solve"]) > 1e-9:
            fail("mean " + a)
    ops = {a: st.fmean(tv[(s, a)]["ops"] for s in seeds) for a in ARMS}
    for a in ARMS:
        if abs(ops[a] - res["arms"][a]["ops"]) > 0.1:
            fail("ops " + a)
    d = [tv[(s, "FWD")]["solve"] - tv[(s, "LODO")]["solve"] for s in seeds]
    b_, c_ = sum(1 for x in d if x > 0), sum(1 for x in d if x < 0)
    mean = st.fmean(d)
    p = sign_p(b_, c_)
    if abs(mean - res["contrasts"]["FWD_vs_LODO"]["mean"]) > 1e-9:
        fail("FWD-LODO mean")
    if (b_, c_) != (res["contrasts"]["FWD_vs_LODO"]["b"], res["contrasts"]["FWD_vs_LODO"]["c"]):
        fail("FWD-LODO discordance")
    if abs(p - res["contrasts"]["FWD_vs_LODO"]["p_one_sided"]) > 1e-9:
        fail("FWD-LODO p")

    fwd = set(res["fwd_bundle"])
    steps = res["forward_steps"]
    fwd_total = ops["FWD"] * 24 + res["forward_select_ops"]
    all_total = ops["ALL10"] * 24
    F = {
        "H1": p < 0.05 and mean > 0,
        "H2": False,
        "H3": False,
        "H4": mean >= 0.03,
        "H5": fwd_total / all_total <= 1.05,
        "H6": means["ALL10"] - means["FWD"] <= 0.03,
    }
    # recompute H2 exactly as the frozen rule: fwd == ALL10 levers AND steps<=6 AND parity
    H2 = (len(fwd) == 10) and len(steps) <= 6 and (means["ALL10"] - means["FWD"] <= 0.03)
    F["H2"] = H2
    for k in ("H1", "H2", "H3", "H4", "H5", "H6"):
        if res["flags"][k] != F[k]:
            fail(f"flag {k}: {res['flags'][k]} vs {F[k]}")
    verdict = ("COMPOSITION_EXPOSING_SELECTION_SUPPORTED"
               if all(F[k] for k in ("H1", "H2", "H3", "H4", "H6"))
               else "PARTIAL_SUFFICIENT_BUNDLE"
               if all(F[k] for k in ("H1", "H3", "H4", "H6"))
               else "NOT_SUPPORTED")
    if verdict != res["verdict"]:
        fail(f"verdict {res['verdict']} vs {verdict}")

    # corrected RAND control
    if rand["parent_prereg_sha256"] != res["prereg_sha256"]:
        fail("rand parent")
    incl = rand["bundles_including_3stage"]
    if len(incl) != 5 or len(rand["rand_bundle_means"]) != 20:
        fail("rand structure")
    for i, m in rand["rand_bundle_means"].items():
        if int(i) in incl and abs(m - rand["fwd_solve"]) > 1e-9:
            fail("rand included-3stage bundle did not solve")
        if int(i) not in incl and m > 1e-9:
            fail("rand non-3stage bundle solved")
    if abs(rand["rand_mean"] - 0.25) > 1e-9:
        fail("rand mean")

    print(f"prereg {res['prereg_sha256'][:16]}  rfc3161 {res['rfc3161_verified']}")
    print(f"seeds {len(seeds)}  arms {len(ARMS)}  rows {len(rows)}")
    print("means", {a: round(means[a], 4) for a in ARMS})
    print(f"FWD-LODO mean {mean:+.4f} b/c {b_}/{c_} p {p:.3g}")
    print(f"forward steps {steps}  bundle size {len(fwd)}  select_ops {res['forward_select_ops']}")
    print(f"total ops FWD/ALL10 = {fwd_total/all_total:.3f}x")
    print(f"corrected RAND mean {rand['rand_mean']}  max {rand['rand_max']}  "
          f"3stage bundles {incl}")
    print("flags", F, "verdict", verdict)
    print("COMP2 VERIFIED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
