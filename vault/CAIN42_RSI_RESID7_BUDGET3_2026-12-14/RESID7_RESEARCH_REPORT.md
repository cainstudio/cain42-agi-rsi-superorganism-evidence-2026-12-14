# CAIN-42 — RSI-RESID-7: budgeted depth-3 turns the capability gain into an efficiency gain

**Organization:** FIRME AI CORPORATION
**System:** CAIN-42 AGI–RSI Superorganism
**Study:** `RSI-RESID-7-BUDGET3`
**Parent:** RESID-6 (`68160e44e`)
**Status:** **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**
**External replications:** `0` · **Model calls:** `0`
**Prereg SHA-256:** `78592e78217f0656354b1247cea964a24746ed2bbc0570d80df80aadcbd718b4`
**Code SHA-256:** `1bcfb0bb01f8df09754e87dc8212c9f41fd7565a4255c0708b47528e0240c72a`

---

## Executive summary

RESID-6 broke the static solve ceiling at `5.27×` cost. This cycle asked whether that cost was
the price of the solves or **failure waste**. It was failure waste.

Capping the failure-triggered depth-3 search at **1.2× the static spend** keeps every solve and
collapses the average cost to **1.057×**. On 16 fresh confirmatory seeds (33–48), preregistered
first:

| gate | result | value |
|---|---|---|
| **H1 capability** | **PASS** | solve `0.8529 → 0.9412` (**+0.0882**, `+3` tasks), sign test `p = 3.05e-05` |
| **H2 cost** | **PASS** | `1.057×` static ops (threshold `≤1.5×`) |
| **H3 efficiency** | **PASS** | `+0.0817` |
| **H4 specificity** | **PASS** | all gains in `P4_SHIFT_B` (+0.40) and `P5_SIMULTANEOUS` (+0.167); clean phases unchanged |
| **H5 structure control** | **PASS** | a generic beam at the same cap gains **nothing** (`0.8529`) |

**This is both a capability and an efficiency improvement, against a compute-matched
non-structured control.** It is still a constructed microcosm and it is not external
replication. No AGI, Level E, or third-order RSI claim follows.

---

## 1. Mechanism

- `STATIC` = exact solve, then noise-robust solve (the RESID-3 `STATIC_NOISE` arm).
- `BUDGET3` = `STATIC`; on failure, depth-3 over P2 (products of three P2 terms) with a hard
  ops cap of `1.2 × static_ops` for that task.
- `BEAM` = `STATIC`; on failure, a generic beam composition over declared terms (beam 16,
  max 10 factors) with the **same** `1.2×` cap. This is the compute-matched non-structured
  control.
- No pool inheritance.

The cap is the discovery. RESID-6's average was dominated by two failed searches on the P2
traps (`~1.0–1.6M` ops each). The B-lineage solves cost only `~1.05×` the static spend. A cap
above the solve cost and below the failure waste keeps the solves and removes the waste.

---

## 2. Confirmatory results (seeds 33–48)

| arm | solve | ops/step | efficiency |
|---|---:|---:|---:|
| `STATIC` | 0.8529 | 14,362 | 0.7380 |
| **`BUDGET3`** | **0.9412** | **15,179** | **0.8197** |
| `BEAM` (same cap) | 0.8529 | 15,901 | 0.7257 |

- Paired solve delta: **+0.0882 on 16/16 seeds**; exact sign test `p = 3.0518e-05`.
- Ops ratio: **1.0569×**.
- Efficiency delta: **+0.0817** (sign test `p = 3.0518e-05`).
- The beam control spends the same cap and solves **none** of the three missed tasks, so the
  gain is not generic extra computation.

### Per-phase

| phase | static | budget3 | beam |
|---|---:|---:|---:|
| P1 clean A | 1.000 | 1.000 | 1.000 |
| P2 traps | 0.600 | 0.600 | 0.600 |
| P3 noisy | 1.000 | 1.000 | 1.000 |
| **P4 shift B** | **0.600** | **1.000** | 0.600 |
| **P5 simultaneous** | **0.833** | **1.000** | 0.833 |
| P6 gradual | 1.000 | 1.000 | 1.000 |
| P7 surprise | 1.000 | 1.000 | 1.000 |
| P8 return | 1.000 | 1.000 | 1.000 |

The gain is exactly where the diagnosis predicted, and nowhere else.

---

## 3. Why the control matters

A capability gain at higher compute can always be explained by "more search". RESID-6 could not
rule that out. Here the control is explicit: the generic beam gets the **same cap**, spans the
same declared atoms and up to 10 factors, and still solves nothing new. The structured P2-triple
factorization is doing the work, not the budget.

The second control is the cap itself: dropping the budget from unbounded to `1.2×` loses **zero**
solves. That falsifies the idea that the solves need the expensive search.

---

## 4. Compute

- Charged ops, all three arms, all 16 seeds, all 34 steps: **727,066** of `200,000,000` (`0.36%`).
- Wall time: `31.5 s`.
- Ops are evaluation counts, including failed candidates and the inner factor loop.

---

## 5. Reproduce

```bash
cd reproduce_resid7
python3 -I reproduce_resid7.py
```

Expected: `STATIC 0.852941 / 14362`, `BUDGET3 0.941176 / 15179`, `BEAM 0.852941`,
ratio `1.0569`, efficiency delta `+0.0817`.

Zero-CAIN verifier:

```bash
cd study
python3 -I verify_resid7_offline.py
```

It checks the prereg hash, recomputes every aggregate from raw rows, re-derives all five gates,
and verifies the Merkle manifest and Ed25519 signature. It does not import CAIN.

---

## 6. Limitations

- Constructed algebraic microcosm; no compositional memory; no unfamiliar domain.
- The effect is deterministic on this stream. The sign tests establish a structural difference,
  not a noisy population effect.
- The cap `1.2×` was chosen on dev seeds 25–32 and confirmed on 33–48. It is not yet shown to
  transfer to new B-family parameterizations.
- Ops are evaluation counts. Wall-clock and memory are not optimized.
- External replications: `0`. Internal replay and cryptographic sealing are not replication.

---

## 7. Exact next objective

**RSI-RESID-8 — cap transfer and new B families.** The remaining question is whether the
`1.2×` cap and the depth-3 mechanism transfer beyond the seeds and families that defined them:

1. New B-family parameterizations (different exponents, mixed bases) not present in the stream.
2. A held-out stream where the correct composition depth is 2, 3, or 4, to test whether the
   cap adapts instead of over-spending.
3. Compare `BUDGET3` against a static arm given the same total ops and against a selector that
   chooses the cap from visible structure.
4. Freeze a new preregistration before any confirmatory run.

The capability and efficiency result stands on this stream. Transfer is the next falsification.
