#!/usr/bin/env python3
"""Dependency-free reproduction kit v3 — cross-modality transfer (strings).

Different input modality and atom catalog from v1/v2 (integer lists). Ten
string->int atoms; policies: passive, fixed, random, active (entropy),
reversed (anti-informative).

Preregistered predictions in PREDICTIONS_V3.json:
  P1 active@1 >= 0.50
  P2 active@1 - passive@1 >= 0.15
  P3 active@1 - random@1 >= 0.15
  P4 active@2 >= 0.95
  P5 reversed@1 <= passive@1
Any failure means the mechanism does not transfer to this modality.

Stdlib only. Run: python3 active_probe_repro_v3.py [--out run_output_v3.json]
"""
from __future__ import annotations
import argparse, json, math, random

ALPHA = "abcABC012()[]"


def longest_run(s: str) -> int:
    if not s:
        return 0
    best = cur = 1
    for i in range(1, len(s)):
        cur = cur + 1 if s[i] == s[i - 1] else 1
        best = max(best, cur)
    return best


def bracket_depth(s: str) -> int:
    d = best = 0
    for c in s:
        if c in "([":
            d += 1
            best = max(best, d)
        elif c in ")]":
            d = max(0, d - 1)
    return best


ATOMS = {
    "length": lambda s: len(s),
    "vowels": lambda s: sum(1 for c in s if c.lower() in "aeiou"),
    "digits": lambda s: sum(1 for c in s if c.isdigit()),
    "uppers": lambda s: sum(1 for c in s if c.isupper()),
    "distinct": lambda s: len(set(s)),
    "longest_run": longest_run,
    "bracket_depth": bracket_depth,
    "adj_pairs": lambda s: sum(1 for i in range(1, len(s)) if s[i] == s[i - 1]),
    "pal_score": lambda s: sum(1 for i in range(len(s) // 2) if s[i] == s[-1 - i]),
    "alpha": lambda s: sum(1 for c in s if c.isalpha()),
}
NAMES = list(ATOMS)
MODES = ("passive", "fixed", "random", "active", "reversed")
K_GRID = (1, 2)


def make_pool(seed: int, n: int = 100) -> list[str]:
    rng = random.Random(seed)
    return ["".join(rng.choice(ALPHA) for _ in range(rng.randint(5, 12))) for _ in range(n)]


def entropy(C: list[str], x: str) -> float:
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
        "P1_active_at_1_ge_0.50": success["active@1"] >= 0.50,
        "P2_active_minus_passive_at_1_ge_0.15": success["active@1"] - success["passive@1"] >= 0.15,
        "P3_active_minus_random_at_1_ge_0.15": success["active@1"] - success["random@1"] >= 0.15,
        "P4_active_at_2_ge_0.95": success["active@2"] >= 0.95,
        "P5_reversed_at_1_le_passive_at_1": success["reversed@1"] <= success["passive@1"],
    }
    out = {
        "schema": "cain42.external_repro.active_probe.v3",
        "implementation": "cross-modality transfer: 10 string atoms; stdlib only",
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
