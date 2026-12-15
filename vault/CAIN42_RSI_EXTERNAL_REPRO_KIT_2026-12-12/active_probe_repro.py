#!/usr/bin/env python3
"""Dependency-free reproduction kit for the active-probing mechanism.

This is a REDUCED, INDEPENDENT reimplementation of the mechanism studied in
RSI-HO-21, not the CAIN engine.  Twelve list->int atoms form the hypothesis
space; a hidden atom is observed through scalar outputs on probe inputs that the
policy chooses.

Policies:
  passive: a fixed shuffled probe order.
  active:  the probe maximizing the entropy of the current candidate partition.

Claim under test (qualitative):
  active success@1 - passive success@1 >= 0.20
  active success@2 >= 0.95
  passive success@2 <= 0.90

Run:  python3 active_probe_repro.py [--out run_output.json]
Only Python 3 standard library is used.
"""
from __future__ import annotations
import argparse
import json
import math
import random
import statistics as st

ATOMS = {
    "sum": lambda x: sum(x),
    "max": lambda x: max(x) if x else 0,
    "min": lambda x: min(x) if x else 0,
    "last": lambda x: x[-1] if x else 0,
    "first": lambda x: x[0] if x else 0,
    "distinct": lambda x: len(set(x)),
    "sign_changes": lambda x: sum(1 for i in range(1, len(x)) if (x[i] > 0) != (x[i - 1] > 0)),
    "longest_pos": lambda x: max((len(r) for r in "".join("1" if v > 0 else "0" for v in x).split("0")), default=0),
    "abs_sum": lambda x: sum(abs(v) for v in x),
    "count_pos": lambda x: sum(1 for v in x if v > 0),
    "span": lambda x: (max(x) - min(x)) if x else 0,
    "median": lambda x: sorted(x)[len(x) // 2] if x else 0,
}
NAMES = list(ATOMS)
K_GRID = (1, 2, 3)


def make_pool(seed: int, n: int = 100) -> list[list[int]]:
    rng = random.Random(seed)
    return [[rng.randint(-3, 3) for _ in range(rng.randint(5, 8))] for _ in range(n)]


def filter_candidates(C: list[str], x: list[int], y: int) -> list[str]:
    return [a for a in C if ATOMS[a](x) == y]


def entropy_pick(C: list[str], pool: list[list[int]]) -> list[int]:
    best, best_ent = pool[0], -1.0
    for x in pool:
        g: dict[int, int] = {}
        for a in C:
            v = ATOMS[a](x)
            g[v] = g.get(v, 0) + 1
        ent = -sum((c / len(C)) * math.log(c / len(C)) for c in g.values())
        if ent > best_ent:
            best_ent, best = ent, x
    return best


def run_trial(hidden: str, seed: int, K: int, mode: str) -> bool:
    pool = make_pool(seed)
    rng = random.Random(seed)
    order = pool[:]
    rng.shuffle(order)
    C = NAMES[:]
    for step in range(K):
        x = order[step] if mode == "passive" else entropy_pick(C, pool)
        C = filter_candidates(C, x, ATOMS[hidden](x))
        if len(C) <= 1:
            break
    return len(C) == 1 and C[0] == hidden


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None)
    ap.add_argument("--trials", type=int, default=300)
    args = ap.parse_args()
    success: dict[str, float] = {}
    for K in K_GRID:
        for mode in ("passive", "active"):
            hits = 0
            for sd in range(args.trials):
                hidden = NAMES[sd % len(NAMES)]
                hits += int(run_trial(hidden, sd, K, mode))
            success[f"{mode}@{K}"] = round(hits / args.trials, 6)
    claim = {
        "active_minus_passive_at_1": round(success["active@1"] - success["passive@1"], 6),
        "active_at_2": success["active@2"],
        "passive_at_2": success["passive@2"],
    }
    checks = {
        "active_minus_passive_at_1_ge_0.20": claim["active_minus_passive_at_1"] >= 0.20,
        "active_at_2_ge_0.95": claim["active_at_2"] >= 0.95,
        "passive_at_2_le_0.90": claim["passive_at_2"] <= 0.90,
    }
    out = {
        "schema": "cain42.external_repro.active_probe.v1",
        "implementation": "reduced independent reimplementation (12 atoms; stdlib only)",
        "trials": args.trials,
        "success": success,
        "claim": claim,
        "checks": checks,
        "passed": all(checks.values()),
        "note": "Local execution is internal validation, not external replication.",
    }
    text = json.dumps(out, indent=1)
    print(text)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(text + "\n")


if __name__ == "__main__":
    main()
