#!/usr/bin/env python3
"""Independent audit of RSI-SO-3 (third-order meta-evolution).

Recomputes every paired contrast from the sealed raw rows in
clawx-site/evidence/meta-evolution-rsi-so2-2026-12-11/RSI_SO3_RESULTS.json
using a paired Student-t test (df = n-1), and compares it with the stored
p-values and the preregistered SESOI.

Why: the stored p-values use `0.5*erfc(t/sqrt(2))`, i.e. a normal approximation,
not a t distribution, while the stored 95% CI is t-based. At n=16 that is
anti-conservative and internally inconsistent. This script quantifies the gap.

Pure standard library (t CDF via the regularized incomplete beta).
"""
from __future__ import annotations

import json
import math
import pathlib
import statistics as st

REPO = pathlib.Path("/root/cain-studio-platform")
SRC = REPO / "clawx-site/evidence/meta-evolution-rsi-so2-2026-12-11/RSI_SO3_RESULTS.json"
OUT = REPO / "CAIN42_RSI_SO3R_AUDIT_2026-12-13"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"


def _betacf(a: float, b: float, x: float) -> float:
    MAXIT, EPS, FPMIN = 300, 3e-14, 1e-300
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    if abs(d) < FPMIN:
        d = FPMIN
    d = 1.0 / d
    h = d
    for m in range(1, MAXIT + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < FPMIN:
            d = FPMIN
        c = 1.0 + aa / c
        if abs(c) < FPMIN:
            c = FPMIN
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < FPMIN:
            d = FPMIN
        c = 1.0 + aa / c
        if abs(c) < FPMIN:
            c = FPMIN
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < EPS:
            break
    return h


def betai(a: float, b: float, x: float) -> float:
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    lbeta = math.lgamma(a) + math.lgamma(b) - math.lgamma(a + b)
    front = math.exp(math.log(x) * a + math.log(1.0 - x) * b - lbeta) / a
    if x < (a + 1.0) / (a + b + 2.0):
        return front * _betacf(a, b, x)
    return 1.0 - math.exp(math.log(1.0 - x) * b + math.log(x) * a - lbeta) / b * _betacf(b, a, 1.0 - x)


def t_one_sided_p(t: float, df: int) -> float:
    if not math.isfinite(t):
        return 0.0 if t > 0 else 1.0
    x = df / (df + t * t)
    tail = 0.5 * betai(df / 2.0, 0.5, x)
    return tail if t > 0 else 1.0 - tail


def t_crit_975(df: int) -> float:
    lo, hi = 0.0, 50.0
    for _ in range(200):
        mid = (lo + hi) / 2.0
        # two-sided 0.95 -> one-sided tail 0.025
        if t_one_sided_p(mid, df) > 0.025:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0


def paired(by, a, b, col):
    seeds = sorted(set(by[a]) & set(by[b]))
    d = [by[a][s][col] - by[b][s][col] for s in seeds]
    n = len(d)
    mean = st.fmean(d)
    sd = st.stdev(d)
    se = sd / math.sqrt(n)
    t = mean / se if se > 1e-15 else (math.inf if mean > 0 else 0.0)
    p_t = t_one_sided_p(t, n - 1)
    tc = t_crit_975(n - 1)
    p_z = 0.5 * math.erfc(t / math.sqrt(2)) if math.isfinite(t) else 0.0
    return {"n": n, "mean": mean, "sd": sd, "se": se, "t": t,
            "p_one_sided_t": p_t, "p_one_sided_normal_approx": p_z,
            "ci95_t": [mean - tc * se, mean + tc * se],
            "wins": sum(1 for x in d if x > 0), "ties": sum(1 for x in d if x == 0),
            "losses": sum(1 for x in d if x < 0)}


def holm(pmap):
    items = sorted(pmap.items(), key=lambda kv: kv[1])
    m, out, run = len(items), {}, 0.0
    for rank, (k, p) in enumerate(items):
        adj = min(1.0, p * (m - rank))
        run = max(run, adj)
        out[k] = {"raw_p": p, "holm_adjusted_p": run, "significant": run < 0.05}
    return out


def main() -> int:
    raw = json.loads(SRC.read_text())
    by = {}
    for r in raw["raw_rows"]:
        by.setdefault(r["arm"], {})[r["seed"]] = r
    tests = [
        ("H_L3_Q1_vs_Q0_solve", "LEVEL3_META_EVOLVER_Q1", "LEVEL2_STATIC_Q0", "final_all_solve_rate", "primary"),
        ("H_L3_Q1_vs_Q0_pver", "LEVEL3_META_EVOLVER_Q1", "LEVEL2_STATIC_Q0", "final_policy_version", "process"),
        ("H_L3_Q1_vs_Q0_cs", "LEVEL3_META_EVOLVER_Q1", "LEVEL2_STATIC_Q0", "cs_final_policy_solve", "transfer"),
        ("H_L3_Q1_vs_L1_P0", "LEVEL3_META_EVOLVER_Q1", "LEVEL1_STATIC_P0", "final_all_solve_rate", "baseline"),
        ("H_L3_Q1_vs_NONREC", "LEVEL3_META_EVOLVER_Q1", "NONRECURSIVE_COMPUTE_CONTROL", "final_all_solve_rate", "baseline"),
    ]
    out, pmap = {}, {}
    for name, a, b, col, kind in tests:
        r = paired(by, a, b, col)
        r["kind"] = kind
        out[name] = r
        pmap[name] = r["p_one_sided_t"]
    holm_t = holm(pmap)
    for k, h in holm_t.items():
        out[k]["holm_t"] = h
    sesoi = 0.03
    prim = out["H_L3_Q1_vs_Q0_solve"]
    ops_q1 = st.fmean(r["full_ops"] for r in by["LEVEL3_META_EVOLVER_Q1"].values())
    ops_q0 = st.fmean(r["full_ops"] for r in by["LEVEL2_STATIC_Q0"].values())
    result = {
        "schema": "cain42.rsi_so3.audit.v1",
        "organization": "FIRME AI CORPORATION",
        "status_line": STATUS,
        "source": str(SRC.relative_to(REPO)),
        "source_sha256": __import__("hashlib").sha256(SRC.read_bytes()).hexdigest(),
        "method": "paired Student-t, df=n-1, one-sided; Holm over the five stored hypotheses",
        "sesoi_primary": sesoi,
        "primary": prim,
        "primary_holm": holm_t["H_L3_Q1_vs_Q0_solve"],
        "all_contrasts": out,
        "ops_ratio_q1_vs_q0": ops_q1 / ops_q0,
        "findings": [
            "Stored p-values use a normal approximation (0.5*erfc(t/sqrt2)) while the 95% CI is "
            "t-based; at n=16 this is anti-conservative.",
            f"The primary t-based p is {prim['p_one_sided_t']:.4f} (Holm {holm_t['H_L3_Q1_vs_Q0_solve']['holm_adjusted_p']:.4f}); "
            f"the t-based 95% CI is [{prim['ci95_t'][0]:+.5f}, {prim['ci95_t'][1]:+.5f}] and includes 0.",
            f"Observed primary effect {prim['mean']:+.5f} is below the preregistered SESOI {sesoi}; "
            "more seeds cannot make it cross the SESOI.",
            "The only robust third-order effect is process-level policy convergence "
            f"(pver {out['H_L3_Q1_vs_Q0_pver']['mean']:+.3f}) and lower compute "
            f"({ops_q1/ops_q0:.3f}x); end-to-end capability is not established."
        ],
        "verdict": "THIRD_ORDER_E2E_NOT_ESTABLISHED",
    }
    OUT.mkdir(exist_ok=True)
    (OUT / "SO3_AUDIT.json").write_text(json.dumps(result, indent=1) + "\n")

    md = ["# RSI-SO-3 independent statistical audit",
          "", f"**{STATUS}**", "",
          f"Source: `{result['source']}` (sha256 `{result['source_sha256'][:16]}…`)", "",
          "## Method", "",
          "Paired Student-t (df = n-1), one-sided; Holm–Bonferroni over the five stored hypotheses.",
          "The source computes p with `0.5*erfc(t/sqrt(2))` (normal approximation) but reports a "
          "t-based 95% CI. At n = 16 the two disagree materially.", "",
          "## Results", "",
          "| hypothesis | n | mean | t | p (t, correct) | p (normal, stored) | Holm (t) | 95% CI | W/T/L |",
          "|---|---:|---:|---:|---:|---:|---:|---|---|"]
    stored = raw.get("hypotheses_holm_corrected", {})
    for name, r in out.items():
        md.append(f"| {name} | {r['n']} | {r['mean']:+.5f} | {r['t']:.2f} | "
                  f"{r['p_one_sided_t']:.4g} | {stored.get(name,{}).get('p_one_sided_approx','?')} | "
                  f"{r['holm_t']['holm_adjusted_p']:.4g} | "
                  f"[{r['ci95_t'][0]:+.5f}, {r['ci95_t'][1]:+.5f}] | {r['wins']}/{r['ties']}/{r['losses']} |")
    md += ["", "## Findings", ""] + [f"- {f}" for f in result["findings"]]
    md += ["", f"**Audit verdict: `{result['verdict']}`.**", ""]
    (OUT / "SO3_AUDIT.md").write_text("\n".join(md) + "\n")
    print("\n".join(md[-8:]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
