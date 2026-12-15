# Post-seal addendum — concurrent RSI-ADEQ-1, and the combined next objective

**Status:** post-seal addendum. Not part of `MERKLE_MANIFEST.json`; it does not modify the
frozen preregistration, results, report or sealed hashes. It records a concurrent study that
landed after this package was sealed, corrects one ambiguity in the sealed report, and records
a post-hoc secondary measurement.

## What happened

While this cycle was running, `RSI-ADEQ-1` (commit `288df9dd1`, addendum `0fec8901`) completed
an independent line on the same residual. It was designed without reading RSI-VALID-1. It
reached the same diagnostic correction — the residual is a stopping/coverage failure at
singleton certification, not irreducible class inadequacy — using independent code, disjoint
seeds and a different arm set. That is an **independent internal replication**, not an external
replication.

| | RSI-VALID-1 (this package) | RSI-ADEQ-1 |
|---|---|---|
| repair | `GATE_EXT`: one labelled declared-domain probe, expand on mismatch | `ADEQ_ONE`: richer-class critic + one designed query |
| coverage false commits | 19/1,024 → 0/1,024 | 47/1,536 → 0/1,536 |
| cost | +0.5 % ops, +1 label | +7.0 % in-base ops, +0.03 labels |
| support-gap family | **Family B: 0 false, 100 % abstention** | not tested |
| hidden-only coincident truth | not tested | **512/512 false for every arm** |
| unconditional rich fit | not an arm | **`EXT_ALWAYS`: 0 false, 1.000 solve, cheapest on coverage** |

`GATE_EXT` is the cheaper repair on the coverage family. This package does not claim priority
over ADEQ-1 on the diagnostic; the two landed independently.

## Correction to the sealed report's wording

§1 of `REPORT.md` says the only irreducible case is a truth "behaviourally identical to a class
member everywhere (in which case committing to either is harmless on every input)". The word
*everywhere* must be read as **all inputs, including the hidden evaluation**. A truth that
agrees on every *observable* input (declared domain, visible, pool, check) and differs only on
hidden is **not** harmless: ADEQ-1's adversarial control shows every arm false-commits 512/512.
No mechanism that only sees observable inputs can detect it; claiming otherwise would require
hidden-information leakage or misreporting. The sealed report's sentence is therefore true only
under the strict reading, and the addendum makes that explicit.

## Post-hoc secondary measurement (already-used VALID-1 test seeds, not confirmatory)

`RICH` = fit `R = BASE + INV` from the start, no gate (the analogue of ADEQ-1's `EXT_ALWAYS`),
run on the VALID-1 test tasks by the RSI-VALID-1 controller:

| family | RICH solve | RICH false | RICH ops | GATE_EXT ops |
|---|---:|---:|---:|---:|
| Family A MASQUERADE | 1.000 | 0.000 | **523** | 735 |
| Family B M=3 | 0.000 | **0.877** | 357 | 577 (abstains) |
| Family B M=5 | 0.000 | **0.879** | 353 | 573 (abstains) |

This confirms ADEQ-1's `EXT_ALWAYS` result on an independent task set: on in-`R` coverage,
unconditional rich fitting is cheaper than the gate. It also delimits it: RICH **cannot** solve
Family B, whose truth is outside `R`. RSI-VALID-1's gate abstains there; the guarded extension
pilot solves 85/85 of the tasks on which the gate fires.

## Combined next objective

The three residuals are now distinct and measured:

1. **in-`R` coverage** — RICH is the cheap repair (523 vs 735 ops);
2. **outside `R`, inside a guarded extension** — RICH fails (87.7 % false), the gate abstains,
   falsification-seeded guarded synthesis solves 85/85 in the dev pilot;
3. **outside both** (`thresh:4`, nonlinear) — one-tier mechanisms fail; extra labels are safest
   (ADEQ-1);
4. **hidden-only coincident** — information-theoretic boundary; no observable mechanism can win.

The next preregistered study is therefore a **cost-aware tiered controller**, not a repeat:

`fit R → extremal gate → if falsified, guarded-extension synthesis → else abstain`

with the coincident control as a hard boundary, and a preregistered **cost/safety** endpoint on
a protected family that mixes tiers 1–3. The selector must beat the best fixed policy
(`RICH`, `GATE_EXT`, `EXTRA_LABELS`) on held-out families, not merely on dev. Falsification
seeding is only a genuine contribution if it lowers synthesis cost against a compute-matched
blind enumeration with the falsifying example withheld.

No AGI / RSI / Level-E change.
