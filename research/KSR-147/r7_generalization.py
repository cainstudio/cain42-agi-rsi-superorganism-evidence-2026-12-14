"""KSR-147: does the R7 +0.2 ICC margin GENERALIZE beyond its calibration grid?
Vectorized data generation (seeded); per-trial estimator loop. SYNTHETIC ONLY.
"""
import json
import numpy as np
from scipy import stats

SEED = 20261217
CONF = 0.95
TRIALS = 1500
rng = np.random.default_rng(SEED)

def beta_from(mu, rho):
    if rho <= 0:
        return mu * 1e6, (1 - mu) * 1e6
    return mu * (1 - rho) / rho, (1 - mu) * (1 - rho) / rho

def cp_upper(k, n):
    return 1.0 if k >= n else stats.beta.ppf(CONF, k + 1, n - k)

def anova_icc(k, m):
    C = len(k); N = m.sum(); p = k / m; pb = k.sum() / N
    m0 = (N - (m * m).sum() / N) / (C - 1)
    msb = (m * (p - pb) ** 2).sum() / (C - 1)
    msw = (m * p * (1 - p)).sum() / (N - C)
    return max(0.0, min((msb - msw) / (msb + (m0 - 1) * msw), 0.99))

def deff_cp(k, m, mode):
    N = int(m.sum()); rho = anova_icc(k, m)
    r = rho if mode == "est" else (max(rho, 0.5) if mode == "floor" else min(0.9, rho + 0.2))
    deff = 1 + (m.mean() - 1) * r
    return cp_upper(k.sum() / deff, max(1.0, N / deff))

METHODS = {"A_est": lambda k, m: deff_cp(k, m, "est"),
           "B_floor": lambda k, m: deff_cp(k, m, "floor"),
           "C_plus02": lambda k, m: deff_cp(k, m, "ub")}

def gen_data(mu, rho, C, sz, misspec):
    if sz == "uniform": m = rng.integers(2, 21, size=(TRIALS, C))
    elif sz == "skew": m = np.clip(rng.lognormal(2.0, 0.8, size=(TRIALS, C)).astype(int), 1, 60)
    else: m = rng.integers(1, 6, size=(TRIALS, C))
    if not misspec:
        a, b = beta_from(mu, rho)
        p = stats.beta.rvs(a, b, size=(TRIALS, C), random_state=rng)
    else:
        half = int(0.8 * C)
        a1, b1 = beta_from(mu / 2, rho); a2, b2 = beta_from(mu * 6, rho)
        p = np.empty((TRIALS, C))
        p[:, :half] = stats.beta.rvs(a1, b1, size=(TRIALS, half), random_state=rng)
        p[:, half:] = stats.beta.rvs(a2, b2, size=(TRIALS, C - half), random_state=rng)
    k = stats.binom.rvs(m, p, random_state=rng)
    return m, k

def run():
    out = {}
    for mu in [0.005, 0.01, 0.02]:
        for rho in [0.3, 0.5]:
            for C in [50, 200]:
                for sz in ["uniform", "small"]:
                    for ms in [False, True]:
                        m, k = gen_data(mu, rho, C, sz, ms)
                        key = f"mu={mu}_rho={rho}_C={C}_{sz}_ms={int(ms)}"
                        out[key] = {}
                        for name, fn in METHODS.items():
                            cov = fa = 0
                            for t in range(TRIALS):
                                ub = fn(k[t], m[t])
                                cov += (ub >= mu); fa += (ub <= 0.01)
                            out[key][name] = dict(coverage=round(cov / TRIALS, 3),
                                                  false_accept=round(fa / TRIALS, 3))
    return out

if __name__ == "__main__":
    res = run()
    json.dump(res, open("r7_generalization.json", "w"), indent=1)
    for name in METHODS:
        mins = min(v[name]["coverage"] for v in res.values())
        print(f"{name:10s} min_coverage_over_grid={mins:.3f}")
    print("\nworst regimes (rho=0.5, misspecification):")
    for k, v in res.items():
        if "rho=0.5" in k and "ms=1" in k and ("mu=0.005" in k or "mu=0.01" in k):
            print(f"  {k:34s} " + " ".join(f"{n}={v[n]['coverage']}" for n in METHODS))
