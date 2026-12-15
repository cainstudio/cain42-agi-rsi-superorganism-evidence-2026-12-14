"""PRIM-6 boundary test — does the mix-invariant policy survive a hostile deployment mix?

The previous audit found the dev-learned policy is (G3,G2,G1, 0.7) on every mix tested
(G3-heavy, G1-heavy, G2-heavy, balanced) and called it MIX_INVARIANT_SINGLE_POLICY.
This test pushes to mixes where the invariant order is maximally aligned or misaligned:

  M5 G1-only   {G1:10}            P* (G3-first) is maximally misaligned
  M6 G3-only   {G3:10}            P* is maximally aligned
  M7 5/5 G1/G3 {G1:5, G3:5}       adversarial split, no G2

Fresh dev seeds 10041..10048, test seeds 10051..10058. Same 24-policy table.

Hypotheses:
  H1  on M6 (aligned), P* solves >= FROZEN and uses <= FROZEN ops
  H2  on M5 (misaligned), P* uses > FROZEN ops (a boundary exists)
  H3  on M7 (adversarial), P* still solves >= FROZEN (no solve loss)
  H4  the M5 dev-learned policy differs from P* (mix-specific headroom exists there)
Decision: INVARIANT_POLICY_HAS_A_BOUNDARY if H1 and H2 and H4;
          UNIVERSALLY_SAFE if H1 and not H2; else NOT_SUPPORTED.
"""
from __future__ import annotations

import json
import multiprocessing as mp
import pathlib
import statistics as st
import sys

REPO = pathlib.Path("/root/cain-studio-platform")
sys.path.insert(0, str(REPO))
mp.set_start_method("fork", force=True)

from cain.meta_evo_v10 import prim5_policy_select as P5  # noqa: E402
from cain.meta_evo_v10 import prim6_order_headroom as P6  # noqa: E402

OUT = REPO / "CAIN42_RSI_PRIM6_BOUNDARY_2026-12-13"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
DEV_SEEDS = tuple(range(10041, 10049))
TEST_SEEDS = tuple(range(10051, 10059))
MIXES = {"M5_G1only": {"G1": 10}, "M6_G3only": {"G3": 10}, "M7_G1G3": {"G1": 5, "G3": 5}}
PSTAR = (("G3", "G2", "G1"), 0.7)


def precompute_mix(seeds, counts):
    keys = [(fam, s, vid) for s in seeds for fam, c in counts.items() for vid in range(c)]
    with mp.get_context("fork").Pool(8, maxtasksperchild=5) as p:
        return p.map(P5.precompute, keys, chunksize=1)


def learn(rows):
    scored = [(p, P5.eval_policy(rows, p)) for p in P5.POLICIES]
    best = min(scored, key=lambda z: (-z[1][0], z[1][1], z[0]))
    return best[0], best[1][0], best[1][1]


def ev(rows, policy):
    s, o, _ = P5.eval_policy(rows, policy)
    return round(s, 6), round(o, 1)


def main():
    OUT.mkdir(exist_ok=True)
    learned, res = {}, {}
    for name, counts in MIXES.items():
        dev = precompute_mix(DEV_SEEDS, counts)
        pol, s, o = learn(dev)
        learned[name] = pol
        test = precompute_mix(TEST_SEEDS, counts)
        arms = {"PSTAR": ev(test, PSTAR), "FROZEN": ev(test, P6.FROZEN),
                "HUMAN": ev(test, P6.HUMAN), "P_MIX": ev(test, pol),
                "RANDOM": (round(st.fmean(P5.eval_policy(test, p)[0] for p in P5.POLICIES), 6),
                           round(st.fmean(P5.eval_policy(test, p)[1] for p in P5.POLICIES), 1))}
        res[name] = {a: {"solve": v[0], "ops": v[1]} for a, v in arms.items()}
        res[name]["learned_policy"] = [list(pol[0]), pol[1]]
        res[name]["dev_solve"] = round(s, 6)
        res[name]["dev_ops"] = round(o, 1)
        print(name, "learned", pol, "test", arms["PSTAR"], "frozen", arms["FROZEN"], flush=True)

    H = {
        "H1": (res["M6_G3only"]["PSTAR"]["solve"] >= res["M6_G3only"]["FROZEN"]["solve"] - 1e-9
               and res["M6_G3only"]["PSTAR"]["ops"] <= res["M6_G3only"]["FROZEN"]["ops"]),
        "H2": res["M5_G1only"]["PSTAR"]["ops"] > res["M5_G1only"]["FROZEN"]["ops"],
        "H3": res["M7_G1G3"]["PSTAR"]["solve"] >= res["M7_G1G3"]["FROZEN"]["solve"] - 1e-9,
        "H4": tuple(learned["M5_G1only"][0]) != tuple(PSTAR[0]) or learned["M5_G1only"][1] != PSTAR[1],
    }
    if H["H1"] and H["H2"] and H["H4"]:
        verdict = "INVARIANT_POLICY_HAS_A_BOUNDARY"
    elif H["H1"] and not H["H2"]:
        verdict = "UNIVERSALLY_SAFE"
    else:
        verdict = "NOT_SUPPORTED"
    out = {"schema": "cain42.rsi_prim6.boundary.v1", "status_line": STATUS,
           "study_id": "RSI-PRIM-6-BOUNDARY", "label": "ADVERSARIAL_MIX_BOUNDARY_TEST",
           "dev_seeds": list(DEV_SEEDS), "test_seeds": list(TEST_SEEDS), "mixes": MIXES,
           "pstar": [list(PSTAR[0]), PSTAR[1]], "results": res, "flags": H,
           "verdict": verdict, "external_replications": 0,
           "note": "Policy simulation over the PRIM-5 grammar table; no engine re-run."}
    (OUT / "PRIM6_BOUNDARY.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(res, indent=1))
    print("flags", H, "verdict", verdict)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
