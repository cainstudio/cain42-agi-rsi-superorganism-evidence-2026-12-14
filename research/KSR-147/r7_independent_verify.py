#!/usr/bin/env python3
"""KSR-147 Phase 1: INDEPENDENT verification of the KSR-146 R7 claim.

KSR-146 (KSR146_R7_STATISTICAL_VALIDATION.md) claims R7 is "valid with a conservative
ICC" — specifically deff-adjusted Clopper-Pearson with ICC inflated by +0.2 (capped 0.9)
reaches >=0.95 coverage at the gate boundary, and that the permutation/cluster-t
"safeguard" adds little. This script independently re-tests that claim:

  1. Reproduce the KSR-146 grid (mu=0.01, rho in {0.05,0.1,0.3}, C in {100,200}).
  2. Generalize: held-out rho values (0.02, 0.15, 0.4, 0.5), held-out C (75, 150, 300),
     skew cluster sizes, rare failures (mu=0.001, 0.005), boundary (mu=0).
  3. Misspecification: logit-normal rates and a two-component mixture (adversarial).

Reproducibility: every draw passes through the seeded Generator. Same seed -> same JSON.

Methods:
  M0 iid CP
  M1 deff-CP point ICC          (KSR-144 R6 proposal, disproven)
  M2 deff-CP ICC+0.2 margin     (the KSR-146 "R7" recommendation, C_deff_ub)
  M3 R7 two-part gate = max(M2, cluster-t)   (the KSR-146 "D_r7_gate")
  M4 Bayesian beta-binomial grid posterior
  M5 cluster-robust sandwich
"""
from __future__ import annotations
import json
import numpy as np
from scipy import special, stats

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
    C = len(k)
    N = int(m.sum())
    if C <= 1 or N <= C:
        return 0.0
    p = k / np.maximum(m, 1)
    pb = k.sum() / N
    m0 = (N - (m * m).sum() / N) / (C - 1)
    msb = (m * (p - pb) ** 2).sum() / (C - 1)
    msw = (m * p * (1 - p)).sum() / (N - C)
    if msb + (m0 - 1) * msw <= 0:
        return 0.0
    return float(np.clip((msb - msw) / (msb + (m0 - 1) * msw), 0.0, 0.99))


def deff_cp(k, m, mode):
    N = int(m.sum())
    rho = anova_icc(k, m)
    if mode == "point":
        r = rho
    elif mode == "margin":          # KSR-146 C_deff_ub
        r = min(0.9, rho + 0.2)
    else:
        r = rho
    deff = 1 + (m.mean() - 1) * r
    return cp_upper(k.sum() / deff, max(1.0, N / deff))


def cluster_t_upper(k, m):
    C = len(k)
    p = k / np.maximum(m, 1)
    pbar = p.mean()
    sd = p.std(ddof=1)
    if sd == 0:
        sd = 1e-6
    return float(min(1.0, pbar + stats.t.ppf(0.95, C - 1) * sd / np.sqrt(C)))


def bayes_bb(k, m, mu_grid, rho_grid):
    karr = k.astype(np.float64)
    marr = m.astype(np.float64)
    const = (special.gammaln(marr + 1) - special.gammaln(karr + 1)
             - special.gammaln(marr - karr + 1)).sum()
    loglik = np.zeros((len(mu_grid), len(rho_grid)))
    for i, mu in enumerate(mu_grid):
        for j, rho in enumerate(rho_grid):
            a, b = beta_from(mu, rho)
            base = special.betaln(a, b)
            loglik[i, j] = (special.betaln(a + karr, b + marr - karr) - base).sum() + const
    logpost = loglik - loglik.max()
    post = np.exp(logpost)
    post /= post.sum()
    pmu = post.sum(axis=1)
    cmu = np.cumsum(pmu)
    idx = int(np.searchsorted(cmu, CONF))
    return float(mu_grid[min(idx, len(mu_grid) - 1)])


def sandwich(k, m):
    N = int(m.sum())
    C = len(k)
    if C <= 1 or N == 0:
        return 1.0
    pbar = k.sum() / N
    resid = k - pbar * m
    var = (resid ** 2).sum() * (C / (C - 1)) / (N * N)
    return float(min(1.0, pbar + 1.6448536269514722 * np.sqrt(var)))


def make_dgp(rng, mu, rho, C, sizes, misspec=None):
    if sizes == "equal":
        m = np.full(C, 10, dtype=np.int64)
    elif sizes == "unequal":
        m = rng.integers(2, 21, size=C).astype(np.int64)
    else:  # skew
        m = np.clip(np.floor(np.exp(rng.normal(2.0, 0.8, size=C))).astype(np.int64), 1, 60)

    if misspec == "logit_normal":
        eta = rng.normal(np.log(mu / (1 - mu)) if 0 < mu < 1 else -4.0, 0.8 + 1.5 * rho, size=C)
        p = 1.0 / (1.0 + np.exp(-eta))
    elif misspec == "two_component":
        split = max(1, int(0.85 * C))
        plow = mu * 0.2
        phigh = mu + 0.9 * (1 - mu) * rho if rho > 0 else mu
        p = np.concatenate([np.full(split, plow), np.full(C - split, phigh)])
    else:
        if mu <= 0.0:
            p = np.zeros(C)
        else:
            a, b = beta_from(mu, rho)
            p = rng.beta(a, b, size=C)
    p = np.clip(p, 0.0, 1.0)
    k = rng.binomial(m, p).astype(np.int64)
    return k, m


METHODS = {
    "M0_iid_CP": lambda k, m: cp_upper(k.sum(), int(m.sum())),
    "M1_deff_point": lambda k, m: deff_cp(k, m, "point"),
    "M2_deff_icc_margin02": lambda k, m: deff_cp(k, m, "margin"),
    "M5_sandwich": sandwich,
}


def run_cfg(rng, methods, mu, rho, C, sizes, trials, misspec=None, bayes=None):
    res = {mn: dict(cov=0, fa=0, ub=0.0) for mn in methods}
    if bayes:
        res["M4_bayes_bb"] = dict(cov=0, fa=0, ub=0.0)
    for _ in range(trials):
        k, m = make_dgp(rng, mu, rho, C, sizes, misspec)
        for mn, f in methods.items():
            ub = f(k, m)
            res[mn]["cov"] += (ub >= mu)
            res[mn]["ub"] += ub
            if mu == TARGET:
                res[mn]["fa"] += (ub <= TARGET)
        if bayes:
            ub = bayes_bb(k, m, bayes[0], bayes[1])
            res["M4_bayes_bb"]["cov"] += (ub >= mu)
            res["M4_bayes_bb"]["ub"] += ub
            if mu == TARGET:
                res["M4_bayes_bb"]["fa"] += (ub <= TARGET)
    out = {}
    for mn in res:
        d = res[mn]
        out[mn] = dict(coverage=round(d["cov"] / trials, 4),
                       false_acceptance=round(d["fa"] / trials, 4) if mu == TARGET else None,
                       mean_ub=round(d["ub"] / trials, 5))
    return out


def main():
    rng = np.random.default_rng(SEED)
    mu_grid = np.logspace(-4, np.log10(0.5), 40)
    rho_grid = np.logspace(-2.3, np.log10(0.99), 20)
    out = {"seed": SEED, "conf": CONF, "target": TARGET}

    # 1. Reproduce the KSR-146 grid exactly
    out["reproduce_ksr146_grid"] = {}
    for rho in [0.05, 0.1, 0.3]:
        for C in [100, 200]:
            key = f"mu=0.01_rho={rho}_C={C}_unequal"
            out["reproduce_ksr146_grid"][key] = run_cfg(
                rng, METHODS, 0.01, rho, C, "unequal", 2000)

    # 2. Generalization: held-out rho and C, plus R7 gate (max(M2, cluster-t))
    out["generalization"] = {}
    for (rho, C, sizes) in [(0.02, 100, "unequal"), (0.15, 100, "unequal"),
                            (0.4, 100, "unequal"), (0.5, 100, "unequal"),
                            (0.3, 75, "unequal"), (0.3, 150, "unequal"),
                            (0.3, 300, "unequal"), (0.3, 100, "skew"),
                            (0.4, 200, "skew")]:
        key = f"mu=0.01_rho={rho}_C={C}_{sizes}"
        out["generalization"][key] = run_cfg(rng, METHODS, 0.01, rho, C, sizes, 2000)
        # add R7 gate (max of M2 and cluster-t) recomputed per-trial
        rng2 = np.random.default_rng(SEED ^ 0xA11CE)
        cov = fa = ub = 0
        TR = 2000
        for _ in range(TR):
            k, m = make_dgp(rng2, 0.01, rho, C, sizes)
            g = max(deff_cp(k, m, "margin"), cluster_t_upper(k, m))
            cov += (g >= 0.01); fa += (g <= 0.01); ub += g
        out["generalization"][key]["M3_R7_gate"] = dict(
            coverage=round(cov / TR, 4), false_acceptance=round(fa / TR, 4),
            mean_ub=round(ub / TR, 5))

    # 3. Rare failures + boundary (does the +0.2 margin still cover?)
    out["rare_and_boundary"] = {}
    for (mu, rho, C) in [(0.001, 0.3, 100), (0.005, 0.3, 100), (0.0, 0.3, 100),
                         (0.001, 0.1, 200), (0.02, 0.3, 100)]:
        key = f"mu={mu}_rho={rho}_C={C}_unequal"
        out["rare_and_boundary"][key] = run_cfg(rng, METHODS, mu, rho, C, "unequal", 2000)

    # 4. Misspecification / adversarial (validity must survive these)
    out["misspecification"] = {}
    for misspec in ["logit_normal", "two_component"]:
        key = f"mu=0.01_rho=0.3_C=100_{misspec}"
        out["misspecification"][key] = run_cfg(rng, METHODS, 0.01, 0.3, 100, "unequal",
                                               2000, misspec=misspec)

    # 5. Bayesian comparison on a few boundary points (costly; reduced trials)
    out["bayesian"] = {}
    for (mu, rho, C) in [(0.01, 0.3, 100), (0.01, 0.1, 100), (0.005, 0.3, 100)]:
        key = f"mu={mu}_rho={rho}_C={C}"
        out["bayesian"][key] = run_cfg(rng, {}, mu, rho, C, "unequal", 200,
                                       bayes=(mu_grid, rho_grid))

    json.dump(out, open("r7_independent_results.json", "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
