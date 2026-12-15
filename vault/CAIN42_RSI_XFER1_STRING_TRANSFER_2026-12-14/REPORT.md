# RSI-XFER-1 — the selection/refusal mechanism transfers to strings; the integer-calibrated controls do not

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-XFER-1-STRING-AXIS-TRANSFER` · **Prereg SHA-256:** `dffe139ea86c3a5b…`
(RFC-3161 frozen at `https://timestamp.sectigo.com` before the test seeds were run)
**Verdict:** **`NOT_SUPPORTED`** — H1 ✅ H2 ✅ H3 ✅ H4 ✅ **H5 ❌ H6 ✅ H7 ✅ H8 ❌**
**External replications: 0 · Model calls: 0 · Arm-evaluations: 24,384 · Primitive applications: 8,333,532**

> The frozen decision rule requires H5, so the verdict is `NOT_SUPPORTED`. The substantive
> transfer gates H1–H4 pass; the failures are a **control estimand calibrated on integers** (H5)
> and an **axis-identity metric that ignores behavioural equivalence** (H8), not failures of the
> selection/refusal mechanism. This distinction is the result.

## 1. Why this study

Every recent capability claim — CERT/CRITIC/VALID/ADEQ, OBS-1, SCHEMA-1/2, GRAM-1 — is on
constructed integer lists. GRAM-1 solved all four declared axes (3,072/3,072, 0 false) and
refused undeclared axes, but only in that domain. The mission requires evidence that capabilities
transfer to unfamiliar problem structures. This study applies the **same mechanism** to strings:
threshold-interval inference, minimal-theta prior, shared validation and refusal, with string
features and a string battery.

## 2. Design

- **Domain:** strings over `[a-z0-9]`, length 1–16. Normal branch declared as `len(x)`.
- **Declared axes:** `len`, `distinct`, `max_ord`, `digit`.
- **Held-out axes:** `n_a` (count of 'a'), `vowel` — absent from the declared library.
- **Battery:** 48 strings varying length, alphabet diversity, character codes, digits and vowels.
- **Heavy boundary:** `COINCIDENT` (truth equals `len` on every observable input).
- 12 fresh seeds × 16 tasks/cell; 12 in-domain cells, 4 held-out cells. 3,264 task rows.
- **Primary:** SELECTOR in-domain solve ≥ 0.95, false ≤ 0.01; held-out refusal solve ≤ 0.05,
  false ≤ 0.02, with `ORACLE_AXIS` ≥ 0.95 (information present).

### Attempt 1 — INVALID, preserved

`ATTEMPT1_INVALID/`: the `FIXED_MAXORD` arm parsed its axis as `"maxord"` instead of `"max_ord"`,
so the fixed max-ordinal control had no candidate on any task. The primary arms and the verdict
were unaffected, but the fixed-arm baseline was invalid; the attempt is discarded rather than
partially cited. The bug was caught by the zero-CAIN verifier (an arm that never fires is a
failed control, not a zero). Attempt 2 uses an explicit arm→axis map and fresh seeds.

## 3. Results (attempt 2)

| arm | in-domain solve | false | abstain | axis recovery | labels | ops |
|---|---:|---:|---:|---:|---:|---:|
| **SELECTOR** | **1.0000 (2304/2304)** | **0** | 0.000 | 0.917 | 54.0 | 354 |
| FIXED_LEN | 0.3333 | 0 | 0.667 | 0.750 | 50.0 | 339 |
| FIXED_DISTINCT | 0.4167 | 0 | 0.583 | 0.600 | 50.5 | 340 |
| FIXED_MAXORD | 0.3333 | 0 | 0.667 | 0.750 | 50.0 | 339 |
| FIXED_DIGIT | 0.4167 | 0 | 0.583 | 0.600 | 50.5 | 340 |
| ORACLE_AXIS | 1.0000 | 0 | 0.000 | 1.000 | 54.0 | 351 |
| REFUSE | 0.0000 | 0 | 1.000 | — | 48.0 | 333 |
| NORMAL_BRANCH (`len`) | 0.2322 | **1769 (76.78 %)** | 0.000 | — | 0 | 333 |

Per-axis SELECTOR: `len` 1.000, `distinct` 1.000, `max_ord` 1.000, `digit` 1.000 (0 false each).
Each fixed arm solves exactly its own axis (1.000 on-axis, 0.33/0.42 pooled).

Held-out:

| axis | SELECTOR solve / false | ORACLE_AXIS solve / false | REFUSE |
|---|---:|---:|---:|
| `n_a` | **0.000 / 0.000** | 1.000 / 0.000 | 1.000 |
| `vowel` | **0.000 / 0.000** | 1.000 / 0.000 | 1.000 |

- **H1 ✅** 1.0000, false 0/2304 (CP95 0.00130).
- **H2 ✅** every declared axis solved at 1.000.
- **H3 ✅** SELECTOR 1.000 vs best fixed 0.4167 (difference 0.583).
- **H4 ✅** both held-out axes refused (0 false), oracle solves both at 1.000.
- **H5 ❌** `NORMAL_BRANCH` false **76.78 %** < 0.90.
- **H6 ✅** `COINCIDENT`: SELECTOR false 97.40 %, ABSTAIN 0.
- **H7 ✅** 354 ops vs 339.5 mean fixed (**1.042×**); 54 labels/task.
- **H8 ❌** axis recovery **0.917** < 0.95.

## 4. Why H5 and H8 failed — and why that is the finding

**H5 is a control estimand mis-calibrated on integers.** On the integer families the hidden set
is almost always abnormal, so committing the normal branch is almost always wrong. On strings,
the hidden distribution contains many strings inside the normal region; `len` is the correct
commitment on **23.22 %** of tasks. The predecessor-failure rate is therefore diluted to 76.78 %.
The mechanism is not at fault: on the tasks where the normal branch is wrong, the selector solves
them at 1.000 with 0 false. The correct estimand is *abnormal-conditional* predecessor failure,
or a task-level control, not a pooled rate calibrated on another domain.

**H8 is an identity metric that ignores behavioural equivalence.** The selector's axis label is
`max_ord` on 192 `len` tasks (all solved). On the declared support, `max_ord ≤ 22` and `len ≤ 16`
induce the same partition of the observed strings, so the program is behaviourally correct and
the solve is 1.000; only the label differs. Axis recovery should be scored by behavioural
equivalence on a held-out support, not by axis identity. This is a measurement defect, not a
capability defect.

## 5. What genuinely transferred

1. **Selection:** pooled in-domain solve 1.0000 with 0 false, across four string axes and three
   thresholds each. This reproduces GRAM-1's integer pattern (1.0000/0) in a different domain.
2. **Refusal:** both undeclared string axes are refused at 100 % (0 false), while the oracle
   solves them at 1.000. The boundary is the declared axis set, exactly as in integers.
3. **Cost:** 54 labels and 1.042× the fixed-arm ops; the battery is the dominant label cost.
4. **What did not transfer:** the *control thresholds* and the *axis-identity metric*, both
   artifacts of the integer task distribution. This is a methodological result: transfer claims
   must carry domain-calibrated controls and behavioural metrics.

## 6. Verification and compute

- Zero-CAIN verifier replays **3,264 rows / 24,384 arm-evaluations with 0 mismatches**.
- **8,333,532** charged primitive applications; 74.7 s; **0 model calls**; 0 external API calls
  beyond drand and RFC-3161.
- Attempt 1 preserved with its invalidating bug; not cited.

## 7. Limits

- Constructed string families; one host; one team; **0 external replications**.
- The declared axes and battery are domain-specific declarations. What transfers is the
  selection/refusal algorithm and its quantitative pattern, not a universal feature space.
- Only two held-out string axes; broader ontology shift is untested.
- The verdict is `NOT_SUPPORTED` under the frozen rule. It is not rescued here; the report
  separates the substantive transfer evidence from the failed controls.
- The zero-CAIN verifier is an independent reimplementation by the same team, not an external
  auditor.

## 8. Architecture update

No new mechanism. The GRAM-1 grammar stage is confirmed to be **domain-generic in algorithm** and
**domain-specific in declarations**. The architecture must therefore carry an explicit
domain-declaration object (feature set, battery, base branch) and must not present selection
success as domain-independent capability.

No AGI / RSI / Level-E change. The public status line is unchanged.

## 9. Exact next objective

**RSI-XFER-2 — domain-calibrated transfer protocol and a second unfamiliar domain.** Correct the
two measurement defects before any further capability claim:

1. Replace pooled predecessor failure with **abnormal-conditional false rate** (and report the
   normal-fraction of the hidden distribution).
2. Replace axis identity with **behavioural equivalence on a held-out support**.
3. Add a third domain (e.g., short integer vectors with a different feature basis, or labelled
   graphs) and a **held-out axis** in each; keep the oracle, refuse, coincident and invalid-attempt
   controls.
4. Primary: corrected H5 (abnormal-conditional ≥ 0.90) and corrected H8 (behavioural recovery
   ≥ 0.95) hold in **both** domains, with solve ≥ 0.95 and false ≤ 0.01. If they do not, the
   honest conclusion is that selection is domain-generic in algorithm but not in calibration,
   and cross-domain claims require per-domain control calibration.
