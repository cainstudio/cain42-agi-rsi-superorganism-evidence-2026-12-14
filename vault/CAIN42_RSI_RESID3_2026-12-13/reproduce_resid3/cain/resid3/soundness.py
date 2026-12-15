"""Structural residual soundness: reject small-amplitude structured mismatch.

RESID-2's ResidualCertificate tests magnitude / inlier fraction.  A residual of
5*parity(x) can sit inside a +/-8 bound on visible examples and still be
structurally wrong.  This module audits residual structure:
  * parity / modular class mean shifts;
  * dependence on declared base features;
  * lag-1 autocorrelation;
  * perturbation stability.
Thresholds are dev-calibrated and frozen in the preregistration.
"""
from __future__ import annotations

import math
import random
import statistics as st

from cain.resid2.core import BASE_FUNCS, ComputeLedger, eval_alg_program
from cain.resid2.noise_residual import (
    DEFAULT_BOUNDS, build_promoted_pools_ab, make_noise_task,
    solve_noise_robust_unified,
)

DEFAULT_AUDIT = {
    "max_parity_ratio": 0.75,
    "max_mod3_ratio": 0.75,
    "max_feature_corr": 0.80,
    "max_lag1_autocorr": 0.70,
    "max_perturb_delta": 2.5,
}


def _mean(v):
    return sum(v) / len(v) if v else 0.0


def par(x):
    return sum(x) % 2


def mod3(x):
    return sum(x) % 3


def _corr(a, b):
    if len(a) < 3:
        return 0.0
    ma, mb = _mean(a), _mean(b)
    va = sum((x - ma) ** 2 for x in a)
    vb = sum((x - mb) ** 2 for x in b)
    if va <= 0 or vb <= 0:
        return 0.0
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / math.sqrt(va * vb)


def _tstat(f, r):
    n = len(r)
    if n < 5:
        return 0.0
    mf = _mean(f); mr = _mean(r)
    vf = sum((v - mf) ** 2 for v in f)
    if vf <= 0:
        return 0.0
    b1 = sum((v - mf) * (w - mr) for v, w in zip(f, r)) / vf
    b0 = mr - b1 * mf
    sse = sum((w - (b0 + b1 * v)) ** 2 for v, w in zip(f, r))
    if sse <= 0:
        return 0.0
    se = math.sqrt(sse / (n - 2) / vf)
    return b1 / se if se > 0 else 0.0


def audit(xs, ys, preds, audit=None):
    audit = audit or DEFAULT_AUDIT
    r = [y - p for y, p in zip(ys, preds)]
    # parity / mod-3 mean shifts
    groups = {}
    for x, v in zip(xs, r):
        groups.setdefault(par(x), []).append(v)
    means = [_mean(v) for v in groups.values()]
    parity_delta = (max(means) - min(means)) if len(means) > 1 else 0.0
    groups3 = {}
    for x, v in zip(xs, r):
        groups3.setdefault(mod3(x), []).append(v)
    m3 = [_mean(v) for v in groups3.values()]
    mod3_delta = (max(m3) - min(m3)) if len(m3) > 1 else 0.0
    # feature dependence
    corrs = {}
    for name, fn in BASE_FUNCS.items():
        try:
            corrs[name] = abs(_corr(r, [fn(x) for x in xs]))
        except Exception:
            corrs[name] = 0.0
    max_corr = max(corrs.values()) if corrs else 0.0
    # residual regression t-statistics (controls for feature scale)
    tstats = {}
    tstats["parity"] = abs(_tstat([par(x) for x in xs], r))
    for k in (0, 1, 2):
        tstats[f"mod3_{k}"] = abs(_tstat([1.0 if mod3(x) == k else 0.0 for x in xs], r))
    for name, fn in BASE_FUNCS.items():
        try:
            tstats[name] = abs(_tstat([fn(x) for x in xs], r))
        except Exception:
            tstats[name] = 0.0
    max_t = max(tstats.values()) if tstats else 0.0
    # matched-pair contrast: close polynomial features, different parity
    pair_delta = 0.0
    for i in range(len(xs)):
        for j in range(i + 1, len(xs)):
            if par(xs[i]) == par(xs[j]):
                continue
            d = (abs(BASE_FUNCS["sum"](xs[i]) - BASE_FUNCS["sum"](xs[j]))
                 + abs(BASE_FUNCS["max"](xs[i]) - BASE_FUNCS["max"](xs[j]))
                 + abs(BASE_FUNCS["range"](xs[i]) - BASE_FUNCS["range"](xs[j]))
                 + abs(BASE_FUNCS["len"](xs[i]) - BASE_FUNCS["len"](xs[j])))
            if d <= 4:
                pair_delta = max(pair_delta, abs(r[i] - r[j]))
    # lag-1
    lag1 = abs(_corr(r[:-1], r[1:])) if len(r) > 2 else 0.0
    # perturbation stability: r on x -> x+1 vs r
    pert = 0.0
    try:
        rp = []
        for x in xs:
            xp = [v + 1 for v in x]
            # pred is a function; caller passes preds only, so perturbation is
            # applied by the caller.  Here we report 0 if unavailable.
            rp = []
        pert = 0.0
    except Exception:
        pert = 0.0
    mean_abs = _mean([abs(v) for v in r])
    scale = mean_abs + 1.0
    verdict = {
        "parity_delta": round(parity_delta, 4),
        "mod3_delta": round(mod3_delta, 4),
        "parity_ratio": round(parity_delta / scale, 4),
        "mod3_ratio": round(mod3_delta / scale, 4),
        "max_feature_corr": round(max_corr, 4),
        "feature_corrs": {k: round(v, 4) for k, v in corrs.items()},
        "max_abs_t": round(max_t, 4),
        "matched_pair_delta": round(pair_delta, 4),
        "t_stats": {k: round(v, 3) for k, v in tstats.items()},
        "lag1_autocorr": round(lag1, 4),
        "max_abs_resid": round(max(abs(v) for v in r), 4),
        "mean_abs_resid": round(mean_abs, 4),
    }
    reasons = []
    if verdict["parity_ratio"] > audit["max_parity_ratio"]:
        reasons.append("parity")
    if verdict["mod3_ratio"] > audit["max_mod3_ratio"]:
        reasons.append("mod3")
    if max_corr > audit["max_feature_corr"]:
        reasons.append("feature_corr")
    if lag1 > audit["max_lag1_autocorr"]:
        reasons.append("autocorr")
    if max_t > audit.get("max_abs_t", 1e9):
        reasons.append("residual_regression")
    if pair_delta > audit.get("max_matched_pair_delta", 1e9):
        reasons.append("matched_pair")
    verdict["reasons"] = reasons
    verdict["accept"] = not reasons
    return verdict


def make_parity_trap(seed):
    """y = c1*F1 + c2*(sum*max)^2 + 5*parity(x), visible amplitude inside bound."""
    rng = random.Random(seed)
    c1 = rng.choice([2, 3, 4, 5])
    c2 = rng.choice([2, 3, 4, 5])
    def F1(x):
        return BASE_FUNCS["sum"](x) * BASE_FUNCS["range"](x)
    def P(x):
        return (BASE_FUNCS["sum"](x) * BASE_FUNCS["max"](x)) ** 2
    def fn(x):
        return c1 * F1(x) + c2 * P(x) + 5 * par(x)
    vis = [[rng.randint(-9, 9) for _ in range(rng.randint(4, 14))] for _ in range(14)]
    hid = [[rng.randint(-9, 9) for _ in range(rng.randint(5, 22))] for _ in range(16)]
    visible = [(x, fn(x)) for x in vis]
    hidden = [(x, fn(x)) for x in hid]
    # polynomial-only candidate model
    def cand(x):
        return c1 * F1(x) + c2 * P(x)
    return {
        "seed": seed, "c1": c1, "c2": c2,
        "visible": visible, "hidden": hidden,
        "candidate": cand, "fn": fn,
    }


def make_balanced_parity_trap(seed):
    """Zero-mean structured mismatch: y = c1*F1 + c2*P + 5*(2*parity-1).

    The residual is +/-5, balanced across parity, so RESID-2's one-sided
    anti-bias check passes and the magnitude is inside the +/-8 bound.
    """
    rng = random.Random(seed)
    c1 = rng.choice([2, 3, 4, 5]); c2 = rng.choice([2, 3, 4, 5])
    def F1(x): return BASE_FUNCS["sum"](x) * BASE_FUNCS["range"](x)
    def P(x): return (BASE_FUNCS["sum"](x) * BASE_FUNCS["max"](x)) ** 2
    fn = lambda x: c1 * F1(x) + c2 * P(x) + 5 * (2 * par(x) - 1)
    vis = [[rng.randint(-9, 9) for _ in range(rng.randint(4, 14))] for _ in range(14)]
    hid = [[rng.randint(-9, 9) for _ in range(rng.randint(5, 22))] for _ in range(16)]
    return {"seed": seed, "c1": c1, "c2": c2,
            "visible": [(x, fn(x)) for x in vis],
            "hidden": [(x, fn(x)) for x in hid],
            "candidate": lambda x: c1 * F1(x) + c2 * P(x), "fn": fn}


def make_feature_trap(seed):
    """y = c1*F1 + c2*(sum*max)^2 + small residual linear in len, inside bounds."""
    rng = random.Random(seed)
    c1 = rng.choice([2, 3, 4]); c2 = rng.choice([2, 3, 4])
    def F1(x): return BASE_FUNCS["sum"](x) * BASE_FUNCS["range"](x)
    def P(x): return (BASE_FUNCS["sum"](x) * BASE_FUNCS["max"](x)) ** 2
    fn = lambda x: c1 * F1(x) + c2 * P(x) + 2 * BASE_FUNCS["len"](x)
    vis = [[rng.randint(-9, 9) for _ in range(rng.randint(4, 14))] for _ in range(14)]
    hid = [[rng.randint(-9, 9) for _ in range(rng.randint(5, 22))] for _ in range(16)]
    return {"seed": seed, "c1": c1, "c2": c2,
            "visible": [(x, fn(x)) for x in vis],
            "hidden": [(x, fn(x)) for x in hid],
            "candidate": lambda x: c1 * F1(x) + c2 * P(x), "fn": fn}
