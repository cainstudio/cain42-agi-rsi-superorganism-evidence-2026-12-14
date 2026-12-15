# HO-61 addendum — convergence with the concurrent protected-scoring studies

**Status line:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Added after the main report was sealed.** This is interpretation, not new data.

Two concurrent studies landed while HO-61 ran, and together they explain *when* the HO-61
result should hold.

## What the concurrent studies found

* **RSI-LFS-2** (family B, 192 tasks, protected scoring set `P` disjoint from every battery;
  commit `7780d16ba`): self-repair survives protected scoring (ONLINE 3/192 vs BASE 25/192,
  p=2.4e-7), but a volume-matched **random short** battery matches it (5/192, p=0.25) and a
  long battery does almost nothing (21/192). Family B is **saturated**.
* Its post-hoc ceiling analysis (`e9386aa4a`) counts catalog candidates that reproduce the
  true function on all 155 short inputs: family A 7–17 (mean 10.3), family B 4–2,921
  (mean 986). In family B only **5/192 = 2.6 %** of tasks lie outside short coverage, so no
  selector can show a defensible advantage there at that n.

## Why this is consistent with HO-61

HO-61 is family **A**, 480 tasks, disjoint mixed truth. The same ceiling analysis says A
leaves 7–17 short-consistent candidates per task, i.e. genuine ambiguity for a selector to
resolve. HO-61's DSB resolves it: 26 wrong vs 45 for the designed short battery (p=4.4e-4),
and 26 vs 54 for the compute- and composition-matched random control (p=2.1e-6).

The joint reading is a **moderator**, not a contradiction:

> Selection can only help where short-input coverage leaves the version space ambiguous.
> Family A has that room; family B is saturated. This is why HO-58/59/LFS-2 found "short
> coverage is enough" and HO-61 finds "selection beats coverage" without either being wrong.

## What this does not establish

* The ceiling numbers are post-hoc, and the family-A candidate counts come from 6 sampled
  tasks. They are design guidance, not confirmatory evidence.
* Only two constructed families, one host, one team; **external replications: 0**.
* It does not show DSB is cost-competitive: it still costs 3.74× the static short battery's
  total ops (HO-61 main report).

## Consequence for HO-62

Do **not** test selection in family B — it is saturated by construction, and a null there
would be uninformative. HO-62 should use a **short-insufficient** family: distinct catalog
programs that agree on all length-1–3 inputs but disagree on length 4–9 inputs (verified by
counting short-equivalence classes), so that coverage provably cannot finish the job. Then
test DSB vs short vs compute-matched random there, and separately attack DSB's selection
cost (reuse the search's own candidate stream; adaptive `k`).

---

## Scope correction added after RSI-LFS-3 (commit `f49c313f0`)

**1. Equal-volume scope.** HO-61 compares batteries of **16 inputs**. "DSB beats the
designed short battery" means *at 16 probes*, not against the 155-input short battery.
HO-59's 86–155-input short arm reached 1–3 wrong accepts per 384 tasks; HO-61's 16-input
SHORT arm reaches 45/480. DSB's claim is therefore "best use of 16 probes", not "better
than full short coverage".

**2. Boundary condition, now measured independently.** LFS-3 (family B, deliberately weak
visible checks) found harvested counterexamples beat a 155-input static short battery
(ONLINE 6 vs STATIC_SHORT 15, p=0.018), but its causal contrast against a length-matched
random battery was only marginal (6 vs 12, p=0.055, 10 discordant tasks). This is the same
moderator from the other direction: selection has room only when the error population is
not short-detectable. HO-61's direct disagreement selector has the stronger causal control
(26 vs 54 at equal compute, p=2.1e-6), but on family A with standard visibility. Neither
study alone establishes the boundary; together they bracket it.

**3. What remains unproven.** No study here has tested a *short-insufficient* family in
which short inputs provably cannot separate the catalog programs (LFS-2 and LFS-3 both call
for it). That is the only regime where "selection beats coverage" can be stated without a
volume or visibility caveat. HO-62 must build it before any inheritance claim.
