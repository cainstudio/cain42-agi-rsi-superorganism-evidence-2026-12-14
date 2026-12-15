# CROSS-FAMILY TRANSFER — CAPABILITY HOLDS, COMPUTE NEEDS A TIGHTER CAP

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. Question

`M2_AB600` was confirmed on the five domains used by its meta probes. Does its
advantage transfer to four domains that were **never** in its meta phase
(`algebraic`, `graph`, `sequential`, `dynamic`)?

Meta probe domains: `dynamic`-family v4 five-domain set.
Transfer domains: algebraic, graph, sequential, dynamic (v5).
All transfer results use fresh seeds and the protected 4-domain task set.

## 2. Primary result (preregistered, task budget 600)

| Arm | Transfer solve | Full ops | FP |
|---|---:|---:|---:|
| **M2_AB600** | **0.6016** | 29,750 | 0 |
| COMPUTE_MATCHED | 0.2797 | 26,156 | 0 |

- **+0.3219** (95% CI +0.2725 to +0.3713), **31/32 wins**.
- Ops ratio: **1.1374×** → above the 1.10 gate.
- **Verdict: `TRANSFER_FAIL`** — capability transfers, compute does not.

Per-domain means show the transfer is broad, not driven by one family:

| Domain | M2_AB600 | CM |
|---|---:|---:|
| algebraic | 0.6125 | 0.2094 |
| graph | 0.4594 | 0.4062 |
| sequential | 0.7969 | 0.2938 |
| dynamic | 0.5375 | 0.2094 |

## 3. Why compute failed

The transfer domains are harder (graph, dynamic). Meta ops are fixed (~16k per
task); when the levers save less evaluation work, that fixed overhead becomes a
larger fraction. At task budget 600 the overhead is 13.7%.

## 4. Exploratory compute adaptation (task budget 550, fresh seeds)

The 550 cap was chosen **after** observing the 600 failure, then tested on a
disjoint fresh seed family. It is therefore an exploratory adaptation, not the
primary confirmatory test.

| Arm | Transfer solve | Full ops | FP |
|---|---:|---:|---:|
| M2_AB600 (tb550) | **0.6500** | 27,173 | 0 |
| COMPUTE_MATCHED | 0.3133 | 25,423 | 0 |

- **+0.3367** (95% CI +0.3050 to +0.3685), **32/32 wins**.
- Ops ratio: **1.0688×** → PASS.
- **Verdict: `TRANSFER_TB550_PASS`** (exploratory).

## 5. Interpretation

| Claim | Status |
|---|---|
| Capability transfers to 4 domains never in the meta probes | **YES** (+0.32 to +0.34, 31–32/32) |
| Transfer passes the strict gate at the pre-chosen budget 600 | **NO** (1.1374×) |
| Transfer passes at 550 (post-hoc adaptation) | **YES** (1.0688×) |
| The adaptation was selected on the failure | **DISCLOSED** |
| External replication | **0** |

This is the strongest generalization evidence for the adaptive-budget
architecture: the advantage is not confined to the probe domains. It also shows
that compute parity on harder families requires a tighter cap — the same
direction as the HO5/HO7 repairs, now on a held-out family.

## 6. Evidence

- `RSI_HO7_TRANSFER_PREREGISTRATION.json` (+ RFC-3161 `.tsr`)
- `RSI_HO7_TRANSFER_RESULTS.json`
- `RSI_HO7_TRANSFER_TB550_PREREGISTRATION.json` (+ `.tsr`)
- `RSI_HO7_TRANSFER_TB550_RESULTS.json`
- `verify_ho7_transfer.py` → INTEGRITY PASS
- Code: `cain/meta_evo_v5/phase_rsi_ho7_transfer.py`
- External replication: **0**
