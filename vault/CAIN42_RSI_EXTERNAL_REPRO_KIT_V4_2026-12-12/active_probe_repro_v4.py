#!/usr/bin/env python3
"""Dependency-free reproduction kit v4 — larger space + observation noise.

Twenty string->int atoms (10 from v3 + 10 more), observation y = atom(s) + noise
with noise uniform on {-1,0,+1}, Bayesian posterior over atoms.

Policies: passive, fixed, random, active (posterior predictive entropy),
reversed (minimum entropy).

Preregistered predictions in PREDICTIONS_V4.json:
  P1 active@4 >= 0.65
  P2 active@4 - passive@4 >= 0.20
  P3 active@4 - random@4 >= 0.20
  P4 active@6 >= 0.75
  P5 reversed@4 <= passive@4
Any failure restricts the robustness claim.

Stdlib only. Run: python3 active_probe_repro_v4.py [--out run_output_v4.json]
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


def bigrams(s: str) -> int:
    return len({s[i:i + 2] for i in range(len(s) - 1)})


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
    "consonants": lambda s: sum(1 for c in s if c.isalpha() and c.lower() not in "aeiou"),
    "brackets": lambda s: sum(1 for c in s if c in "()[]"),
    "max_digit": lambda s: max([int(c) for c in s if c.isdigit()] or [0]),
    "min_digit": lambda s: min([int(c) for c in s if c.isdigit()] or [0]),
    "has_upper": lambda s: int(any(c.isupper() for c in s)),
    "starts_alpha": lambda s: int(bool(s) and s[0].isalpha()),
    "ends_bracket": lambda s: int(bool(s) and s[-1] in ")]"),
    "bigrams": bigrams,
    "len_mod3": lambda s: len(s) % 3,
    "digit_sum": lambda s: sum(int(c) for c in s if c.isdigit()),
}
NAMES = list(ATOMS)
MODES = ("passive", "fixed", "random", "active", "reversed")
K_GRID = (2, 4, 6)


def make_pool(seed: int, n: int = 100) -> list[str]:
    rng = random.Random(seed)
    return ["".join(rng.choice(ALPHA) for _ in range(rng.randint(5, 12))) for _ in range(n)]


def normalize(W: list[float]) -> list[float]:
    s = sum(W)
    return [w / s for w in W] if s > 0 else W


def update(W: list[float], x: str, y: int) -> list[float]:
    out = []
    for w, a in zip(W, NAMES):
        out.append(w if abs(y - ATOMS[a](x)) <= 1 else 0.0)
    return normalize(out)


def predictive_entropy(W: list[float], x: str) -> float:
    d: dict[int, float] = {}
    for w, a in zip(W, NAMES):
        if w <= 0:
            continue
        v = ATOMS[a](x)
        for yy in (v - 1, v, v + 1):
            d[yy] = d.get(yy, 0.0) + w / 3.0
    return -sum(p * math.log(p) for p in d.values() if p > 0)


def run_trial(hidden: str, seed: int, K: int, mode: str) -> bool:
    pool = make_pool(seed)
    rng = random.Random(seed)
    order = pool[:]
    rng.shuffle(order)
    W = [1.0 / len(NAMES)] * len(NAMES)
    for step in range(K):
        if mode == "passive":
            x = order[step]
        elif mode == "fixed":
            x = pool[step]
        elif mode == "random":
            x = rng.choice(pool)
        elif mode == "active":
            x = max(pool, key=lambda z: predictive_entropy(W, z))
        elif mode == "reversed":
            x = min(pool, key=lambda z: predictive_entropy(W, z))
        else:
            raise ValueError(mode)
        y = ATOMS[hidden](x) + rng.choice((-1, 0, 1))
        W = update(W, x, y)
        if max(W) >= 0.9:
            break
    i = W.index(max(W))
    return NAMES[i] == hidden and max(W) >= 0.9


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
        "P1_active_at_4_ge_0.65": success["active@4"] >= 0.65,
        "P2_active_minus_passive_at_4_ge_0.20": success["active@4"] - success["passive@4"] >= 0.20,
        "P3_active_minus_random_at_4_ge_0.20": success["active@4"] - success["random@4"] >= 0.20,
        "P4_active_at_6_ge_0.75": success["active@6"] >= 0.75,
        "P5_reversed_at_4_le_passive_at_4": success["reversed@4"] <= success["passive@4"],
    }
    out = {
        "schema": "cain42.external_repro.active_probe.v4",
        "implementation": "20 string atoms, observation noise {-1,0,+1}; stdlib only",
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
