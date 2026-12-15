# RSI-OOS-7 — composition generalizes to a third library and to unseen pairings

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-OOS-7` · **Prereg SHA-256:** `ad70aee7…` (RFC-3161 frozen after dev, before held seeds)
**Verdict:** **`UNSEEN_PAIRING_COMPOSITION_SUPPORTED`** — X1–X5 all pass
**External replications: 0 · Model calls: 0**

## 1. Question

OOS-3 showed two learned libraries compose zero-shot; OOS-4 promoted those compositions into
primitives. Both tested only the pairs seen in development. Does the composition mechanism
generalize to a **third library and pairings never seen together**?

## 2. Design

Libraries:

* **A:** `win3_sum∘diff1`, `square∘prefix_sum`
* **B:** `mod3∘prefix_sum`, `diff1∘square`
* **C:** `B1∘A1` (C11), `B2∘A2` (C22) — promoted compositions
* **D:** learned from disjoint dev seeds → `abs_diff1∘square`, `win3_sum∘sign`

Held roles per seed (10): C11, C22 (controls); **X1 = A(D1(C11(x)))**, **X2 = A(D2(C22(x)))**,
**X3 = A(C11(D1(x)))**, **X4 = A(C22(D2(x)))** (unseen pairings); D1, D2 (new-family
controls); U, binary. Cross targets are filtered so the A+B+C vocabulary cannot solve them.

Arms: BASE, LIB_C (A+B+C), LIB_CD (A+B+C+D), GATE_CD (13-of-14 propose-and-validate subset).
12 fresh drand seeds, 120 tasks.

## 3. Result

| arm | solve | mean ops | vs BASE |
|---|---:|---:|---:|
| BASE | 0.408 | 67,098 | 1.000× |
| LIB_C | 0.600 | 111,028 | 1.655× |
| LIB_CD | 1.000 | 52,257 | 0.779× |
| **GATE_CD** | **1.000** | **26,328** | **0.392×** |

| subset | BASE | LIB_C | LIB_CD | GATE_CD |
|---|---:|---:|---:|---:|
| **cross (X1–X4)** | 0.000 (93,254) | 0.000 (188,902) | **1.000** (52,852) | **1.000** (29,668) |
| controls (C11,C22,D1,D2) | 0.521 (54,330) | 1.000 (39,568) | **1.000** (20,353) | **1.000** (11,700) |
| unrepresented (U,bin) | 1.000 (40,326) | 1.000 (98,202) | 1.000 (114,876) | 1.000 (48,906) |

* **X1 ✅** cross: LIB_CD 1.000; LIB_C 0.000; BASE 0.000.
* **X2 ✅** controls 1.000 ≥ 0.95.
* **X3 ✅** GATE cross 1.000; overall 26,328 ≤ 0.75 × 67,098 = 50,324 → **0.392×**.
* **X4 ✅** GATE solve 1.000 ≥ LIB_CD − 0.02; GATE 26,328 ≤ 1.10 × 52,257 → **0.504×**.
* **X5 ✅** 0/361 hidden-wrong.
* **Verdict: `UNSEEN_PAIRING_COMPOSITION_SUPPORTED`.**

## 4. What the data establish

1. **Composition generalizes to unseen pairings.** Four pairings never seen in development —
   D after C and C after D — are solved 48/48 with the union of the three libraries; neither
   A+B+C nor base solves any of them.
2. **A third independently learned library composes immediately.** D was learned from its own
   dev tasks and was never trained against C; the search composes them as a 2-chain.
3. **Composition is not pair-specific.** The mechanism is not limited to the A/B pairs that
   OOS-3/OOS-4 used; it composes arbitrary learned primitives that fit the grammar.
4. **The gate retains the win.** Subset selection keeps the cross and control solves while
   cutting cost to 0.392× base and 0.504× the union, and correctly disengages on unrepresented
   tasks (48,906 vs LIB_CD 114,876).

## 5. Honest bounds

* Cross targets are **constructed** to lie beyond A+B+C; "A+B+C fails" is a manipulation check,
  not a discovery.
* The pairings are unseen but structurally similar: every cross target is a 2-chain of learned
  primitives. This is compositional generalization, not open-ended algorithm invention.
* D's learned form differs from the intended motif (`abs_diff1∘square` instead of
  `diff1∘square`) — an equivalent learned chain; the cross tasks use the learned form.
* The gate is a restricted search over three candidate shapes, not a learned policy.
* One constructed family, one host, **external replications 0**.

## 6. Verification and compute

`verify_oos7_offline.py` (zero CAIN imports) re-implements the DSL and gate, checks the prereg
hash/status/external count/code hashes, the 12×10 task table, depth-1 exclusion, rebuilds every
GATE_CD subset, **replays all 361 accepted solutions** (0 hidden-wrong), re-runs the A+B+C union
search on a cross sample to confirm D is necessary, and recomputes aggregates, contrasts, flags
and verdict: **OOS7 VERIFIED**.

Compute: **30,805,454** charged primitive applications (BASE 8.05M, LIB_C 13.32M, LIB_CD 6.27M,
GATE_CD 3.16M) plus construction filters (A+B+C search on cross candidates, not charged to any
arm); 0 model calls.

## 7. Gate status

* **C (compositional discovery): PASS (bounded)** — composition generalizes to a third library
  and unseen pairings.
* **D (composition-preserving selection): PASS/PARTIAL** — the gate selects the right subset;
  still a restricted search.
* **E (superior selection): PARTIAL/POSITIVE** — GATE_CD dominates BASE, LIB_C and LIB_CD on
  this constructed mix.
* **G (capability per compute): PASS/POSITIVE (bounded)** — 0.392× base, 0.504× union, all
  solves retained.
* **I (third-order): FAIL/PARTIAL** — unchanged. **O (external): FAIL (0).**

## 8. Exact next objective — OOS-8: composition under distribution shift

The strongest claim — arbitrary learned primitives compose — now needs an adversarial
generalization test:

1. **Out-of-range shift:** same primitives, but held inputs are 2–3× longer and take values
   outside the fitted range; different outer atoms.
2. **Partial applicability:** tasks where a learned primitive explains only part of the data
   (one regime), with the rest governed by a different function; the gate must disengage or
   select the right subset rather than force the composite.
3. Prediction: full-shift solve ≥0.90 at ≤0.60× base; on partial tasks, forced composition
   fails while the gate's disengagement keeps the cost within 1.10× base.
4. External stays 0; package OOS-1..7 as a reproduction kit.

## 9. Evidence

`OOS7_PREREGISTRATION.json/.tsq/.tsr` · `OOS7_RESULTS.json` (480 raw rows, subsets) ·
`OOS7_TASKS.json` (run-dumped streams) · `verify_oos7_offline.py` + `VERIFY_LOG.txt` · code
`cain/meta_evo_v10/oos7_unseen_pairings.py`.
