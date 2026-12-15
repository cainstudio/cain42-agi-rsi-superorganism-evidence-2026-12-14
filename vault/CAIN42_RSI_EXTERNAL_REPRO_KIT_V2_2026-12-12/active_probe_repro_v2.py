#!/usr/bin/env python3
"""Dependency-free reproduction kit v2 — adversarial validation of active probing.

Adds to v1:
  fixed:    the first K probes (no adaptation)
  random:   a random probe each step (adaptive, not information-guided)
  reversed: the minimum-entropy probe (deliberately anti-informative)

Preregistered predictions (falsifiers) in PREDICTIONS.json:
  P1 active@1 >= 0.60
  P2 active@1 - random@1 >= 0.20
  P3 active@1 - fixed@1 >= 0.25
  P4 reversed@1 <= passive@1
  P5 active@2 >= 0.95
Any failed prediction means the mechanism is not reproduced by this kit.

Stdlib only. Run: python3 active_probe_repro_v2.py [--out run_output_v2.json]
"""
from __future__ import annotations
import argparse, json, math, random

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
MODES = ("passive", "fixed", "random", "active", "reversed")
K_GRID = (1, 2)


def make_pool(seed: int, n: int = 100) -> list[list[int]]:
    rng = random.Random(seed)
    return [[rng.randint(-3, 3) for _ in range(rng.randint(5, 8))] for _ in range(n)]


def entropy(C: list[str], x: list[int]) -> float:
    g: dict[int, int] = {}
    for a in C:
        v = ATOMS[a](x)
        g[v] = g.get(v, 0) + 1
    return -sum((c / len(C)) * math.log(c / len(C)) for c in g.values())


def run_trial(hidden: str, seed: int, K: int, mode: str) -> bool:
    pool = make_pool(seed)
    rng = random.Random(seed)
    order = pool[:]
    rng.shuffle(order)
    C = NAMES[:]
    for step in range(K):
        if mode == "passive":
            x = order[step]
        elif mode == "fixed":
            x = pool[step]
        elif mode == "random":
            x = rng.choice(pool)
        elif mode == "active":
            x = max(pool, key=lambda z: entropy(C, z))
        elif mode == "reversed":
            x = min(pool, key=lambda z: entropy(C, z))
        else:
            raise ValueError(mode)
        y = ATOMS[hidden](x)
        C = [a for a in C if ATOMS[a](x) == y]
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
        for mode in MODES:
            hits = sum(int(run_trial(NAMES[sd % len(NAMES)], sd, K, mode)) for sd in range(args.trials))
            success[f"{mode}@{K}"] = round(hits / args.trials, 6)
    predictions = {
        "P1_active_at_1_ge_0.60": success["active@1"] >= 0.60,
        "P2_active_minus_random_at_1_ge_0.20": success["active@1"] - success["random@1"] >= 0.20,
        "P3_active_minus_fixed_at_1_ge_0.25": success["active@1"] - success["fixed@1"] >= 0.25,
        "P4_reversed_at_1_le_passive_at_1": success["reversed@1"] <= success["passive@1"],
        "P5_active_at_2_ge_0.95": success["active@2"] >= 0.95,
    }
    out = {
        "schema": "cain42.external_repro.active_probe.v2",
        "implementation": "reduced independent reimplementation with adversarial policies (12 atoms; stdlib only)",
        "trials": args.trials,
        "success": success,
        "predictions": predictions,
        "passed": all(predictions.values()),
        "note": "Local execution is internal validation, not external replication.",
    }
    text = json.dumps(out, indent=1)
    print(text)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(text + "\n")


if __name__ == "__main__":
    main()
