"""PRIM-6 mix-shift falsification — is third-order policy selection robust or mix-specific?

PRIM-6 learned (G3,G2,G1, 0.7) on a G3-heavy dev mix and beat the frozen policy on a fresh
G3-heavy test mix, but lost to the human policy by 44 ops (PARTIAL). It never tested a
deployment-mix shift. This study learns one policy on M1 (G3-heavy) and evaluates it on four
fresh mixes, alongside each mix's own dev-learned policy, the frozen and human policies.

Mixes (per seed, 10 tasks):
  M1 G3-heavy  {G3:6, G2:2, G1:2}
  M2 G1-heavy  {G1:6, G2:2, G3:2}
  M3 G2-heavy  {G2:6, G1:2, G3:2}
  M4 balanced  {G1:4, G2:3, G3:3}

Fresh dev seeds 10021..10028, test seeds 10031..10038 (disjoint from PRIM-6).
Policies: 6 orders x 4 thresholds = 24, simulated exactly from the PRIM-5 table.

Hypotheses:
  H1  on M1, P_M1 beats FROZEN by >=10% ops at no solve loss (replicates PRIM-6)
  H2  on M2/M3/M4, P_M1 also beats FROZEN by >=10% ops at no solve loss (transfer)
  H3  on every mix, that mix's own dev-learned policy beats FROZEN (per-mix headroom)
  H4  on shifted mixes, P_M1 is worse than the mix-specific policy (mix-specificity)
Decision: THIRD_ORDER_MIX_ROBUST if H1 and H2;
          MIX_INVARIANT_SINGLE_POLICY if all mixes learn the same policy and H1,H3;
          MIX_SHIFT_BREAKS_THIRD_ORDER if H1 and not H2 and H3 and H4;
          PER_MIX_ONLY if H3 and not H2; else NOT_SUPPORTED.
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

OUT = REPO / "CAIN42_RSI_PRIM6_MIXSHIFT_2026-12-13"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
DEV_SEEDS = tuple(range(10021, 10029))
TEST_SEEDS = tuple(range(10031, 10039))
MIXES = {"M1_G3heavy": {"G3": 6, "G2": 2, "G1": 2},
         "M2_G1heavy": {"G1": 6, "G2": 2, "G3": 2},
         "M3_G2heavy": {"G2": 6, "G1": 2, "G3": 2},
         "M4_balanced": {"G1": 4, "G2": 3, "G3": 3}}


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
    learned, dev_stats, test_rows = {}, {}, {}
    for name, counts in MIXES.items():
        dev = precompute_mix(DEV_SEEDS, counts)
        pol, s, o = learn(dev)
        learned[name] = pol
        dev_stats[name] = {"policy": [list(pol[0]), pol[1]], "dev_solve": round(s, 6), "dev_ops": round(o, 1)}
        test_rows[name] = precompute_mix(TEST_SEEDS, counts)
        print("learned", name, pol, "dev", s, o, flush=True)

    p1 = learned["M1_G3heavy"]
    res = {}
    for name, rows in test_rows.items():
        arms = {"P_M1": ev(rows, p1), "FROZEN": ev(rows, P6.FROZEN),
                "HUMAN": ev(rows, P6.HUMAN),
                "P_MIX": ev(rows, learned[name]),
                "RANDOM": (round(st.fmean(P5.eval_policy(rows, p)[0] for p in P5.POLICIES), 6),
                           round(st.fmean(P5.eval_policy(rows, p)[1] for p in P5.POLICIES), 1))}
        # oracle per task
        osol, oops = 0, 0
        for r in rows:
            best = None
            for p in P5.POLICIES:
                s, o, _ = P5.simulate(r, p[0], p[1])
                key = (0 if s else 1, o)
                if best is None or key < best[0]:
                    best = (key, s, o)
            osol += 1 if best[1] else 0
            oops += best[2]
        arms["ORACLE"] = (round(osol / len(rows), 6), round(oops, 1))
        res[name] = {a: {"solve": v[0], "ops": v[1]} for a, v in arms.items()}

    def beats(fam, arm):
        return (res[fam][arm]["solve"] >= res[fam]["FROZEN"]["solve"] - 1e-9
                and res[fam][arm]["ops"] <= 1.0)  # ops compared below with explicit threshold
    def gain(fam, arm):
        return res[fam][arm]["solve"] >= res[fam]["FROZEN"]["solve"] - 1e-9 and \
            res[fam][arm]["ops"] <= 0.90 * res[fam]["FROZEN"]["ops"]

    H = {
        "H1": gain("M1_G3heavy", "P_M1"),
        "H2": all(gain(m, "P_M1") for m in ("M2_G1heavy", "M3_G2heavy", "M4_balanced")),
        "H3": (all(res[m]["P_MIX"]["solve"] >= res[m]["FROZEN"]["solve"] - 1e-9 for m in MIXES)
               and any(gain(m, "P_MIX") for m in ("M2_G1heavy", "M3_G2heavy", "M4_balanced"))),
        "H4": all((res[m]["P_M1"]["ops"] > res[m]["P_MIX"]["ops"]
                   or res[m]["P_M1"]["solve"] < res[m]["P_MIX"]["solve"])
                  for m in ("M2_G1heavy", "M3_G2heavy", "M4_balanced")),
    }
    policy_set = {(tuple(pol[0]), pol[1]) for pol in learned.values()}
    if H["H1"] and H["H2"]:
        verdict = "THIRD_ORDER_MIX_ROBUST"
    elif len(policy_set) == 1 and H["H1"] and H["H3"]:
        verdict = "MIX_INVARIANT_SINGLE_POLICY"
    elif H["H1"] and not H["H2"] and H["H3"] and H["H4"]:
        verdict = "MIX_SHIFT_BREAKS_THIRD_ORDER"
    elif H["H3"] and not H["H2"]:
        verdict = "PER_MIX_ONLY"
    else:
        verdict = "NOT_SUPPORTED"
    out_extra = {"distinct_dev_policies": [list(x[0]) + [x[1]] for x in sorted(policy_set)],
                 "n_distinct_policies": len(policy_set)}
    out = {"schema": "cain42.rsi_prim6.mixshift.v1", "status_line": STATUS,
           "study_id": "RSI-PRIM-6-MIX-SHIFT",
           "label": "ADVERSARIAL_MIX_SHIFT_FALSIFICATION",
           "dev_seeds": list(DEV_SEEDS), "test_seeds": list(TEST_SEEDS),
           "mixes": MIXES, "learned": dev_stats, "results": res, "flags": H,
           "verdict": verdict, "distinct_dev_policies": out_extra["distinct_dev_policies"],
           "n_distinct_policies": out_extra["n_distinct_policies"], "external_replications": 0,
           "note": "Policy simulation over the PRIM-5 grammar table; no engine re-run."}
    (OUT / "PRIM6_MIXSHIFT.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(res, indent=1))
    print("flags", H, "verdict", verdict)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
