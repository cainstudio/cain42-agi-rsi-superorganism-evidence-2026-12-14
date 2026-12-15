"""PRIM-6 mix inference — can the selector infer the deployment mix and switch policies?

The boundary test showed P*=(G3,G2,G1,0.7) is solve-safe but costs +3.0% ops on a G1-only
mix, and that a G1-first policy is cheaper there. The open question: can a controller infer
the mix from OBSERVABLE, label-free statistics (grammar fit success and validation accuracy
on the task's visible splits) and switch policy online?

Stream: 80 tasks per seed, 40 G1-only + 40 G3-only, interleaved by a seeded shuffle.
Batches of 5. For each batch the controller observes, for each grammar, fit success and mean
validation accuracy (visible data only; hidden_eval is never read), then chooses the order:
  G1-first if visible G1 success >= G3 success, else G3-first (P*'s order).
Threshold fixed at 0.7 for both orders, isolating the order decision.

Arms:
  ADAPTIVE   per-batch order from visible stats
  PSTAR      fixed (G3,G2,G1,0.7)
  G1FIRST    fixed (G1,G2,G3,0.7)
  RANDOM     random order per batch
  ORACLE_MIX per-task family known (upper bound for a mix-aware selector)
  ORACLE_TASK best of the 24 policies per task (absolute upper bound)

Hypotheses:
  H1 ADAPTIVE solve >= best fixed solve - 0.01
  H2 ADAPTIVE ops <= 0.85 * PSTAR ops
  H3 ADAPTIVE captures >=80% of ORACLE_MIX's ops saving vs PSTAR
  H4 the controller switches order at least once (not a constant policy)
Decision: MIX_INFERENCE_SUPPORTED iff H1,H2,H3,H4.
"""
from __future__ import annotations

import json
import multiprocessing as mp
import pathlib
import random
import statistics as st
import sys

REPO = pathlib.Path("/root/cain-studio-platform")
sys.path.insert(0, str(REPO))
mp.set_start_method("fork", force=True)

from cain.meta_evo_v10 import prim5_policy_select as P5  # noqa: E402

OUT = REPO / "CAIN42_RSI_PRIM6_MIXINFER_2026-12-13"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
SEEDS = tuple(range(10061, 10069))
BATCH = 5
THR = 0.7
PSTAR = (("G3", "G2", "G1"), THR)
G1F = (("G1", "G2", "G3"), THR)


def stream(seed):
    fams = ["G1"] * 40 + ["G3"] * 40
    rng = random.Random(f"mixinfer|{seed}")
    rng.shuffle(fams)
    return [(fam, seed, vid % 10) for vid, fam in enumerate(fams)]


def precompute(keys):
    with mp.get_context("fork").Pool(8, maxtasksperchild=5) as p:
        return p.map(P5.precompute, keys, chunksize=1)


def visible_stats(batch):
    ok = {"G1": 0, "G3": 0}
    val = {"G1": 0.0, "G3": 0.0}
    n = {"G1": 0, "G3": 0}
    for r in batch:
        for g in ("G1", "G3"):
            c = r["grammars"][g]
            if c["fit_ok"] and c["val"] >= 0.9:
                ok[g] += 1
            val[g] += c["val"]
            n[g] += 1
    return {g: {"success": ok[g] / max(1, n[g]), "val": val[g] / max(1, n[g])} for g in ("G1", "G3")}


def choose_order(batch, default=PSTAR):
    s = visible_stats(batch)
    return G1F if s["G1"]["success"] >= s["G3"]["success"] else PSTAR


def eval_rows(rows, policy):
    out = [P5.simulate(r, policy[0], policy[1]) for r in rows]
    return sum(1 for o in out if o[0]) / len(out), sum(o[1] for o in out)


def main():
    OUT.mkdir(exist_ok=True)
    per_seed = {}
    switches = 0
    for seed in SEEDS:
        keys = stream(seed)
        rows = precompute(keys)
        # adaptive
        a_solve = a_ops = 0
        orders = []
        for i in range(0, len(rows), BATCH):
            b = rows[i:i + BATCH]
            pol = choose_order(b)
            orders.append(pol[0])
            s, o, out = P5.eval_policy(b, pol)
            a_solve += sum(1 for x in out if x[0])
            a_ops += sum(x[1] for x in out)
        switches += sum(1 for i in range(1, len(orders)) if orders[i] != orders[i - 1])
        # fixed and controls
        fixed = {name: eval_rows(rows, pol) for name, pol in
                 (("PSTAR", PSTAR), ("G1FIRST", G1F))}
        rng = random.Random(f"mixinfer|rand|{seed}")
        r_solve = r_ops = 0
        for i in range(0, len(rows), BATCH):
            pol = rng.choice([PSTAR, G1F])
            s, o, out = P5.eval_policy(rows[i:i + BATCH], pol)
            r_solve += sum(1 for x in out if x[0])
            r_ops += sum(x[1] for x in out)
        # per-task oracles
        om_solve = om_ops = 0
        ot_solve = ot_ops = 0
        for r in rows:
            pol = G1F if r["family"] == "G1" else PSTAR
            s, o, _ = P5.simulate(r, pol[0], pol[1])
            om_solve += 1 if s else 0
            om_ops += o
            best = None
            for p in P5.POLICIES:
                s, o, _ = P5.simulate(r, p[0], p[1])
                key = (0 if s else 1, o)
                if best is None or key < best[0]:
                    best = (key, s, o)
            ot_solve += 1 if best[1] else 0
            ot_ops += best[2]
        n = len(rows)
        per_seed[seed] = {
            "ADAPTIVE": {"solve": round(a_solve / n, 6), "ops": a_ops},
            "PSTAR": {"solve": round(fixed["PSTAR"][0], 6), "ops": fixed["PSTAR"][1]},
            "G1FIRST": {"solve": round(fixed["G1FIRST"][0], 6), "ops": fixed["G1FIRST"][1]},
            "RANDOM": {"solve": round(r_solve / n, 6), "ops": r_ops},
            "ORACLE_MIX": {"solve": round(om_solve / n, 6), "ops": om_ops},
            "ORACLE_TASK": {"solve": round(ot_solve / n, 6), "ops": ot_ops},
        }
        print(seed, per_seed[seed], "switches", switches, flush=True)

    agg = {a: {"solve": round(st.fmean(per_seed[s][a]["solve"] for s in SEEDS), 6),
               "ops": round(st.fmean(per_seed[s][a]["ops"] for s in SEEDS), 1)}
           for a in ("ADAPTIVE", "PSTAR", "G1FIRST", "RANDOM", "ORACLE_MIX", "ORACLE_TASK")}
    best_fixed = max(agg["PSTAR"]["solve"], agg["G1FIRST"]["solve"])
    cap = ((agg["PSTAR"]["ops"] - agg["ADAPTIVE"]["ops"])
           / max(1e-9, agg["PSTAR"]["ops"] - agg["ORACLE_MIX"]["ops"]))
    H = {
        "H1": agg["ADAPTIVE"]["solve"] >= best_fixed - 0.01,
        "H2": agg["ADAPTIVE"]["ops"] <= 0.85 * agg["PSTAR"]["ops"],
        "H3": cap >= 0.80,
        "H4": switches > 0,
    }
    verdict = "MIX_INFERENCE_SUPPORTED" if all(H.values()) else "NOT_SUPPORTED"
    out = {"schema": "cain42.rsi_prim6.mixinfer.v1", "status_line": STATUS,
           "study_id": "RSI-PRIM-6-MIX-INFERENCE", "seeds": list(SEEDS), "batch": BATCH,
           "threshold": THR, "aggregate": agg, "capture_of_oracle_saving": round(cap, 4),
           "switches": switches, "flags": H, "verdict": verdict,
           "per_seed": {str(k): v for k, v in per_seed.items()},
           "external_replications": 0,
           "note": "Order chosen from visible grammar fit/validation stats only; hidden_eval never read by the controller."}
    (OUT / "PRIM6_MIXINFER.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(agg, indent=1))
    print("capture", cap, "switches", switches, "flags", H, "verdict", verdict)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
