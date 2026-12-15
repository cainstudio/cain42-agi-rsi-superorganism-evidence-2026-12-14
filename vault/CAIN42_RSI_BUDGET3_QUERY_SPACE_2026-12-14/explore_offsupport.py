#!/usr/bin/env python3
"""EXPLORATORY (not confirmatory) probe for the next cycle.

The confirmatory study evaluates every hypothesis on inputs drawn from the declared length
grid (1 .. 2T+6), the same support as the query pool. That is a confound: query-space closure
may look sound only because the evaluation lives on the support the pool spans.

This probe asks whether a POOL-closed identification survives inputs *outside* that support
(lengths 2T+7 .. 4T, same value range). It is exploratory: it was designed after the
confirmatory verdict, it has no frozen thresholds, and it is reported only to aim the next
preregistration. It must not be read as a confirmatory result.
"""
from __future__ import annotations

import json
import pathlib
import random
import statistics as st
import sys

REPO = pathlib.Path("/root/cain-studio-platform")
sys.path.insert(0, str(REPO))

from cain.meta_evo_v10 import probe_starvation as PS  # noqa: E402

OUT = REPO / "CAIN42_RSI_BUDGET3_QUERY_SPACE_2026-12-14"
N_OFF = 512
ARMS = ("POOL_LOG", "CHECK_FULL_LOG")
SETUP = {"POOL_LOG": ("pool", "log", 0, "full"), "CHECK_FULL_LOG": ("check", "log", None, "full")}


def run(sp, task, seed):
    members, pred, _ = PS.prepare(sp, task)
    if not members:
        return None
    cid = PS.cid_of(pred, members)
    _sig, kid, _ = PS.kid_of(sp, members, task["check"])
    idx = list(range(len(task["pool"])))
    out = {}
    for name in ARMS:
        kind, rule, m, _scope = SETUP[name]
        ids = cid if kind == "pool" else kid
        planned = PS.budget_for(rule, members, pred, ids, idx)[0]
        r = PS.run_arm(sp, task, members, pred, cid, kid, kind, planned,
                       task["hidden"], idx)
        if not r["ident"]:
            out[name] = {"ident": False, "refuted": None}
            continue
        cand = sp[r["member"]][1]
        rng = random.Random(f"offsupport|{seed}|{task['T']}|{task['k']}|{task['red']}|{name}")
        T = task["T"]
        ref, wit = False, None
        for _ in range(N_OFF):
            x = [rng.randint(-9, 9) for _ in range(rng.randint(2 * T + 7, 4 * T))]
            if PS.safe(cand, x) != task["true"](x):
                ref, wit = True, x
                break
        out[name] = {"ident": True, "refuted": ref, "witness_len": len(wit) if wit else None}
    return out


def main():
    grid = [(T, k, r) for T in (8, 10, 12) for k in (2, -2)
            for r in ("sum", "max", "last", "abs_max")]
    seeds = (133507, 144445)
    res = {}
    for name in ("S1", "S2", "S3"):
        sp = PS.SPACES[name]
        acc = {a: [] for a in ARMS}
        for s in seeds:
            for T, k, r in grid:
                for i in range(3):
                    o = run(sp, PS.build_q(T, k, r, s * 100 + i, True), s)
                    if o is None:
                        continue
                    for a in ARMS:
                        acc[a].append(o[a])
        res[name] = {}
        for a in ARMS:
            ident = [x for x in acc[a] if x["ident"]]
            ref = [x for x in ident if x["refuted"] is not None]
            res[name][a] = {
                "n_tasks": len(acc[a]), "identified": len(ident),
                "refuted_off_support": (round(st.fmean(1 if x["refuted"] else 0 for x in ref), 4)
                                        if ref else None),
                "n_audited": len(ref)}
        print(name, json.dumps(res[name]), flush=True)
    (OUT / "EXPLORATORY_OFFSUPPORT.json").write_text(json.dumps(
        {"label": "EXPLORATORY — designed after the confirmatory verdict; not a confirmatory result",
         "n_off_support_inputs": N_OFF,
         "support": "lengths 2T+7 .. 4T, values in [-9,9]",
         "seeds": list(seeds), "tasks_per_space_per_seed": len(grid) * 3,
         "result": res}, indent=1) + "\n")


if __name__ == "__main__":
    main()
