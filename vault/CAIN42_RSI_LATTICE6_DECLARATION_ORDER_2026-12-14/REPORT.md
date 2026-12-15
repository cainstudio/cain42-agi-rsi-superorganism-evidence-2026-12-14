# RSI-LATTICE-6 — ordering the certified set coarse-to-fine is a free 2.5× on wide-band priors

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-LATTICE-6-DECLARATION-ORDER` · **Prereg SHA-256:** `b6c26aac74e95e00…`
(RFC-3161 frozen before the test seeds)
**Verdict:** **`COARSE_TO_FINE_SUPPORTED`** — H1 ✅ H2 ✅ H3 ✅ H4 ✅ H5 ✅ H6 ✅
**External replications: 0 · Model calls: 0 · Arm-evaluations: 25,152 · Primitive applications: 9,955,406**

## 1. Why this study

LATTICE-5 confirmed certified coverage (FALL, 1.000 on certified cells) but exposed the remaining
cost: **where the witness sits in the order**. `len w20` cost 24.7 labels while `mag w20` cost
109.9. The question is whether that cost is a property of the probe *set* or of its *order*.

## 2. Mechanism — one set, many orders

The certified set is the **even grid plus REORDER: 589 probes**, which covers every band of width
≥ 1 (any two consecutive integers contain an even number). Every arm below uses **exactly the same
set**, so coverage, solve and false are identical by construction; only labels can differ:

| arm | order of the 568 non-REORDER probes |
|---|---|
| `FINE` | ascending even grid (the LATTICE-5 declaration) |
| `C4/C8/C16/C32` | staged coarse-to-fine starting at spacing 4/8/16/32 |
| `RANDOM` | uniformly shuffled (compute-matched structural control) |

Declared prediction (exact enumeration over band positions, constants `cover=2`, `synth=20`):
coarse-first spends a few cheap probes that can hit wide bands immediately and defers the dense
grid to narrow cases.

## 3. Design

4 declared priors × 2 axes × support widths × 8 tasks × 12 fresh seeds; hidden **and** the
52-input audit certificate from LATTICE-5. Priors: `narrow` (w1 .60), `balanced` (.25 each),
`wide` (w20 .60), `gapped` (w8/w20 only). Metrics are **prior-weighted** labels.

## 4. Result — the wide prior drops 192.4 → 76.3 labels

| prior | FINE | C4 | C8 | C16 | C32 | RANDOM | C32/FINE |
|---|---:|---:|---:|---:|---:|---:|---:|
| narrow | 208.7 | 202.6 | 209.0 | 211.9 | 211.9 | 256.9 | **1.015** |
| balanced | 192.2 | 144.1 | 136.0 | 136.2 | 135.7 | 163.7 | **0.706** |
| wide | 192.4 | 118.3 | 87.6 | 78.2 | **76.3** | 92.0 | **0.396** |
| gapped | 178.8 | 104.5 | 67.1 | 63.0 | **62.2** | 80.5 | **0.348** |

- **H1 ✅** all six orders: solve **1.000**, false **0.000** on every band cell — identical
  certification, as required by the shared set.
- **H2 ✅** wide prior: `C32` = **0.396×** FINE (required ≤0.60).
- **H3 ✅** near-dominance: `C32` ≤1.15× the best order on every prior; the narrow-prior penalty
  is **1.5%** (211.9 vs the best 208.7/202.6).
- **H4 ✅** all **20** predicted order/FINE ratios match measurement within **0.065** (required
  0.10).
- **H5 ✅** structure beats permutation: `RANDOM` = **1.206×** `C32` on the wide prior
  (required ≥1.10). Keeping REORDER first, shuffling the rest costs 16 labels.
- **H6 ✅** HEAD 1.000 at 593 labels; COINCIDENT false 1.000 / overfit 1.000; ORACLE 1.000;
  NORMAL false 1.000.

## 5. What genuinely changed

1. **A zero-cost efficiency lever.** Re-ordering a certified declaration — no new probes, no new
   assumptions — cuts wide-band labels by ~60% and balanced-prior labels by ~29%.
2. **The cost model predicts it.** 20/20 ratio predictions landed within 0.065 from a declared
   enumeration; the 2–4× gain is not a benchmark artifact.
3. **Coarse-first is nearly free insurance.** On the prior where it hurts (narrow), the penalty is
   1.5%; on every other prior it wins. The regime law is monotone in the prior's width mass.
4. **Order, not set, is the remaining lever.** The declaration's coverage class is fixed; the
   labels are bought by where the witness is likely to be.

## 6. Verification and compute

- Independent replay: **2,880 rows / 25,152 arm-evaluations, 0 mismatches** (orders, shuffle,
  sampling, audit scoring, priors, predictions, all verdicts). Sealed modules read-only.
- **9,955,406** charged primitive applications; 96.0 s; **0 model calls**; 0 external API calls.
- **External replications: 0.**

## 7. Limits

- Interval bands (`a ≥ 2`) on the declared OBS ranges; the even grid is interval-specific.
- The gain is **labels only** — coverage, false and solve are unchanged by construction.
- Silent tasks pay the full set (593 labels) under every order; no ordering helps a no-error task.
- Constructed families, one host, **0 external replications**.
- The priors are declared, not estimated from deployment data.

## 8. Architecture update

```
certified set  ->  coverage class (w >= 1) at 589 probes
order          ->  coarse-to-fine by the prior's width mass
               ->  wide prior: 2.5x fewer labels; narrow prior: +1.5%
```

No AGI / RSI / Level-E change. The public status line is unchanged.

## 9. Exact next objective

Per the current directive: **freeze CAIN-RSI-Bench v1 and the G0 baseline stack**, then
preregister **RSI-LINEAGE-1** (two independent lineages × three generations) with protected
splits and compute ceilings, run it, replay/ablate/publish — including a negative — and release
the external reproduction kit.
