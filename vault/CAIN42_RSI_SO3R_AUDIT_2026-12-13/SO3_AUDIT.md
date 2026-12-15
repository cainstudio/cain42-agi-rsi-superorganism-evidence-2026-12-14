# RSI-SO-3 independent statistical audit

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

Source: `clawx-site/evidence/meta-evolution-rsi-so2-2026-12-11/RSI_SO3_RESULTS.json` (sha256 `eed887404eccb810…`)

## Method

Paired Student-t (df = n-1), one-sided; Holm–Bonferroni over the five stored hypotheses.
The source computes p with `0.5*erfc(t/sqrt(2))` (normal approximation) but reports a t-based 95% CI. At n = 16 the two disagree materially.

## Results

| hypothesis | n | mean | t | p (t, correct) | p (normal, stored) | Holm (t) | 95% CI | W/T/L |
|---|---:|---:|---:|---:|---:|---:|---|---|
| H_L3_Q1_vs_Q0_solve | 16 | +0.01042 | 1.78 | 0.04808 | 0.03793428569488005 | 0.09616 | [-0.00209, +0.02292] | 5/10/1 |
| H_L3_Q1_vs_Q0_pver | 16 | +0.87500 | 7.00 | 2.14e-06 | 1.279812543885835e-12 | 8.56e-06 | [+0.60857, +1.14143] | 13/3/0 |
| H_L3_Q1_vs_Q0_cs | 16 | +0.01389 | 1.00 | 0.1666 | 0.15865641539174788 | 0.1666 | [-0.01571, +0.04349] | 3/12/1 |
| H_L3_Q1_vs_L1_P0 | 16 | +0.10208 | 6.52 | 4.837e-06 | 3.4964833841727384e-11 | 1.451e-05 | [+0.06872, +0.13545] | 15/1/0 |
| H_L3_Q1_vs_NONREC | 16 | +0.16042 | 17.36 | 1.211e-11 | 7.851411135428525e-68 | 6.053e-11 | [+0.14072, +0.18011] | 16/0/0 |

## Findings

- Stored p-values use a normal approximation (0.5*erfc(t/sqrt2)) while the 95% CI is t-based; at n=16 this is anti-conservative.
- The primary t-based p is 0.0481 (Holm 0.0962); the t-based 95% CI is [-0.00209, +0.02292] and includes 0.
- Observed primary effect +0.01042 is below the preregistered SESOI 0.03; more seeds cannot make it cross the SESOI.
- The only robust third-order effect is process-level policy convergence (pver +0.875) and lower compute (0.858x); end-to-end capability is not established.

**Audit verdict: `THIRD_ORDER_E2E_NOT_ESTABLISHED`.**

