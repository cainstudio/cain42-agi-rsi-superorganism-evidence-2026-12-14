# Post-seal addendum — concurrent RSI-VALID-1 and the honest scope of RSI-ADEQ-1

**Status:** post-seal addendum. It is **not** part of the original `MERKLE_MANIFEST.json` and it
does not modify the frozen preregistration, results or sealed report. It records a concurrent
study that landed while this cycle was running and repositions the novelty claim.

## What happened

Commit `9c19ebaf4` (`RSI-VALID-1`, 2026-12-14) was created after this cycle's initial repository
inspection and before this cycle's commit. It independently reached the same core diagnostic
correction: the CERT-1/2 residual is a **stopping-rule failure at in-class certification**, not
irreducible class-adequacy. RSI-VALID-1 then built a post-singleton falsification gate
(`GATE_EXT`) and measured it on 32 fresh seeds.

This cycle (`RSI-ADEQ-1`, commit `288df9dd1`) was designed and executed without reading
RSI-VALID-1, because that commit did not exist at inspection time. The two studies used
independent code, independent seeds and different arm sets. Their agreement is therefore an
**independent internal replication**, not an external replication.

## Side-by-side

| comparison | RSI-VALID-1 | RSI-ADEQ-1 |
|---|---|---|
| diagnostic | 3 failing tasks; committed disagrees on 224/224 domain inputs | 47/47 coverage false commits have a declared-domain witness |
| primary repair | `GATE_EXT`: one labelled post-singleton probe, expand on mismatch | `ADEQ_ONE`: richer-class critic + one designed query |
| coverage false commits | BASE 19/1,024 (1.86 %) → GATE 0/1,024 | CERT_RETAIN 47/1,536 (3.06 %) → ADEQ 0/1,536 |
| statistical test | Fisher p = 1.75e-6 | McNemar p = 1.42e-14; 16/16 seeds |
| cost of repair | **+0.5 % ops, +1 label** | +7.0 % in-base ops, +0.03 labels |
| support-gap family | GATE 0/512 false but **100 % abstention** | not tested |
| hidden-only coincident truth | not tested; report calls the remaining case "harmless on every input" | **100 % false commit for every arm** |
| unconditional rich search | not tested as an arm | `EXT_ALWAYS`: 0 false, 1.000 solve, **cheapest** on coverage |

**RSI-VALID-1's gate is the cheaper and simpler repair.** RSI-ADEQ-1 does not claim priority,
superiority, or that the critic is necessary. On the coverage family, `GATE_EXT` dominates
`ADEQ_ONE` on cost, and this cycle's own `EXT_ALWAYS` ablation shows that even the gate's trigger
is not needed for coverage capability on this substrate.

## What RSI-ADEQ-1 actually adds

1. **An independent replication of the diagnostic correction** on a disjoint seed set, with a
   different failure count (47 vs 19) and a different arm set. The prior "irreducible" claim
   fails again: 47/47 coverage false commits have a declared-domain witness.
2. **The hidden-only coincident negative control.** RSI-VALID-1 says the remaining irreducible
   case is a truth behaviourally identical to a class member "everywhere", in which case
   committing is harmless. That is true only if "everywhere" includes hidden data. If the truth
   agrees on every **observable** input (domain + visible + pool + check) and differs only on
   hidden, committing is not harmless: every arm in this cycle false-commits on **512/512**
   coincident tasks. This sharpens the residual boundary and gives future claims a reusable
   adversarial control: any mechanism that "solves" it is leaking hidden information or
   misreporting.
3. **The unconditional-rich-search ablation.** `EXT_ALWAYS` reaches 0 false / 1.000 solve on
   coverage at 715.2 mean ops, cheaper than `ADEQ_ONE` (904.2). This extends the anti-complexity
   conclusion beyond RSI-VALID-1's "probe design is not the cause": on this substrate the entire
   gate can be replaced by always fitting the declared richer class. It has worse safety on
   out-of-RICH truths, so it is not a universal policy.
4. **Quantified out-of-RICH residual.** `thresh:4` and the nonlinear unsolvable family are not
   solved by one-tier criticism; `EXTRA_LABELS` is the safest there (7.0 % vs 25.0 % false).
   RSI-VALID-1's Family B is a support gap with 100 % abstention; the two residuals are
   complementary.

## Honest process failure

This cycle should have re-checked `HEAD` immediately before freezing and committing. It did not.
The independent replication is scientifically useful, but the cycle's *novelty* claim is smaller
than the sealed report implies. The sealed report is preserved unchanged; this addendum is the
correction.

## Corrected next objective

Do **not** re-run the stopping-rule experiment; RSI-VALID-1 has settled it. Build on both lines:

1. **Coincident-boundary test:** can a *declared observable-space extension* (new unlabelled
   stress inputs drawn from a different support, then labelled) reduce the 100 % coincident
   false-commit rate without hidden leakage? If the hidden distribution is truly unobservable,
   the honest answer is no, and the boundary is information-theoretic, not architectural.
2. **Deep-tier synthesis:** RSI-VALID-1's next objective (falsification-seeded synthesis vs
   blind enumeration vs PRIM-29/30) is the right attack on the out-of-RICH residual. This cycle's
   two-tier hierarchy proposal should be folded into that line, not run as a separate duplicate.
3. **Cost-aware selection:** compare `GATE_EXT`, `EXT_ALWAYS`, and `EXTRA_LABELS` under a single
   protected family with a pre-registered cost/safety objective. The selector must beat the best
   fixed policy on held-out families, not just on dev.

No AGI/RSI/Level-E change. AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.
