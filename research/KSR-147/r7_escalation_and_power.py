#!/usr/bin/env python3
"""KSR-148 Phase 1: R7 escalation + power quantification (independent).

Answers:
  Q1 Does increasing cluster count C recover >=0.95 coverage (point ICC / +0.2 margin / floor 0.5)?
  Q2 How much gate power does the ICC floor 0.5 lose vs the +0.2 margin?
     (power = P(bound <= 0.01) when the true rate is genuinely below 1%)
  Q3 Confirm the ICC floor 0.5 minimum coverage (mandate Phase 1.4).

Fully seeded (Generator), stdlib+numpy+scipy, bit-reproducible.
"""
import json
import numpy as np
from scipy import stats

SEED = 20261217
CONF = 0.95
TARGET = 0.01


def beta_from(mu, rho):
    if rho <= 0:
        return mu * 1e6, (1 - mu) * 1e6
    rho = min(max(rho, 1e-6), 0.999)
    return mu * (1 - rho) / rho, (1 - mu) * (1 - rho) / rho


def cp_upper(k, n):
    if n <= 0:
        return 1.0
    if k >= n:
        return 1.0
    return stats.beta.ppf(CONF, k + 1, n - k)


def anova_icc(k, m):
    C = len(k); N = int(m.sum())
    if C <= 1 or N <= C:
        return 0.0
    p = k / np.maximum(m, 1); pb = k.sum() / N
    m0 = (N - (m * m).sum() / N) / (C - 1)
    msb = (m * (p - pb) ** 2).sum() / (C - 1)
    msw = (m * p * (1 - p)).sum() / (N - C)
    if msb + (m0 - 1) * msw <= 0:
        return 0.0
    return float(np.clip((msb - msw) / (msb + (m0 - 1) * msw), 0.0, 0.99))


def deff_cp(k, m, mode):
    N = int(m.sum()); rho = anova_icc(k, m)
    if mode == "point":
        r = rho
    elif mode == "margin":
        r = min(0.9, rho + 0.2)
    else:  # floor
        r = max(rho, 0.5)
    deff = 1 + (m.mean() - 1) * r
    return cp_upper(k.sum() / deff, max(1.0, N / deff))


METHODS = {"point": lambda k, m: deff_cp(k, m, "point"),
           "margin02": lambda k, m: deff_cp(k, m, "margin"),
           "floor05": lambda k, m: deff_cp(k, m, "floor")}


def dgp(rng, mu, rho, C):
    m = rng.integers(2, 21, size=C).astype(np.int64)
    if mu <= 0:
        p = np.zeros(C)
    else:
        a, b = beta_from(mu, rho)
        p = rng.beta(a, b, size=C)
    k = rng.binomial(m, p).astype(np.int64)
    return k, m


def main():
    rng = np.random.default_rng(SEED)
    out = {"seed": SEED, "conf": CONF, "target": TARGET}

    # Q1 + Q3: coverage vs C at high ICC (the failing regime)
    out["coverage_vs_C"] = {}
    for rho in [0.4, 0.5, 0.6]:
        for C in [50, 100, 200, 500, 1000]:
            key = f"mu=0.01_rho={rho}_C={C}"
            out["coverage_vs_C"][key] = {}
            for mn, f in METHODS.items():
                cov = 0
                TR = 2000
                for _ in range(TR):
                    k, m = dgp(rng, 0.01, rho, C)
                    cov += (f(k, m) >= 0.01)
                out["coverage_vs_C"][key][mn] = round(cov / TR, 4)

    # Q2: power = P(bound <= 1%) at true rates below 1%
    out["power_at_low_true_rate"] = {}
    for mu_true in [0.005, 0.003, 0.001]:
        for rho in [0.1, 0.3, 0.5]:
            key = f"mu={mu_true}_rho={rho}_C=100"
            out["power_at_low_true_rate"][key] = {}
            for mn, f in METHODS.items():
                passed = 0
                TR = 2000
                for _ in range(TR):
                    k, m = dgp(rng, mu_true, rho, 100)
                    passed += (f(k, m) <= TARGET)
                out["power_at_low_true_rate"][key][mn] = round(passed / TR, 4)

    json.dump(out, open("r7_escalation_results.json", "w"), indent=1)
    print("=== Q1/Q3: coverage vs C at high ICC (want >=0.95; mu=0.01) ===")
    for rho in [0.4, 0.5, 0.6]:
        print(f"rho={rho}:")
        for C in [50, 100, 200, 500, 1000]:
            v = out["coverage_vs_C"][f"mu=0.01_rho={rho}_C={C}"]
            print(f"   C={C:5d} " + "  ".join(f"{mn}={v[mn]}" for mn in METHODS))
    print("\n=== Q2: power at true rates below 1% (fraction of runs bound <= 1%) ===")
    for kk, v in out["power_at_low_true_rate"].items():
        print(f"  {kk:24s} " + "  ".join(f"{mn}={v[mn]}" for mn in METHODS))


if __name__ == "__main__":
    main()
