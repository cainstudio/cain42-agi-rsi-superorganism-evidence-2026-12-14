# RSI-GRAM-1 — a declared ladder battery selects the right axis and refuses undeclared axes

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-GRAM-1-AXIS-SELECTION-WITH-REFUSAL` · **Prereg SHA-256:** `925a0a248565fc9c…`
(RFC-3161 frozen at `https://timestamp.sectigo.com` before the test seeds were run)
**Verdict:** **`GRAMMAR_SELECTION_SUPPORTED`** — H1 ✅ H2 ✅ H3 ✅ H4 ✅ H5 ✅ H6 ✅ H7 ✅ H8 ✅
**External replications: 0 · Model calls: 0 · Arm-evaluations: 32,512 · Primitive applications: 6,876,810**

## 1. Why this study

Two concurrent results set the frontier. EXT-1 showed that for a *single* declared support axis
(`max|x|`) the minimal-threshold prior is the capability: blind minimality solves the family and
the falsifier's content is unused. SCHEMA-1 showed that once a schema is declared its parameter
can be inferred, but the class boundary moves up to the schema library when the wrong schema is
declared (H4 failed, 7.5 % false commits). Neither answered the selection question:

> Given several declared support axes, can the system identify which one generated the residual —
> and can it refuse when the truth lies on an axis that is not declared?

## 2. Mechanisms

- **Declared axes:** `maxabs`, `len`, `sumabs`, `firstabs`.
- **Ladder battery:** 27 contrast inputs varying length, magnitude, sign, sum and increasing
  sequences. This is the experiment design: it makes the axis and threshold identifiable from
  labels instead of relying on a prior.
- **Threshold interval:** for `sum(x) if φ(x) ≤ θ else 0`, every label yields
  `θ ≥ φ(x)` (normal branch) or `θ < φ(x)` (abnormal). A zero-sum example is skipped because the
  branches agree. The minimal consistent θ is the candidate (the EXT-1 prior).
- **Shared validation:** 6 fresh probes are labelled once; every candidate axis is checked
  against all six. The narrowest surviving interval is committed; if none survives, **abstain**.
- **Held-out axes:** `range` and `posneg` are not in the declared library. `ORACLE_AXIS` is given
  the true held-out axis and is an information upper bound, not a deployable arm.

Every battery label, interval check, validation label and candidate check is charged.

## 3. Design — frozen before test seeds

16 fresh drand seeds. In-library: 4 axes × 3 thresholds × 16 tasks = 3,072 tasks. Held-out:
2 axes × 2 thresholds × 16 tasks = 1,024 tasks. Coincident: 256. Nine arms; 4,352 task rows.
Primary endpoint: `SELECTOR` in-library pooled solve ≥ 0.95, false ≤ 0.01, and ≥ 0.50 above the
best fixed axis. Held-out refusal is a separate preregistered claim (H4).

## 4. Results

| arm | in-library solve | false | abstain | axis recovery | labels | ops |
|---|---:|---:|---:|---:|---:|---:|
| **SELECTOR** | **1.0000 (3072/3072)** | **0** | 0.000 | **1.000** | 33.0 | 221 |
| FIXED_MAXABS | 0.2500 | 0 | 0.750 | 1.000 | 28.5 | 206 |
| FIXED_LEN | 0.2500 | 0 | 0.750 | 1.000 | 28.5 | 206 |
| FIXED_SUMABS | 0.2500 | 0 | 0.750 | 1.000 | 28.5 | 210 |
| FIXED_FIRSTABS | 0.2500 | 0 | 0.750 | 1.000 | 28.5 | 206 |
| ORACLE_AXIS | 1.0000 | 0 | 0.000 | 1.000 | 33.0 | 220 |
| RANDOM_AXIS | 1.0000 | 0 | 0.000 | 1.000 | 33.0 | 221 |
| NORMAL_BRANCH (sum) | 0.0036 | **3061 (99.64 %)** | 0.000 | — | 0 | 202 |
| ABSTAIN | 0.0000 | 0 | 1.000 | — | 27.0 | 202 |

Per-axis `SELECTOR`: maxabs 1.000, len 1.000, sumabs 1.000, firstabs 1.000 (0 false each).
Each fixed arm solves exactly its own axis (0.25 pooled) and abstains elsewhere.

Held-out:

| axis | SELECTOR solve / false | ORACLE_AXIS solve / false | ABSTAIN |
|---|---:|---:|---:|
| `range` | **0.000 / 0.000** | 1.000 / 0.000 | 1.000 |
| `posneg` | **0.000 / 0.000** | 1.000 / 0.000 | 1.000 |

- **H1 ✅** pooled solve 1.000, false 0/3072 (CP95 0.00098).
- **H2 ✅** every declared axis solved at 1.000.
- **H3 ✅** SELECTOR 1.000 vs best fixed 0.250 (difference 0.750).
- **H4 ✅** both held-out axes refused (solve 0, false 0), while the oracle solves them
  (1.000): the information is present, the declared library is the constraint.
- **H5 ✅** `NORMAL_BRANCH` false 99.64 %: the predecessor fails.
- **H6 ✅** coincident: SELECTOR false 99.22 %, `ABSTAIN` 0. The hidden-only boundary holds.
- **H7 ✅** SELECTOR 221 ops vs 207 mean fixed (**1.066×**); 33 labels/task.
- **H8 ✅** axis recovery 1.000 on in-library solved tasks.

## 5. What genuinely changed

1. **Multi-axis selection is solved by designed data, not by a prior.** `RANDOM_AXIS` matches
   `SELECTOR` exactly: consistency with the ladder battery leaves the correct axis, so a random
   choice among survivors is harmless. This refines EXT-1: for a single axis the minimal prior
   was causal because no battery distinguished alternatives; with a battery the axis is
   identified, and the prior among survivors is not the binding factor.
2. **Refusal is a real safety property, not an abstention slogan.** Both undeclared axes are
   refused at 0 false, and the oracle shows the refusal is a *library* limit, not an
   information limit: the same data support a correct 1.000-solve program on the held-out axis.
3. **The capability boundary is now explicit.** It is the declared axis set. The next object is
   grammar invention, not another trigger or selector.
4. **Coincidence still defeats selection.** A truth equal to `sum` on every observable input and
   different only on hidden is false-committed 99.22 % of the time; only `ABSTAIN` avoids it,
   by never committing. This is the same boundary measured by ADEQ-1, OBS-1 and EXT-1.

## 6. Cost and honest accounting

- 4,352 task rows; 32,512 arm-evaluations; **6,876,810** charged primitive applications.
- `SELECTOR`: 221 ops and 33 oracle labels per task; 1.066× the mean fixed arm.
- Battery: 27 labels; validation: 6 labels; interval checks: 4 axes × |obs|.
- Wall time 16.2 s; 0 model calls; 0 external API calls apart from drand and RFC-3161.
- Fixed arms abstain rather than false-commit when their axis is wrong (0 false, 0.75 abstain);
  they are not safety failures, only capability failures.

## 7. Limits

- Constructed integer-list families; one host; one team; **0 external replications**.
- The axis library and thresholds are declared by the experimenter. This study tests selection
  and refusal, not invention.
- Only two held-out axes are tested; refusal on other undeclared predicates is not established.
- The ladder battery is a design choice; a different battery could change identifiability and
  label cost. It is reported, not assumed free.
- `ORACLE_AXIS` is an information upper bound, not a deployable mechanism.
- The coincident family is adversarial by construction and defines the information-theoretic
  boundary.
- The verifier is an independent reimplementation by the same team, not an external auditor.

## 8. Architecture update

The synthesis object now has a **grammar stage**:

```
(program or abstention,
 separating certificate,
 adequacy risk over a declared alternative class,
 (schema, inferred parameter) when the class is inadequate,
 **(axis, threshold) selected from a declared library, or refusal**) 
```

Identification, adequacy, parameter invention and grammar selection are distinct gates. Refusal
is the correct output when no declared axis explains the residual, and it is measured.

No AGI / RSI / Level-E change. The public status line is unchanged.

## 9. Exact next objective

**RSI-GRAM-2 — grammar invention from the residual.** The oracle result makes the target
precise: the held-out axes are solvable from the same labels, so the missing piece is constructing
the predicate, not observing it. Competitors:

1. `EXTENDED_LIBRARY` (add `range`/`posneg` and re-run selection) — a declared-structure control;
2. `FEATURE_COMPOSE` (compose primitive features under a declared grammar and a designed battery);
3. `ORACLE_AXIS` — upper bound;
4. `REFUSE` — the GRAM-1 safety baseline.

Primary endpoint: held-out-axis solve ≥ 0.90 at false ≤ 0.01, with an axis **outside the feature
grammar** refused at false ≤ 0.02, and the coincident control unsolved. A first, unsealed
prototype of `FEATURE_COMPOSE` was unreliable (MDL over ~500 features selected spurious simple
features), so the next study must preregister the feature grammar, the contrast battery and the
validation protocol, and must report the multi-candidate rate. If composition cannot beat the
extended-library control, the honest conclusion is that the capability is the declared feature
space and the next object is open-ended feature invention, not another selector.
