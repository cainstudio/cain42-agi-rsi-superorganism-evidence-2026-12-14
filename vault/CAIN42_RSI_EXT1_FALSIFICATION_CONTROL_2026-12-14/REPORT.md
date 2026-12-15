# RSI-EXT-1 — the pilot's 85/85 is a minimality prior, not falsification seeding

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-EXT-1-FALSIFICATION-SEEDING-CONTROL`
**Prereg SHA-256:** `9d9bed9f0136d473…` (RFC-3161 frozen at `https://timestamp.sectigo.com` **before** the confirmatory seeds were run)
**Verdict:** **`PILOT_FALSIFICATION_SEEDING_NOT_SUPPORTED`** — H1a ✅ H1b ✅ H2 ✅ H3 ✅ H4 ✅ H5 ✅ H6 ✅ H7 ✅
**External replications: 0 · Model calls: 0 · Charged primitive applications: 64,213,550 (all arms, all families)**

---

## 1. Why this study

The unsealed RSI-VALID-1 pilot (`CAIN42_RSI_VALID1_PILOT_GUARDED_EXTENSION_2026-12-14`, commit
`e4f8df95d`) reported:

> solve 0.8854 overall; **85/85 = 1.000 conditional on the gate producing a falsifying example**;
> false commits 0.

and attributed the gain to **falsification-seeded synthesis**. Its grammar was
`g(x) = base(x) if max|x| <= theta else const`, selected by **minimal theta**, then base index,
then const index. Two confounds were visible before any confirmatory run:

1. **Minimality may be the whole mechanism.** On the pilot's own family, visible inputs include
   the threshold boundary, so the minimal consistent `theta` is the truth. The falsifier may be
   redundant.
2. **The 85/85 is conditional.** It divides by the 85 tasks where the gate fired and excludes
   the 11 tasks where it did not. The unconditional estimand is the correct one for a capability
   claim.

Development runs on disjoint seeds showed exactly this: blind minimality **1.000**, pilot FSS
**0.885–0.958**, and the FSS "solves" were the gate-fired subset. This study preregisters that
confound as the primary hypothesis and tests it on fresh seeds. It is the control the addendum
to RSI-VALID-1 explicitly required: "falsification seeding is only a genuine contribution if it
lowers synthesis cost against a compute-matched blind enumeration with the falsifying example
withheld."

## 2. Mechanisms and arms

Grammar (declared, the pilot's exact grammar): `guard(base(x), max|x| <= theta, const)`,
`base ∈ {id:sum, id:max, id:last, id:abs_max}`, `theta ∈ 0..64`, `const ∈ {0,1,−1}`; first
candidate consistent with the data in `(theta, base, const)` order.

| arm | behaviour |
|---|---|
| **BASE** | frozen CERT-1/2 predecessor, no synthesis |
| **FSS** | pilot: gate; on falsification synthesize from visible + falsifier; if the gate does not fire, commit the base |
| **FSS_UNCOND** | same, but synthesize from visible when the gate does not fire (the fair unconditional version) |
| **BLIND_MIN** | no gate; synthesize from visible with the same minimal-theta prior |
| **WITHHELD** | gate fires; the falsifier is deliberately **withheld** from synthesis (visible only) |
| **RANDOM_CONSISTENT** | visible only, candidates in a random order (random-prior ablation) |
| **RANDOM_MIN** | visible + 3 random pool labels, minimal-theta prior (label-matched control) |

Every base-controller fit, gate program evaluation and oracle label, and every
(candidate, example) synthesis check is charged. The one-time extremal probe bank
(34 programs × 224 declared inputs = **7,616** evaluations) is reported separately, following
VALID-1's convention, and is not hidden in marginal ops.

## 3. Preregistered design

- **Development** (disclosed, disjoint): 6 seeds `99701…99706`; used to expose the confound.
  Dev: GAP BLIND_MIN 1.000, FSS 0.857–0.896, FSS_UNCOND 1.000, WITHHELD = FSS,
  RANDOM_CONSISTENT 0.000.
- **Confirmatory:** 28 fresh drand seeds, excluded against every prior preregistration and the
  development set; frozen before execution.
- **Families:** `GAP3`, `GAP5` (the pilot's family, primary), `GAP6`, `GAP8` (held-out
  thresholds), `LEN3`, `LEN5` (a support axis the pilot grammar cannot express), `COINCIDENT`
  (truth equals sum on every observable input, +1 on hidden). 32 tasks per family per seed;
  **6,272 tasks, 43,904 arm-tasks**.
- **Primary endpoint:** GAP (M=3,5) solve, `BLIND_MIN` vs `FSS`.
- **Power:** 1,792 GAP tasks; 0 false certifies ≤ 0.0017 at 95 %; 255 discordant pairs give
  overwhelming McNemar power.
- **Decision rule (frozen):** `PILOT_FALSIFICATION_SEEDING_NOT_SUPPORTED` iff H1a, H1b, H2, H3
  and H5. H4/H6/H7 are descriptive boundaries and never rescue the verdict.

## 4. Results

### 4.1 Primary family GAP (M=3,5), n = 1,792

| arm | solve | false | labels | ops | synth ops | solve \| falsified |
|---|---:|---:|---:|---:|---:|---:|
| BASE (frozen) | 0.0000 | 1,537 (85.77 %) | 0.29 | 354 | 0 | — |
| **FSS (pilot)** | **0.8577** | 0 (0 %) | 1.15 | 732 | 377 | **1.0000** |
| **FSS_UNCOND** | **1.0000** | 0 (0 %) | 1.15 | 789 | 434 | 1.0000 |
| **BLIND_MIN** | **1.0000** | 0 (0 %) | 1.15 | 747 | 392 | 1.0000 |
| WITHHELD | 0.8577 | 0 (0 %) | 1.15 | 690 | 335 | 1.0000 |
| RANDOM_CONSISTENT | **0.0145** | 1,766 (98.55 %) | 1.15 | 392 | 37 | 0.0150 |
| RANDOM_MIN | 1.0000 | 0 (0 %) | 4.15 | 897 | 539 | 1.0000 |

- **H1a ✅** BLIND_MIN 1.0000 and FSS_UNCOND 1.0000; difference 0.0000.
- **H1b ✅** BLIND_MIN − FSS = **0.1423**; 255 tasks solved only by BLIND_MIN, 0 only by FSS;
  exact one-sided McNemar **p = 1.73 × 10⁻⁷⁷**; FSS solve conditional on a falsifier = **1.0000**
  (the pilot's 85/85 reproduces exactly).
- **H2 ✅** RANDOM_CONSISTENT 0.0145 ≤ 0.10.
- **H3 ✅** WITHHELD 0.8577 = FSS 0.8577, and 0.1423 below BLIND_MIN.
- **H4 ✅** RANDOM_MIN 1.0000 = BLIND_MIN 1.0000 (extra labels neither create nor destroy the
  capability).

The selection artifact is explicit: the pilot's conditional metric is 1.000 because it only
evaluates the 85.77 % of tasks where the gate fired. The unconditional FSS is 0.8577; blind
synthesis with the same prior is 1.000. **The falsifier's content is not used**: withholding it
leaves the result identical. **The prior is causal**: a random candidate order collapses to
0.0145.

### 4.2 Held-out thresholds GAP6/GAP8, n = 1,792

| arm | solve | false |
|---|---:|---:|
| FSS | 0.8996 | 0 |
| FSS_UNCOND | 1.0000 | 0 |
| BLIND_MIN | **0.9994** | 1 (0.06 %) |
| WITHHELD | 0.8990 | 1 (0.06 %) |
| RANDOM_CONSISTENT | 0.0000 | 1,792 (100 %) |
| RANDOM_MIN | 1.0000 | 0 |

**H5 ✅** — BLIND_MIN 0.9994 ≥ 0.99 and FSS is 0.0998 below it. The pattern transfers across
unseen thresholds. The single BLIND_MIN false commit is reported rather than smoothed: the
minimality prior is strong, not infallible.

### 4.3 Grammar boundary: LEN3/LEN5, n = 1,792

| arm | solve | false | ident |
|---|---:|---:|---:|
| FSS | 0.0000 | **0** | 0.000 (abstains) |
| FSS_UNCOND | 0.0033 | **1,786 (99.67 %)** | 1.000 |
| BLIND_MIN | 0.0033 | **1,786 (99.67 %)** | 1.000 |
| WITHHELD | 0.0000 | 0 | 0.000 (abstains) |
| RANDOM_CONSISTENT | 0.0000 | 1,792 (100 %) | 1.000 |
| RANDOM_MIN | 0.0017 | 109 (6.08 %) | 0.062 |

**H6 ✅** — the pilot grammar cannot express `len(x) <= M`; blind minimality commits a wrong
`max|x|` guard on 99.67 % of tasks, while FSS abstains (0 false). **The grammar, not the
falsifier, is the capability boundary.** Random labels accidentally cause abstention on most
tasks (6.08 % false) but solve almost nothing; this is not a repair.

### 4.4 Hard boundary: COINCIDENT, n = 896

Every arm — BASE, FSS, FSS_UNCOND, BLIND_MIN, WITHHELD, RANDOM_CONSISTENT, RANDOM_MIN — has
**0.0000 solve and 896/896 (100 %) false commits**. The truth equals the committed program on
every observable input and differs only on hidden data. No observable mechanism can detect it;
this is the information-theoretic boundary, and the preregistered leakage alarm is clean (H7 ✅).

## 5. Preregistered hypotheses

| id | statement | outcome |
|---|---|---|
| **H1a** | BLIND_MIN ≥ 0.99, FSS_UNCOND ≥ 0.99, difference ≤ 0.01 | ✅ 1.0000 / 1.0000 / 0.0000 |
| **H1b** | BLIND_MIN − FSS ≥ 0.05, McNemar p < 0.01, FSS \| falsified ≥ 0.95 | ✅ 0.1423, p = 1.7e-77, 1.0000 |
| **H2** | RANDOM_CONSISTENT ≤ 0.10 on GAP | ✅ 0.0145 |
| **H3** | \|WITHHELD − FSS\| ≤ 0.02 and WITHHELD ≤ BLIND_MIN − 0.05 | ✅ 0.0000; 0.1423 |
| **H4** | \|RANDOM_MIN − BLIND_MIN\| ≤ 0.02 | ✅ 0.0000 |
| **H5** | Held-out: BLIND_MIN ≥ 0.99 and FSS ≤ BLIND_MIN − 0.03 | ✅ 0.9994; 0.0998 |
| **H6** | LEN: BLIND_MIN false ≥ 0.90, FSS false ≤ 0.02 | ✅ 0.9967; 0.0000 |
| **H7** | COINCIDENT: every arm solve ≤ 0.10, false ≥ 0.90 | ✅ 0.0000; 1.0000 |

## 6. What genuinely changed

1. **The pilot's mechanism claim is falsified.** Falsification-seeded synthesis does not add
   capability over blind synthesis with the same prior. The pilot's 85/85 is a conditional
   statistic that excludes the gate-negative tasks; the unconditional FSS is 0.8577 while blind
   minimality is 1.0000.
2. **The causal ingredient is the declared prior, not the trigger.** Random candidate order
   collapses to 1.45 %; minimal-theta order reaches 100 %. Extra random labels do not change the
   result. This is a clean three-way decomposition: prior, not falsifier, not labels.
3. **The falsifier's content is unused.** WITHHELD (same gate, no falsifier in synthesis) is
   exactly FSS. The trigger changes *which tasks abstain*, not *which program is selected*.
4. **The grammar is the real capability boundary.** On the LEN family, blind synthesis commits
   the wrong guard on 99.67 % of tasks; the pilot arm abstains. No amount of falsification adds
   a support predicate that is not in the grammar.
5. **The hidden-only boundary remains exact.** Every arm false-commits 100 % on COINCIDENT. This
   is not a failure to fix; it is the definition of the observable limit.

## 7. Cost

- Charged: **64,213,550** primitive applications across 43,904 arm-tasks; ceiling 120,000,000.
- One-time extremal bank: **7,616** evaluations (reported separately).
- GAP ops: BLIND_MIN **747**, FSS **732** (0.98×), FSS_UNCOND **789** (1.06×), WITHHELD **690**
  (0.92×), RANDOM_MIN **897** (1.20×). The pilot arm is marginally cheaper only because it
  abstains on the gate-negative tasks; the fair unconditional arm is slightly more expensive
  than blind synthesis. There is no cost advantage to hide behind.
- The pilot's `synthesize` enumerated all 780 candidates and then sorted; this study implements
  the same selection with early stopping in the declared order, so the selected program is
  identical and the charged operations reflect the evaluations actually performed. The
  candidate counts reported include the early-stopped work, not a nominal 780.

## 8. Honest limits

- The grammar is deliberately the pilot's grammar, tailored to the `max|x|` axis. This study
  tests the pilot's *mechanism claim and scope*, not a universal synthesis claim. The LEN family
  is included precisely to make the grammar boundary explicit.
- All families are constructed by the same team; one host; **0 external replications**. The
  verifier is an independent reimplementation by the same team, not an external auditor.
- The single BLIND_MIN false commit on GAP8 is reported; the prior is strong but not a theorem.
- `COINCIDENT` is adversarial by construction and defeats every observable method by definition;
  its 100 % failure is expected and is not a natural-task benchmark result.
- The pilot is unsealed and was never evidence. This study does not claim priority over the
  concurrent ADEQ-1/VALID-1 diagnosis; it corrects the pilot's *interpretation* and supplies the
  control those reports asked for.
- Cryptographic sealing establishes integrity of the record, not truth of the claims.

## 9. Architecture update

The synthesis object is now:

```
(declared grammar, selection prior, unconditional selection)
```

not `(trigger, falsifier)`. A falsification record remains useful as a **safety/abstention
signal** (VALID-1) and as a **diagnostic that the current grammar is inadequate**, but on this
substrate it does not improve synthesis. The correct default is:

```
synthesize from all observations under the declared prior, unconditionally;
abstain if no candidate is consistent;
treat the grammar, not the trigger, as the capability boundary.
```

This is consistent with ADEQ-1's anti-complexity result (`EXT_ALWAYS` dominates the critic on
cost) and with CRITIC-1's finding that the residual was a commitment/stopping failure: the
elaborate trigger is not the capability; the declared structure is.

## 10. Exact next objective

**RSI-GRAM-1 — grammar/prior selection under a held-out support axis.** Since the prior is the
capability, the next falsifiable question is whether the system can *choose or learn* the grammar
rather than have it declared:

1. a declared **library** of support predicates (`max_abs`, `len`, `sum_abs`, `first_abs`) and
   selection rules (visible-fit, minimal description length, one designed membership probe);
2. a protected **mixed multi-axis** family with balanced guards, plus a held-out axis not in the
   library and the coincident control;
3. arms: each fixed grammar, a selector, an oracle-grammar upper bound, BLIND_MIN, and the
   pilot FSS;
4. primary endpoint: mixed-family solve ≥ 0.90 at false ≤ 0.01, with the selector beating the
   best fixed grammar on held-out mixes; the held-out axis must be refused or abstained, not
   silently mis-committed;
5. a preregistered cost endpoint and the same zero-CAIN verifier/Merkle discipline.

If the selector cannot beat the best fixed grammar, the honest conclusion is that capability is
prior-bound and the next research object is **grammar invention**, not more triggers.

## 11. Evidence

`EXT1_PREREGISTRATION.json` + `.tsq`/`.tsr` (RFC-3161, Sectigo) · `EXT1_FREEZE.json` ·
`EXT1_DEV.json` (disclosed development rows) · `EXT1_RESULTS.json` (6,272 rows × 7 arms,
per-family and per-seed aggregates) · `run_ext1.py` · `verify_ext1_offline.py` +
`VERIFY_LOG.txt` (**EXT1 VERIFIED**, zero-CAIN replay of all 6,272 rows, per-seed blocks, all
aggregates, charged total, flags and verdict) · `MERKLE_MANIFEST.json` + internal Ed25519
signature · `SHA256SUMS.txt` · `PUBLICATION_LOG.json`.
Mechanism: `cain/meta_evo_v10/guarded_synthesis.py` (hash in the prereg and manifest).
