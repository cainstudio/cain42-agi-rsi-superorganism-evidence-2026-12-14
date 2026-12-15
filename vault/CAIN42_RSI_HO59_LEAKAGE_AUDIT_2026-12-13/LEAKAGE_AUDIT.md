# Leakage audit — the short-input batteries overlap the truth set used to score them

**Status line:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Audit date:** 2026-12-13 · **Auditor:** CAIN-42 HO-line (adversarial self-audit)
**Scope:** RSI-HO-51, HO-53, HO-54, HO-55, HO-57, HO-58, HO-59A, HO-59B
**Corrective study:** `CAIN42_RSI_HO60_DISJOINT_COVERAGE_2026-12-13`

## 1. Finding

In `cain/ho10_power/phase_ho55_fresh_transfer.py`, `_ctx` builds the truth set used to
score *wrong accepts* as:

```python
for x in list(pool) + F["short"]() + ground + fresh:
    ...
return task, true_fn, pool, [(x, true_fn(x)) for x in ti]
```

`F["short"]()` is the **complete** short-input list of the family (155 inputs for both
A and B). The same list is the source of the static short batteries:

* HO-59A `shorts = h55.FAM[fam]["short"]()` — the battery **is** the 155-input short list.
* HO-59B `make_static("short", rng)` — `rng.sample(h55.FAM["A"]["short"](), 86)`.
* HO-58 `short_sample(n, tag)` — `random.sample(h55.FAM["B"]["short"](), n)`.

Therefore every "short battery" input is also an input on which the candidate is
subsequently scored. A candidate accepted by the battery is guaranteed correct on those
truth inputs. This is **test-set overlap**, not an independent held-out evaluation.

## 2. Quantification

| study | battery | size | inputs also in the scoring truth set | fraction |
|---|---|---:|---:|---:|
| HO-59A (A and B, each) | STATIC_SHORT = all short | 155 | **155** | **100 %** |
| HO-59B | SHORT / SHORT_ONLINE | 86 | **86** | **100 %** |
| HO-58 | CARRY_SHORT (B short) | 86 | 24 in A's short space | 28 % |
| HO-58 | CARRY (harvested H_B) | 86 | 10 in A's short space | 12 % |
| HO-58 | CARRY_LEN (length-matched) | 86 | 29 in A's short space | 34 % |
| HO-58 | CARRY_ALLSHORT (all B short) | 155 | 39 in A's short space | 25 % |

Notes:
* HO-59A/B are the clean cases: the battery is a subset of the truth set by construction.
* HO-58 is cross-family (B battery, A truth), so only the intersection of the two short
  spaces (39 inputs) can overlap. The control `CARRY_LEN` has *more* overlap (29/86) than
  `CARRY` (10/86), so the F1 failure is not explained by overlap favoring `CARRY`; but the
  `CARRY` vs `CARRY_SHORT` comparison is between two partially overlapping sets and is
  not a clean test of selection.
* In HO-51/53/54/55 the online harvest adds inputs returned as `viol` from the truth set.
  Because the short list is global to the family, harvested short inputs are also truth
  inputs for later tasks, including HO-51's "held-out" tasks. The held-out split is
  therefore not clean with respect to the short region.

Reproduce: `python3 - <<'PY' ... h55._ctx and h55.FAM['A']['short'] ... PY`
(see `recompute_overlap.py` in this directory; it imports CAIN and prints the table).

## 3. What this invalidates, and what it does not

**Invalidated as causal claims**
* "Short inputs are intrinsically more discriminative than long inputs" (HO-58
  `LENGTH_EXPLAINS`, HO-59B `STATIC_SHORT_DOMINATES`). The comparison is between a
  battery that covers part of the scoring set and batteries that do not.
* "The fixed design beats learning" (HO-59A `DESIGN_SUFFICES`) as stated. The static
  155-input battery is a subset of the truth set; its 95 → 5 reduction is partly
  guaranteed. The experiment does not measure the battery's effect on *uncovered* truth
  inputs separately.
* "The evaluator's own failures identify the short regime" (HO-51) is confounded with
  the shared short test list, though the observation that failures concentrate on short
  inputs remains a fact about where accepted-but-wrong programs differ.

**Not invalidated**
* The engineering fact that adding candidate-failing inputs to an acceptance battery
  rejects candidates that fail on those inputs. That is close to definitional.
* The cross-family *direction* in HO-58 (a B-derived battery reduces A wrong accepts) is
  not fully explained by overlap, because only 10–24 of 86 inputs can overlap. But the
  effect size is not cleanly attributable to selection or to a short prior.
* The HO-60 design removes the overlap by construction; its result is the replacement
  evidence.

## 4. Corrective design (HO-60)

Truth and battery are **independent draws from the same distribution**, and every task's
truth set is generated with all battery inputs excluded:

* SHORT_TRUTH: truth 155 inputs, length 1–4 over the family alphabet.
* LONG_TRUTH: truth 155 inputs, length 40–80 over the same alphabet (secondary/ceiling).
* MIXED_TRUTH: half short, half long.
* Arms: EMPTY, SHORT86, LONG86, MIXED86, DEPLOY86 (regime-matched fresh draw).
* Invariant checked in the results: `battery ∩ truth = ∅` for every task (maximum 0).

The preregistered question is whether the short advantage survives disjointness and
whether the governing variable is **coverage of the evaluation distribution** rather
than input length.

## 5. Honest limits of this audit

This audit identifies a confound; it does not by itself establish that the prior effects
are zero. It also cannot re-score the sealed HO-58/59 rows on a disjoint truth set
without re-running the studies. HO-60 is a fresh, preregistered re-run with disjoint
samples, not a re-analysis of the old rows. No external replication exists (count 0).
