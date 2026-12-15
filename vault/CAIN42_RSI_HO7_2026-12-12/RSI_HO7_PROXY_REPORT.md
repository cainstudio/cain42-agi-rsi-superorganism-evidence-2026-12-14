# RSI-HO-7 — OUT-OF-SAMPLE STRUCTURAL-PROXY VALIDATION

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. Experiment design

- **Round 1:** 10 new architectures absent from the frozen pool. A structural
  discovery-breadth proxy was computed blind, then a cold-start board was run on
  8 fresh seeds.
- **Round 2:** 10 new architectures. A revised proxy was learned from the
  round-1 board only, frozen, then tested out-of-sample on a new board.
- **Round 3:** the selected candidate was confirmed against the compute-matched
  nonrecursive control on 48 fresh drand seeds.

## 2. Round 1 — the naive proxy fails

- Proxy Top-1: `HO7_NEW_F`
- Board Top-1: `HO7_NEW_H`
- Top-1 match: **False**
- Spearman ρ: **−0.006** (chance)

The falsifier was met. The naive structural proxy did not predict cold-start
architecture quality.

## 3. Round 2 — revised proxy predicts capability

The round-1 board showed strong feature signals: `sequential_racing` negative
(ρ≈−0.82), `agnostic_synergy` positive (ρ≈0.80), `thompson_bandit` positive
(ρ≈0.60), `screen_k` positive (ρ≈0.36). A simple linear proxy was frozen before
the round-2 board:

```
proxy2 = 0.30*screen_k − 0.80*sequential_racing + 0.60*agnostic_synergy
       + 0.50*thompson_bandit + 0.10*plateau + 0.10*max_arity − 0.05*cand_cap
```

Round-2 board (8 fresh seeds, 10 new architectures):

- Proxy Top-1: **R2_B**
- Board Top-1: **R2_B**
- Top-1 match: **True**
- Spearman ρ: **0.813**

The proxy predicts capability rank out-of-sample.

## 4. The compute problem

The capability Top-1 `R2_B` was confirmed against CM on 48 fresh seeds:

- R2_B − CM: **+0.4013** (95% CI +0.3608 to +0.4418; 0 FP)
- Ops ratio: **1.1502×** → **fails the 1.10× gate**. Verdict:
  `PROXY_R2_NOT_SUPPORTED`.

The board itself shows why: R2_B and R2_D are the highest-capability
architectures but cost ~27.5–27.7k ops; R2_G is slightly lower capability
(0.580 board) at ~25.3k ops, inside the CM budget.

## 5. Compute-constrained proxy — the selected candidate passes

A compute-constrained selector chooses the best board candidate whose measured
ops are inside the 1.10× CM budget. That is **R2_G**.

Fresh 48-seed confirmation:

| Arm | Unseen mean | Ops | FP |
|---|---:|---:|---:|
| R2_G | **0.5665** | 25,010 | 0 |
| COMPUTE_MATCHED | 0.3740 | 25,852 | 0 |

- R2_G − CM: **+0.1925**
- 95% CI: **+0.1281 to +0.2568**
- Ops ratio: **0.9674×**
- False positives: **0**
- **Verdict: `PROXY_R2G_SUPPORTED`**

This is the first proxy-derived architecture that beats the compute-matched
nonrecursive control **and** stays inside the compute budget.

## 6. Exact interpretation

| Claim | Status |
|---|---|
| Naive structural proxy predicts architecture quality | **FAIL (chance)** |
| Revised proxy predicts capability rank out-of-sample | **PASS** (ρ=0.813, Top-1 match) |
| Capability Top-1 selected candidate beats CM within 1.10× | **FAIL** (1.150×) |
| **Compute-constrained proxy candidate R2_G beats CM within 1.10×** | **PASS** (+0.1925 at 0.9674×) |
| The compute constraint used measured board ops, not a blind op proxy | **LIMITATION** |

The remaining methodological gap: the compute constraint uses the board's
measured operations. A fully blind selector needs a structural op-cost proxy.
That is the next experiment; it does not invalidate the R2_G confirmation, but
it limits the claim to "compute-constrained selection," not fully blind
end-to-end selection.

## 7. Evidence

- `RSI_HO7_PROXY_BOARD.json` — round 1
- `RSI_HO7_PROXY_ROUND2.json` — round 2 (ρ=0.813, Top-1 match)
- `RSI_HO7_R2G_RESULTS.json` — fresh 48-seed confirmation (+0.1925, 0.9674×)
- `RSI_HO7_R2G_PREREGISTRATION.json` + RFC-3161 `.tsr`
- `verify_ho7_r2g.py`
- External replication: **0**
