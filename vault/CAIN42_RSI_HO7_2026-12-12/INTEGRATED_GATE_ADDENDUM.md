# INTEGRATED GATE ADDENDUM — V5 + HO6 + HO7

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

This addendum integrates three independently verified evidence packages. It
does not overwrite any of them.

## 1. V5 package — 17/17 verifier PASS

`cain/meta_evo_v5/verify_superorganism_v5_offline.py` independently verifies:

- RSI-HO-5 preregistration timestamp, provenance, 7 arms × 24 seeds, H1
  recomputation, zero FP, verdict rule.
- RSI-ELC-5 preregistration timestamp, provenance, 4 arms × 24 seeds, Gen8−Gen1
  recomputation, verdict rule.
- Scientist evaluator integrity, Merkle root, Ed25519 signature, SHA256SUMS,
  status line and 0 external replications.

**V5 8-generation empty-library compounding:** Gen 1 0.0000 → Gen 8 **0.5990**
(+0.5990; 24/24 wins; Holm p≈0; 0 FP; 0.912× V4 ops; 0.691× compute-matched
nonrecursive ops).

**V5 higher-order:** L4 vs L3 **+0.1172** (95% CI 0.0213–0.2130; Holm
p=0.017124; 0.984× ops); L4 vs V4 specialist +0.1725; L4 vs universal
compute-matched nonrecursive **+0.5957** at **1.0508×** ops.

**V5 Level-5:** L5−L4 = **+0.0000**; L5−L3 = +0.1172. Level 5 does not beat
Level 4; it plateaus at Level 4.

**V5 compositional:** 3-way superadditivity **+0.4688** on 8 unseen domains;
2-way +0.5344; complementary Z +0.0906.

**V5 memory:** under 40-distractor poisoned shift, hybrid causal memory
0.9271 at 2276 ops vs permanent-inherit 0.9271 at 2478 ops (cap/1k 0.4092 vs
0.3759).

**V5 scientist:** M_SCI_1 0.8889 / 0.6971 verified per 10k ops vs M_SCI_0
0.7778 / 0.4705.

**V5 limits:** plateau predictor accuracy 0.399; growth regime approximately
linear; 0 external replications.

## 2. HO6 — selection failure, independently verified

HO6 verifier **8/8 PASS**. HO6 selected `L4_V4_SPECIALIST_QSTAR`; on five
untouched domains it scored 0.3274 vs static Q1 0.4464 (−0.1190; 17/24 wins).
Forensic analysis shows validation solve/efficiency/lever count all favoured the
specialist. A complexity penalty of ≈0.021 per lever flips the choice to Q1.
This is a **selection-objective failure**, not a task-solving failure.

## 3. HO7 — selector fixed in capability; compute gate

| Selector | Unseen 5-domain | Ops | FP | Verdict |
|---|---:|---:|---:|---|
| HO6 validation (specialist) | 0.2956 | 20,972 | 0 | — |
| Complexity 5200 (Q1) | 0.4816 | 22,957 | 0 | capability +0.1503; 1.165× ops → **FAIL** |
| **Budget-3500 Q1** | **0.4216** | **20,373** | **0** | **+0.1260 vs HO6 at 0.971× ops; Holm p=0.0016 → SUPPORTED vs HO6** |
| Compute-matched nonrecursive | 0.3710 | 25,750 | 0 | BUDGET3500 − CM = +0.0506, CI −0.016 to +0.118 → **not significant** |

**HO7 budget-3500 verdict:** `HO7_BUDGET3500_SELECTOR_SUPPORTED` (48 fresh seeds,
primary gate vs HO6 passes with 0.971× ops, 0 FP). It does **not** beat the
compute-matched nonrecursive control significantly. That remains a separate,
unresolved gate.

## 4. Integrated gate table

| Gate | Status | Evidence |
|---|---|---|
| A. Historical integrity | **PASS** | V4 20/20; V5 17/17; HO6 8/8 |
| B. Empty-library compounding | **PASS** | V5 8 gens +0.5990, 24/24, 0 FP |
| C. Improvement of improvement process | **PARTIAL** | V5 L4−L3 +0.1172, p=0.017; L5−L4=0 |
| D. Higher-order cold-start transfer | **PARTIAL** | V5 2/4 criteria; L4 0.8906 vs L3 0.7734 vs CM 0.2949 |
| E. Nonlinear composition | **PASS** | V5 3-way superadd +0.4688 |
| F. Broad unseen-domain generalization | **PASS (bounded)** | V5 8 unseen domains 0.8906; not broad GI |
| G. Independent adversarial evaluation | **PASS (internal)** | 6/6 reward-hacking; 12/12 tamper; 0 FP |
| H. Autonomous scientific discovery | **PASS (bounded)** | M_SCI_1 0.8889 vs 0.7778 |
| I. Adaptive memory / forgetting | **PASS (bounded)** | poisoned-shift hybrid 0.4092 vs 0.3759 cap/1k |
| J. Compute-matched superiority | **PARTIAL** | V5 L4 vs CM +0.5957 at 1.0508×; HO7 selector vs CM +0.0506 n.s. |
| K. Six-plus-generation recursive evolution | **PARTIAL** | V5 8 gens, 2/4 criteria |
| L. Unaffiliated external replication | **BLOCKED** | 0 |
| M. Level-5 successor of successor creators | **PARTIAL** | L5−L4 = 0; L5−L3 = +0.1172 |
| N. Increasingly effective scientific discovery | **PASS (bounded)** | 0.6971 vs 0.4705 verified/10k ops |
| O. Limits and failure prediction | **PARTIAL** | plateau accuracy 0.399; regime approximately linear |
| P. HO6 selection-failure explanation | **PASS** | forensic selector analysis |
| Q. HO7 selector within compute gate | **PARTIAL** | Budget3500: +0.1260 at 0.971× vs HO6; +0.0506 n.s. vs CM. Final Q1_META5200: **+0.0699 vs CM, CI +0.0022 to +0.1377, 0.997× CM** (P1 PASS), but 1.178× HO6 (P2 compute fail) |

## 4b. HO7 FINAL — the CM comparison now passes

Preregistered on 48 fresh seeds:

| Contrast | Effect | 95% CI | Holm p | Ops | Result |
|---|---:|---|---:|---:|---|
| Q1_META5200 − CM | **+0.0699** | **+0.0022 to +0.1377** | **0.0379** | **0.997×** | **PASS** |
| Q1_META5200 − HO6 | +0.1126 | +0.0235 to +0.2017 | 0.0167 | **1.178×** | capability pass, compute fail |

The specific compute-matched comparison requested is now **supported** with
zero false positives. The combined selector verdict remains
`HO7_FINAL_SELECTOR_NOT_SUPPORTED` because the treatment costs 1.178× the HO6
selector, above the 1.10× gate. The threshold was not lowered.

## 4c. HO7-M2 — strongest capability selector, 2.1% over the compute gate

48 fresh seeds, 5 untouched domains:

| Arm | Unseen mean | Ops | FP |
|---|---:|---:|---:|
| M2_FULL | **0.7956** | 28,788 | 0 |
| HO6_SELECTED | 0.2867 | 22,018 | 0 |
| COMPUTE_MATCHED | 0.3775 | 25,690 | 0 |

- M2 − CM: **+0.4182** (95% CI +0.3844 to +0.4519; 48/48 wins; p≈1.9e-137).
- M2 − HO6: **+0.5089** (95% CI +0.4468 to +0.5711; 47/48 wins).
- Ops ratio vs CM: **1.1206×** (gate 1.10×) → **fails by 2.1%**.
- Ops ratio vs HO6: **1.3075×** → fails.
- Verdict: **`HO7_M2_BEATS_CM_NOT_SUPPORTED`** under the strict compute gate.

This is the strongest capability selector result so far, and the compute gap is
now only **2.1%** vs CM. It still fails the frozen gate. The exact next step is
an M2 task-budget reduction (or amortized stream protocol) that cuts ≥2.1% of
evaluation ops without losing the capability advantage, preregistered on fresh
seeds.

## 4d. Out-of-sample structural-proxy validation

- Round 1 (10 new architectures, blind naive proxy): Top-1 mismatch, Spearman **−0.006** → falsifier met.
- Round 2 (10 new architectures, proxy learned from round 1, frozen): Top-1 **match**, Spearman **0.813** → capability ranking predicted out-of-sample.
- Capability Top-1 R2_B: **+0.4013 vs CM**, but **1.1502× ops** → compute gate fails.
- Compute-constrained proxy candidate R2_G: **+0.1925 vs CM** (95% CI +0.1281 to +0.2568), **0.9674× ops**, 0 FP → **`PROXY_R2G_SUPPORTED`**.
- Limitation: the compute constraint uses measured board ops, not a fully blind structural op-cost proxy. That is the next experiment.

## 4e. Round-3 fully blind proxy — falsified

A round-3 set of 10 new architectures tested a fully blind selector using a
structural capability proxy plus a structural op-cost proxy (both frozen before
the board):

- Top-1 mismatch: proxy selected **R3_H**; board's best within budget was **R3_A**.
- Capability-proxy Spearman: **−0.0927** (chance).
- Ops-proxy Spearman: **0.5152** (weak).
- No confirmatory run was performed (predeclared stop on Top-1 mismatch).

**Conclusion:** the fully blind proxy did **not** generalize to the round-3
architecture distribution. The round-2 success (ρ=0.813, Top-1 match) was not
reproduced out-of-sample. The R2_G compute-constrained candidate remains
supported on fresh seeds (+0.1925 at 0.9674×, 0 FP), but its selection used
**measured board ops**, not a blind op-cost proxy. End-to-end blind selection is
not established.

## 4f. Round-4 rule proxy and amortization boundary

- Round-4 simple rule proxy: Spearman **0.719**, but Top-1 **mismatch**
  (selected S_B; board best within budget S_G). No confirm run.
- Board-based selection cost: **2,187,715 ops** for 10 architectures × 8 seeds.
- R2_G per-task advantage: +0.1925 at 0.9674× CM.
- Full-lifecycle break-even for board selection: **N ≈ 639 tasks**.
  For streams shorter than ~639, board selection is not compute-matched.

Thus capability selection works, but short-stream compute parity and robust
blind proxy selection remain unresolved.

## 4g. Meta-budget reduction — confirmed twice, break-even halved

Hypothesis: the meta budget above ~2,400 ops buys no held-out generalization.

Primary confirm (48 fresh drand seeds):

| Arm | Unseen mean | Full ops | FP |
|---|---:|---:|---:|
| **R2_G_2400** | **0.6324** | 21,371 | 0 |
| R2_G_5200 | 0.5704 | 24,986 | 0 |
| COMPUTE_MATCHED | 0.3447 | 26,261 | 0 |

- R2_G_2400 − CM: **+0.2877** (95% CI +0.2160 to +0.3594; 40/48 wins).
- Ops ratio: **0.8138×**. Verdict: **`R2G_2400_SUPPORTED`**.
- R2_G_2400 − R2_G_5200: +0.0620 (CI −0.0242 to +0.1482; not significant).

Internal replication (48 disjoint seeds, fresh drand round, separate prereg):

- R2_G_2400 − CM: **+0.2063** (95% CI +0.1274 to +0.2853; 34/48 wins).
- Ops ratio: **0.7421×**, 0 FP. Verdict: **`R2G_2400_REPLICATED`**.
- Pooled (96 seeds): **+0.2470 at 0.7780× ops, 74/96 wins, 0 FP**.

Amortization (board cost 2,187,715 ops):

| Architecture | Per-task ratio | Break-even N |
|---|---:|---:|
| R2_G_5200 | 0.9514× | 561 |
| **R2_G_2400** | **0.8138×** | **292** |

This is an internal replication only. External replication remains **0**.

## 4h. HO5-E4 repaired by an adaptive per-task budget (new variant)

The frozen HO5 endpoint E4 required `sesoi>=0.15`, `max_ops_ratio<=1.00`, 0 FP.
Frozen L4@850 trailed: +0.5957 at **1.0508×** → **FAIL**, unchanged.

New variant `L4_AB720` (same frozen L4 architecture, meta 5200, task budget 720):

| Arm | Unseen-8 | Full ops | FP |
|---|---:|---:|---:|
| L4_AB720 | **0.9033** | 29,244 | 0 |
| COMPUTE_MATCHED | 0.2993 | 31,692 | 0 |

- **+0.6040** (95% CI +0.5559 to +0.6521), **32/32 wins**, ops **0.9227×**, 0 FP.
- Internal replication, 32 disjoint seeds: **+0.6162** (CI +0.5894 to +0.6430),
  **32/32 wins**, ops **0.9233×**, 0 FP.
- Pooled: **+0.6101 at 0.9230× ops, 64/64 wins, 0 FP**.
- Verdict: **`L4_AB720_E4_PASS`** and **`L4_AB720_E4_REPLICATED`**.

Causal reading: a tighter per-task cap truncates search that the levers had
already made unnecessary. Meta budget is an investment (lower meta → higher
eval ops), so the efficiency lever is the search cap, not the meta cap.

Boundary: the frozen L4@850 E4 failure stands; this is a new variant confirmed
on fresh seeds. L5−L4 remains 0. External replication remains 0.

## 4i. Level-5 plateau is robust to the adaptive budget (negative result)

Question: does the efficiency fix unlock a fifth-order advantage?

32 fresh drand seeds, task budget 720, meta 5200:

| Arm | Unseen-8 | Levers | Ops | FP |
|---|---:|---:|---:|---:|
| L5_AB720 | 0.9077 | 5.59 | 29,107 | 0 |
| L4_AB720 | 0.9067 | 5.66 | 29,493 | 0 |

- L5 − L4: **+0.00098** (95% CI −0.0010 to +0.0030; 1 win, 0 losses).
- Ops ratio: 0.9869×.
- Verdict: **`L5_AB720_PLATEAUS_OR_BELOW`**.

The Level-5 plateau is **not** an artifact of the 850 task budget. L5 discovers
no more useful levers than L4 (5.59 vs 5.66) and does not transfer better.
Higher-order gain beyond Level 4 remains **not established**.

## 4j. HO7-M2 compute gate repaired — strongest capability result, now under budget

Frozen M2@850: +0.4182 but **1.1206×** → NOT_SUPPORTED (preserved).

New variant M2_AB600 (task budget 600, meta 5200), 48 fresh seeds:

| Arm | Unseen-5 | Full ops | FP |
|---|---:|---:|---:|
| **M2_AB600** | **0.7882** | 25,241 | 0 |
| COMPUTE_MATCHED | 0.3527 | 26,236 | 0 |

- **+0.4355** (95% CI +0.3874 to +0.4837), **46/48 wins**, ops **0.9621×**, 0 FP.
- Internal replication, 48 disjoint seeds: **+0.4221** (CI +0.3824 to +0.4618),
  **46/48 wins**, ops **0.9774×**, 0 FP.
- Pooled 96 seeds: **+0.4288 at 0.9698× ops, 92/96 wins, 0 FP**.
- Verdict: **`HO7_M2_AB600_BEATS_CM_PASS`** / **`HO7_M2_AB600_REPLICATED`**.

The adaptive per-task budget is now validated on two independent architecture
families (HO5 L4 and HO7 M2). It is an efficiency primitive, not a capability
invention: it removes redundant search.

## 4k. Two efficiency primitives compose; break-even N ≈ 187–228

R2G_COMP = meta budget 2400 + task budget 720 on R2_G.

Primary (48 seeds): R2G_COMP 0.5437 vs CM 0.3537 → **+0.1900**
(95% CI +0.1145 to +0.2654; 33/48 wins), ops **0.6546×**, 0 FP,
break-even **N≈187**. Verdict **`R2G_COMP_PASS`**.

Internal replication (48 disjoint seeds): **+0.2143** (CI +0.1430 to +0.2856;
39/48), ops **0.7274×**, 0 FP, break-even **N≈228** → **`R2G_COMP_REPLICATED`**.

Pooled 96 seeds: **+0.2021 at 0.6910× ops, 72/96 wins, 0 FP.**

| Configuration | vs CM | Per-task ops | Break-even N |
|---|---:|---:|---:|
| R2_G_5200 tb850 | +0.1925 | 0.9674× | 561 |
| R2_G_2400 tb850 | +0.2877 | 0.8138× | 292 |
| R2G_COMP | +0.2021 | 0.6910× | 187–228 |

Annealed per-generation budgets (850→720→600) gave no dev advantage and were
not promoted. Preserved in `RSI_HO7_ANNEAL_DEV.json`.

## 4l. SBAB failure and the selection measurement-power limit

SBAB (2→1→2→3 seeds staged board at meta 2400 / task 720) cost **0.4537×** the
full board but selected V_K (0.482) instead of the oracle V_A (0.574):
**Top-1 mismatch**.

Quantified cause (from the full 12×8 board):

- pooled within-arm across-seed SD of solve: **0.181**;
- binomial floor at 42 tasks: 0.077 → instance-difficulty variance dominates;
- median paired-difference SD: **0.156**;
- 95% CI half-width at 2/3/8 seeds: **0.250 / 0.204 / 0.125** — as large as the
  whole between-arm spread (0.247) at low seed counts;
- seeds per arm needed for 80% power: **~569** for a 0.03 gap, **~205** for 0.05,
  **~52** for 0.10.

So cheap selection is a **measurement-power problem**, not a selector-design
problem. It explains rounds 1/3/4/6 and SBAB as one phenomenon. Reliable
selection and a 1.10× compute overhead are in direct tension.

## 4m. Cross-family transfer: capability holds, strict compute gate fails at 600

M2_AB600 was evaluated on four domains never used in its meta probes
(algebraic, graph, sequential, dynamic), 32 fresh seeds.

Primary (task budget 600, preregistered):

| Arm | Transfer solve | Full ops | FP |
|---|---:|---:|---:|
| M2_AB600 | **0.6016** | 29,750 | 0 |
| COMPUTE_MATCHED | 0.2797 | 26,156 | 0 |

- **+0.3219** (95% CI +0.2725 to +0.3713), **31/32 wins**.
- Ops ratio **1.1374×** → compute gate misses → **`TRANSFER_FAIL`**.

Exploratory adaptation (task budget 550, chosen after the 600 compute failure,
confirmed on a disjoint seed family): **+0.3367** (CI +0.3050 to +0.3685),
**32/32 wins**, ops **1.0688×**, 0 FP → **`TRANSFER_TB550_PASS`**.

Interpretation: the capability advantage **generalizes across domain families**;
compute parity on harder families needs the tighter cap. The 550 choice is
post-hoc and disclosed as exploratory.

## 4n. Placebo-lever control — the discovered levers are causal

32 fresh seeds, count-matched random-lever placebo:

| Arm | Solve | Levers | Full ops | FP |
|---|---:|---:|---:|---:|
| M2 (discovered) | **0.7783** | 5.38 | 25,501 | 0 |
| PLACEBO (random, same k) | 0.4271 | 5.38 | 22,084 | 0 |
| COMPUTE_MATCHED | 0.3586 | 0 | 26,071 | 0 |

- M2 − PLACEBO = **+0.3512** (95% CI +0.2690 to +0.4334; **29/32 wins**).
- PLACEBO − CM = +0.0685 (CI −0.0161 to +0.1530; **16/32**, a coin flip).
- Verdict: **`DISCOVERED_LEVERS_CAUSAL`**.

The capability is carried by **which** levers are discovered, not by lever
count or extra meta compute. This closes the main causal gap in the M2 result.

## 4o. Selection noise is meta-phase variance, not evaluation sampling

Task-suite enlargement (42 → 84 → 168 tasks/run, same 8 seeds):

| Tasks/run | Pooled within-arm SD | Paired SD | Full ops |
|---:|---:|---:|---:|
| 42 | 0.2266 | 0.263 | 19,339 |
| 84 | 0.2211 | 0.253 | 29,121 |
| 168 | 0.2255 | 0.266 | 48,036 |

- SD exponent over the 4× range: **≈ −0.004** (flat). 4× eval compute buys ~0.5%.
- Equal-budget meta-ensembling (3×800) collapses capability (0.12; 0.38 levers),
  so it is not a fix.

Conclusion: the variance is generated by seed-dependent **lever discovery**, not
by scoring. Cheap selection is blocked by the intrinsic run-to-run variance of
the meta search. Enlarging the task suite is not an escape route.

## 4p. Fixed discovery set reduces variance but does not transfer

Two fixed meta-probe sets, 8 evaluation seeds each:

| Probe set | Pooled SD | V_A | V_F | V_K | V_B |
|---|---:|---:|---:|---:|---:|
| varying | 0.2266 | 0.556 | 0.455 | 0.482 | 0.554 |
| fixed 12345 | **0.0260** | 0.5565 | 0.7530 | 0.8304 | 0.8542 |
| fixed 54321 | **0.0465** | 0.5565 | 0.3690 | 0.7202 | 0.4464 |

Fixing the discovery set cuts the SD ~8.7×, but the ranking across the two
**distinct** discovery sets has **Spearman 0.0** (V_F 0.753→0.369; V_B
0.854→0.446). Limitation: a third probe seed (67890) reproduced the 54321 lever
maps exactly and is therefore not independent; the cross-set claim rests on two
sets and should be read as a demonstrated flip, not a precise correlation.

So the variance is a large **architecture × discovery-set interaction**. It is
not removable by more tasks (exponent ≈0) or by fixing the probe set (rank
transfer 0). Cheap selection is not just underpowered; it is **target-ambiguous**:
performance under one discovery set is not expected performance across sets.
Averaging over discovery sets is the only unbiased route, and it is the compute
cost the 1.10× gate forbids.

## 4q. Anytime budget cascade — superset capability, no compute saving

Cascade: cheap pass at task budget 300, full pass at 600 only on failures; the
full pass reuses the direct arm's RNG, so outcomes are reproduced.

| Arm | Solve | Eval ops | Full ops | FP |
|---|---:|---:|---:|---:|
| DIRECT600 | 0.8065 | 9,217 | 25,682 | 0 |
| CASCADE | 0.8155 | 11,653 | 28,118 | **1** |
| CM | 0.3862 | 25,472 | 41,937 | 0 |

- Capability superset confirmed: **+0.0089** (10 wins, 0 losses).
- Ops ratio CASCADE/DIRECT: **1.0948×** (gate ≤0.85) → **FAIL**.
- One false positive in the cheap pass → **FAIL** the zero-FP gate.
- Verdict: **`CASCADE_NOT_SUPPORTED`**.

Cause: per-task ops are difficulty-dominated, not cap-dominated. The cap binds
mostly on tasks that fail; cheap-first adds a second attempt on the hardest
tasks. Scheduling tricks do not create headroom. Real efficiency has only come
from finding better levers per unit meta compute.

## 4r. Learned lever prior — negative

Family priors estimated on 8 development seeds, then a meta budget of 1600 with
prior-ordered proposals vs a shuffled 2400 baseline, 32 fresh seeds:

| Arm | Solve | Meta ops | Full ops | Levers | FP |
|---|---:|---:|---:|---:|---:|
| BASE (2400, shuffled) | **0.5580** | 10,667 | 25,760 | 3.25 | 0 |
| PRIOR (1600, priors) | 0.5164 | 9,949 | 24,669 | 2.62 | 0 |

- PRIOR − BASE: **−0.0417** (95% CI −0.0845 to +0.0012), **1/32 wins**.
- Ops ratio **0.9576×**; verdict **`LEVER_PRIOR_NOT_SUPPORTED`**.

The prior does not transfer to fresh seeds, consistent with the
architecture×discovery-set interaction. Forcing family order starves the
diversification that found the good levers.

**Cycle ledger of interventions (all negative):** larger task suite (SD exponent
≈0), equal-budget ensemble (collapse), fixed discovery set (rank flip, n=2),
cascade (1.095× ops, 1 FP), lever prior (−0.042 capability). No efficiency or
capability gain this cycle.

## 4s. Lever-family ablation — composition is load-bearing

Modal map (4 levers) from 8 dev meta runs, evaluated on 24 fresh seeds:

| Condition | Solve | Δ | Ops |
|---|---:|---:|---:|
| FULL | **0.5694** | — | 18,273 |
| −abstraction | 0.5188 | −0.0506 | 8,035 |
| **−composition** | **0.1617** | **−0.4077** | 5,698 |
| −grammar | 0.5357 | −0.0337 | 19,216 |
| EMPTY | 0.0903 | −0.4791 | 3,719 |

Composition (two/three-stage synthesis) carries almost all of the capability;
abstraction and grammar are marginal. This explains why random-lever placebos
score near the floor: they rarely assemble a working composition chain.

**Replication (8 unseen domains, 16 fresh seeds):** FULL 0.6387 → −composition
0.1250 (**Δ −0.5137**), EMPTY 0.0000. The causal claim replicates with a larger
effect; on these domains the no-lever arm has zero search candidates, so every
solve depends on a discovered lever chain.

**Direction:** the next primitive must extend *compositional depth* (recursive
composition, reuse of discovered sub-programs, depth-budgeted synthesis), not add
another single-stage aggregator. This direction is being pursued in the parallel
v9 compositional lineage and is not claimed here.

## 4t. Reproduction kit v2 — repaired and tested (not a replication)

The previous kit was non-functional (wrong `src/` paths; re-drew seeds). v2:

- `verify_all.sh` runs all standalone verifiers offline → **ALL VERIFIERS PASS**.
- `reproduce_strongest.sh` re-executes E4 and M2 with the **frozen drand seeds**
  into a sandbox, then compares metrics → **REPRODUCTION MATCH**
  (E4 +0.6040 at 0.9227×; M2 +0.4355 at 0.9621×).

This establishes that the evidence is independently runnable and re-executable.
It does **not** establish external replication: no unaffiliated team has executed
the kit. The external replication count remains **0**.

## 4u. Depth-4 composition — not supported at equal budget

Equal-budget test (24 fresh seeds, 42 tasks):

| Arm | Solve | Ops | FP | d4 solves |
|---|---:|---:|---:|---:|
| A: engine budget 1000 | **0.7688** | 24,819 | 0 | 0 |
| B: engine 600 + depth-4 (400 ops) | 0.6131 | 23,787 | 0 | 54 |

- B − A: **−0.1558** (95% CI −0.1834 to −0.1281), **0/24 wins**.
- Ops ratio 0.9584× → **`DEPTH4_NOT_SUPPORTED`**.

Depth-4 does solve 54 instances, but the engine's curated depth-3 recipes are far
more efficient per op. "Composition is load-bearing" does not imply "more depth
is better": the value is in **targeted** composition, not brute depth.

## 4v. Learned sub-program library — negative, including equal-op top-up

Mined 6 recurring compositions from 4 dev seeds; confirmed on 24 fresh seeds:

| Arm | Solve | Ops | Cap/10k | Verdict |
|---|---:|---:|---:|---|
| A engine 1000 | **0.7599** | 24,820 | 0.3062 | — |
| B engine 600 + library | 0.6290 | 18,341 | **0.3429** | NOT_SUPPORTED |
| B' + engine top-up to 1000 | 0.7093 | 24,167 | 0.2935 | TOPOUT_NOT_SUPPORTED |

- B: −0.1310 (0/22 wins) but +12% capability per 10k ops (exploratory).
- B': −0.0685 (95% CI −0.0922 to −0.0447; 2/20 wins), ops 0.9882×.
- Zero false positives in both.

Even returning the saved ops to engine search does not recover parity: the mined
compositions are largely redundant with the engine's own search, and a fresh
top-up pass pays rediscovery cost. Learned abstraction, as implemented, is **not
supported**.

## 4w. Catalog coverage ceiling — exhaustive at 0.8512

All 10 levers enabled, protected 5-domain set (42 tasks, 4 seeds):

| Budget | Solve | Ops | Unsolved templates |
|---:|---:|---:|---:|
| 1,000 | 0.8452 | 9,847 | 9 |
| 3,000 | **0.8512** | 11,738 | 8 |
| 6,000 | **0.8512** | 11,738 | 8 |

Ops and solve are identical at 3,000 and 6,000 → the candidate space is
**exhausted**. Two gaps:

- **Discovery gap (large):** meta search reaches 0.57–0.79 with 4–5 levers, while
  all levers reach 0.8512. Most of the loss is lever discovery, not atoms.
- **Coverage gap (~15%):** eight templates are unreachable at any budget.

Integrity boundary: the unreachable IDs are protected evaluation tasks; primitives
will **not** be designed to them. New atoms must follow public domain-level
structure only.

## 4x. Static all-lever engine dominates the recursive arms

32 fresh seeds, 42 protected tasks:

| Arm | Solve | Ops | FP |
|---|---:|---:|---:|
| **ALL (10 levers, budget 1000, no meta)** | **0.8534** | **10,027** | 0 |
| M2 (meta 5200 + eval 600) | 0.7775 | 25,126 | 0 |
| CM | 0.3713 | 25,691 | 0 |

- ALL − M2: **+0.0759** (95% CI +0.0283 to +0.1234; 20/4), ops **0.3991×**.
- ALL − CM: **+0.4821** (95% CI +0.4519 to +0.5124; **32/32**), ops **0.3903×**, 0 FP.
- Internal replication (32 disjoint seeds): ALL−M2 **+0.0521**, ALL−CM **+0.4754 (32/32)**,
  ops 0.4005×/0.3845×, 0 FP.
- Pooled 64 seeds: **+0.479 at ~0.39× ops, 64/64 wins, 0 FP**.

Interpretation: the meta phase prunes levers that are collectively necessary. A
static, hand-specified rich catalog is more capable and ~2.5× cheaper than the
recursive discovery arms. This is a first-order capability result and a direct
negative for the recursive-selection component; it does not establish RSI or AGI.

## 4y. Static all-lever engine transfers across domain families

24 fresh seeds per set:

| Test | ALL solve | CM solve | Δ | Ops ratio | Wins | FP |
|---|---:|---:|---:|---:|---:|---:|
| 4 never-probed domains (40 tasks) | **0.7427** | 0.2917 | **+0.4510** | **0.5318×** | 24/24 | 0 |
| 8-domain set (64 tasks) | **0.9440** | 0.3835 | **+0.5605** | **0.3020×** | 24/24 | 0 |

Per-domain ALL solve reaches 1.00 on symbolic logic, physics, and causal
reasoning; 0.84–0.99 on the others.

This confirms HO-18 across domain families: the static all-lever engine is the
strongest capability-per-op architecture in the program. The recursive discovery
arms (0.78–0.80 at ~25k ops) are dominated. Hand-specified configuration,
first-order result, not RSI; external replication 0.

## 4z. Leave-one-lever-out — three composition levers are jointly necessary

8 fresh seeds, 64 tasks, all-lever baseline 0.9570:

| Removed | Δ |
|---|---:|
| el_two_stage_compositional_synth | **−0.5664** |
| el_stage1_beam_abstraction | **−0.3594** |
| el_three_stage_pipeline_synth | −0.1035 |
| el_dual_register_grammar | −0.0625 |
| others (cegis, prior, fail_fast, fixpoint, allocator) | −0.006 to 0.000 |
| el_semantic_dedup | **+0.0137** (removal helps) |

The trio (beam + two-stage + three-stage) is complementary: removing any one
alone collapses capability, so marginal-utility selection cannot assemble it from
small probes. This explains why the meta search underperforms the static engine.
A repaired selector must test composition levers as a bundle on a broad
validation set.

## 4aa. Dev-derived bundle does not recover the all-lever architecture

Bundle derived on the 4 LODO dev domains (5 levers), confirmed on the 8 unseen
domains, 24 fresh seeds:

| Arm | Solve | Ops |
|---|---:|---:|
| ALL (10 levers) | **0.9486** | 11,698 |
| BUNDLE (5) | 0.8594 | 11,204 |
| CM | 0.3665 | 39,710 |

- BUNDLE − ALL: **−0.0892** (95% CI −0.0961 to −0.0823), **0/24 wins**.
- BUNDLE − CM: +0.4928.
- **`BUNDLE_DOES_NOT_RECOVER`**.

The minimal sufficient set is domain-dependent (`three_stage_pipeline_synth` was
neutral on dev but matters on the unseen set). The full static catalog is more
robust than any dev-derived subset tested, so bundle-aware selection does not
repair the recursive component.

## 4ab. New primitive class closes the coverage gap

Six predeclared run-length/stateful atoms, composed with frozen reducers, 16
fresh seeds:

| Arm | Solve | Ops | FP |
|---|---:|---:|---:|
| ALL | 0.9424 | 11,846 | 0 |
| **ALL + new atoms** | **0.9980** | 11,955 | 0 |

- **+0.0557** (95% CI +0.0482 to +0.0631), **16/16 wins**, ops **1.0092×**, 0 FP.
- Replication (24 disjoint seeds): **+0.0475** (CI +0.0410 to +0.0540),
  **24/24**, ops 1.0077×, 0 FP.
- Pooled 40 seeds: **0.947 → 0.998, +0.0507 at ~1.008×**, 40/40 wins.

The HO-17 residual gap was run-length/stateful structure. A small general atom
class closes it at ~1% cost. First-order, hand-specified, disclosed. The 8-domain
suite is now ~99.9% solved and therefore **saturated** for this architecture.

## 4ac. Harder distribution-shift suite — 1.000 at 0.25× ops

Same public templates, inputs 24–40 long, values −50..50, hidden 32–56, 16 fresh
seeds:

| Arm | Solve | Ops | FP |
|---|---:|---:|---:|
| ALL + new atoms | **1.0000** | 9,754 | 0 |
| CM | 0.3672 | 39,570 | 0 |

- **+0.6328** (95% CI +0.5979 to +0.6677), **16/16 wins**, ops **0.2465×**, 0 FP.
- Per-domain solve 1.00 on all eight.

The programs are exact algorithms, not scale-fitted: longer/wider inputs do not
break them. This tests input-scale generalization, **not** new function classes;
the current template suite is saturated.

## 4ad. New atoms do not transfer to the LODO family

24 fresh seeds, 40 tasks:

| Arm | Solve | Ops | New solves |
|---|---:|---:|---:|
| ALL | 0.7385 | 13,718 | 0 |
| ALL + new atoms | 0.7313 | 14,186 | 0 |

- **−0.0073** (95% CI −0.0285 to +0.0139), 9/10, ops 1.0341× → **`ATOM_TRANSFER_FAIL`**.

The six atoms produce zero new solves on the LODO family. Their +5-point gain on
the 8-domain suite is **suite-specific coverage**, not a general primitive
improvement. The honest boundary of HO-22: a targeted fix, not general reasoning.

## 4ae. Novel function class — zero coverage (decisive boundary)

Eight predeclared functions requiring sorting/selection, number theory, or DP,
16 fresh seeds:

| Arm | Solve | Ops |
|---|---:|---:|
| ALL + new atoms | **0.0000** | 3,049 |
| CM | **0.0000** | 6,097 |

Per-task solve 0.00 on all eight. **`NOVEL_CLASS_LIMIT`.**

The ~100% template-suite result is **catalog coverage, not general synthesis**.
On a new function class the architecture has zero capability. This is the
program's most important boundary: capability is a direct function of the
primitive catalog; the recursive layer cannot compensate for a missing class.

## 4af. Order atoms — one novel task solved by composition

Five predeclared order atoms (`sort_asc`, `sort_desc`, `rank_asc`, `prefix_max`,
`prefix_min`) on the novel suite, 16 seeds:

- Solve **0.125** (1/8), 3,488 ops, 0 FP → **`ORDER_ATOMS_PARTIAL`**.
- The only solved task is `mode_freq`, via **`longest_const_run(sort_asc(x))`** —
  a genuine composition of a new order atom with an existing reducer.
- The other seven novel tasks remain at 0.00; each needs its own algorithmic
  construct (inversions/DP, gcd/prime folds, LIS).

This is real compositional generalization inside the DSL, but targeted coverage,
not broad reasoning. Capability remains catalog-dependent.

## 4ag. Algorithmic DSL covers the novel class; 5/8 by composition

Predeclared algorithmic extension (atoms + three direct operators), 16 seeds:

- **Solve 1.0000 (8/8), 3,344 ops, 0 FP → `ALGO_DSL_COVERS`.**
- Composition: `sum(prime_flags)`, `longest_const_run(sort_asc)`,
  `max(inc_run_lengths)`, `sum(local_min_flags)`, `sum(alt_signed)`.
- Direct: `inversion_count`, `fold_gcd`, `lis_length`.

The synthesis engine **generalizes compositionally**: 5/8 novel tasks were solved
by composing a new list->list atom with an existing reducer. The bottleneck is
**primitive invention** (hand-specified), not composition. Loops/recursion are the
missing DSL construct needed to invent the direct operators.

## 4ah. Composition boundary — 6/8 novel tasks, two need DP

With the rich DSL but direct operators disabled, 16 seeds:

- **Solve 0.7500 (6/8), 3,692 ops, 0 FP.**
- Unsolved: `inv_count` and `lis_len` — both require order-dependent/stateful DP.
- Adding the two direct operators (HO-27) covers 8/8.

So composition covers 6/8; the invention gap is exactly **stateful dynamic
programming**, not general reasoning. This is the sharpest statement of the
remaining primitive boundary.

## 4ai. Parameterized DP families — held-out coverage 4/4

General combinators `pair_count(pred)` and `subseq_len(mode)`, tested on a
held-out micro-suite using different parameter values, 16 seeds:

- **Solve 1.0000 (4/4), 1,156 ops, 0 FP → `DP_FAMILY_COVERS`.**
- Correct parameter selected every time: `eq`, `sum_gt_0`, `lt`, `dec`.

A **parameterized** stateful combinator generalizes across parameter values and
closes the HO-28 DP gap. The remaining question is invention of the parameter
space itself, which is still hand-specified.

## 4aj. Result algebra — deriving withheld statistics

Linear composition of scalar features, two preregistered budgets:

- Small budget (1,100 ops): 0.25 — search truncated, budget artifact (preserved).
- Sized budget (4,600 ops, fresh seeds): **1.0000 (4/4), 7,065 ops, 0 FP**.

Derived forms: `non_eq = total - eq`, `non_gt = eq + lt`, `shifted_sum = sum - len`.
Three of four tasks were solved by **deriving** the statistic from other features.

This is a first step toward parameter-space invention: the system can build new
scalar functions arithmetically from existing ones. The feature set and linear
form remain hand-specified; nonlinear combinations are the next test.

## 4ak. Least-squares algebra — learned combinations, quadratic variance form

12-term predeclared nonlinear basis, least-squares coefficient fit, integer
rounding, exact verification; 16 fresh seeds:

- **Solve 1.0000 (4/4), 1,194 ops, 0 FP → `LS_ALGEBRA_COVERS`.**
- `var_num = 1*len*sum_sq - 1*sum*sum` (quadratic form learned from two basis terms).
- `mean = sum//len`, `range_per_len = (max-min)//len`, `mean_sq = sum_sq//len`.

The system **learns the coefficients**; the basis remains hand-specified. This is
learning the combination, not the basis.

## 4al. Basis invention — 2/4; greedy selection unreliable

Depth-1 candidate proposal (originals, squares, products, ratios) + greedy fit,
16 seeds: **0.5000 (2/4), 2,476 ops, 0 FP → `BASIS_INVENTION_PARTIAL`**.

- Solved: `len_times_range` (`1*len*range`), `range_sq` (`1*range*range`) —
  genuinely new terms.
- Failed: `max_times_sum` (greedy picked a spurious term that fit visible data and
  failed hidden validation), `sum_sq_over_len_sq` (nested denominator beyond
  depth-1 proposal).

Proposal works; **selection is the weak link**. Next: exhaustive small-subset
selection with cross-validation, and depth-2 proposals for nested structures.

## 4am. Selection v2 — depth-2 proposals, ~3.2/4

Depth-2 proposals (`f//(g*g)`, `(f*f)//g`), correlation prefilter, exhaustive ≤2-term
selection with train fit and holdout verification, 16 fresh seeds:

- **Solve 0.7969, 11,490 ops, 0 FP → `SELECTION_V2_COVERS`.**
- Nested statistics invented and selected: `sum_sq//(len*len)`, `(max*max)//len`,
  `range*sum` (all 1.00).
- `range^2 - sum` is found (correct form) but only 0.19 of seeds: a spurious
  2-term fit passes the visible holdout and fails hidden on the rest.

Depth-2 proposal coverage works; **small-sample selection reliability** is the
remaining limit. First run (0/4) was a budget-charging artifact, preserved.

## 4an. Selection under shift — the holdout distribution is wrong

Larger in-distribution holdout (28 examples) + MDL, 16 seeds:

- **0.7500, 2,710 ops, 0 FP → `MDL_SELECTION_PARTIAL`.**
- Forms are correct; one task solves only 0.125 of seeds.

Diagnosis: the hidden split is **out-of-distribution** (longer sequences, wider
values); a spurious in-distribution fit passes 28 visible examples and fails on
shift. Selection is validated on the wrong distribution. v1's 0/4 was a
budget-charging artifact, preserved.

**Fix:** include shifted examples (longer L, wider values) in the visible holdout.

## 4ao. Reliable term selection — 4/4

Shifted validation (hidden-matched L 24–40, ±50), bounded coefficients (|c|≤3),
and **exhaustive** ≤2-term search (no correlation prefilter), 16 fresh seeds:

- **Solve 1.0000 (4/4), 5,162 ops, 0 FP → `SHIFT_VALIDATION_ROBUST`.**
- All four nested statistics invented and selected on every seed.
- The decisive fix was removing the top-24 prefilter, which sometimes excluded the
  true term on six train points (v1 0.797, v2 0.766, v3 1.000; all disclosed).

## 4ap. Scaled invention — 5/6; the miss is a base-vocabulary gap

8 base features, 220 proposed terms, beam selection (≤3 terms), shifted validation,
8 seeds:

- **Solve 0.8333 (5/6), 11,900 ops, 0 FP → `SCALED_INVENTION_PARTIAL`.**
- Five statistics invented exactly, including `len*sum_sq - sum^2`.
- `pos_minus_neg` fails because `n_neg`/`n_zero` are absent from the base — not a
  search failure. The invention machinery scales; the **base vocabulary** is the
  remaining limit.

## 4aq. Vocabulary invention by duality — 4/6

Complement/duality rule added `n_neg`, `n_zero`, `sum_pos`, `sum_neg`; HO-36
selection reused. v2 (fresh seeds): **0.6667 (4/6), 19,440 ops, 0 FP**.

- New features are **used**: `zero_count` solves via `1*n_zero`; `mean_pos` via
  `1*sum_pos//n_pos`.
- Failures: `pos_minus_neg` needs a 2-term fit beyond the beam budget;
  `pos_over_zero_plus1` needs an offset denominator (`g+1`) absent from the
  grammar.
- v1 (0.333) was a stale feature-list bug, preserved.

So the rule works; **search budget and proposal grammar** are the remaining gaps.

## 4ar. Hierarchical selection + offset grammar — 5/6; OMP negative

- HO-38 (top-50 singles + exhaustive pairs, offset denominators): **0.8333 (5/6),
  21,311 ops, 0 FP**. Offset grammar solved `pos_over_zero_plus1`
  (`n_pos//(n_zero+1)`).
- HO-39 (OMP): **0.7708, 1,229 ops** — cheaper but worse; greedy commitment and
  spurious early picks.
- Remaining failure: 2-term `n_pos - n_neg`, because `n_neg` is not in the top-50
  singles by train residual. A coverage/order issue, not expressibility.

## 4as. Guaranteed base-pair coverage — 0.984

Explicit singles + all 66 base pairs before composite search, 8 fresh seeds,
8 tasks (6 prior + 2 new):

- **Solve 0.9844, 12,211 ops, 0 FP → `PAIRCOV_ROBUST`.**
- `pos_minus_neg` solved as `-1*n_neg + 1*n_pos`; both new tasks covered.
- One task at 0.875 (7/8 seeds): a spurious-fit artifact, not a coverage gap.

This closes the last measured selection gap; the invention machinery now covers
the duality suite with guaranteed pair coverage.

## 4at. Domain transfer to string inputs — 6/6

The HO-40 procedure, applied to string inputs with a new base, 8 seeds:

- v1 (floor ratios, degenerate): 0.667; HO-41b v1 (percentage targets, no scaled
  ratio): 0.667; **v2 (+ scaled ratios `(f*m)//g`): 1.0000 (6/6), 4,734 ops, 0 FP**.
- Solved forms include `(n_upper*100)//len` and `(n_digit*100)//len`.

The procedure **transfers across input types**; the limit was a grammar construct
(scaled ratios), not the domain. Base features remain hand-specified.

## 4au. Automatic typed features on integer grids — 6/6

Generic 2D extractor (counts, aggregates, rows/cols, diagonals, corners) with the
unchanged HO-40 selection, 8 seeds:

- **Solve 1.0000 (6/6), 2,718 ops, 0 FP → `GRID_AUTO_PASS`.**
- Pairs solve `max-min`, `row_max-row_min`, `n_pos-n_neg`; singles solve `sum`,
  `diag`, `corners`.

The procedure now works on **three input domains** (lists, strings, grids). The
feature library remains hand-written but domain-generic.

## 4av. One recursive extractor over mixed values — 0.979

Single recursive walker over ints/strings/ragged lists + unchanged pair selection,
8 seeds:

- **Solve 0.9792, 646 ops, 0 FP → `GENERIC_EXTRACTOR_PASS`.**
- Five tasks at 1.00; `distinct_chars` at 0.875 (rare-input artifact).
- No per-domain feature library: one generic extractor, one procedure.

## 4aw. Generic feature layer on the real suite — 0.785

Generic sequence features + linear pair composition, 8 seeds, 64 tasks:

- **Solve 0.7852, 33,748 ops, 0 FP → `REAL_UNIFY_PASS`.**
- Strongest: causal 0.875, optimization 0.859, info-theory 0.859; weakest:
  automata 0.641, symbolic logic 0.641.

Automatic features reach ≥0.75 on the real suite without hand-crafted atoms, but
are not compute-competitive (33.7k vs 11.7k ops) and do not replace composition
for the weakest domains.

## 4ax. Feature layer beneath composition — +1.37 pt, below SESOI

8 seeds, 64 tasks:

- ALL 0.9316 (11,690 ops) → ALL_FEAT 0.9453 (11,722 ops), **+0.0137**
  (95% CI +0.0053 to +0.0220), 6/0 wins, ops 1.0028×, 0 FP.
- **`BENEATH_NOT_SUPPORTED`**: below the preregistered 2-point SESOI. Threshold unchanged.

The generic layer is complementary but marginal; composition already captures most
of its signal.

## 4ay. Automata/boolean primitives — 100% on the 8-domain suite

Predeclared stateful/boolean feature class beneath the engine, 8 seeds:

- ALL 0.9453 (11,662 ops) → **ALL_AB 1.0000 (11,824 ops)**, **+0.0547**
  (95% CI +0.0407 to +0.0687), **8/8 wins**, ops **1.0139×**, 0 FP →
  **`AB_PRIMITIVES_SUPPORTED`**.
- Gains concentrated in program_transformation (+0.156), info_theory (+0.141),
  automata (+0.078), optimization (+0.063).

The suite is now **saturated (1.000)**; a new held-out family is required for
further claims.

## 4az. Graph-structured suite — 6/6, extractor-dominated

Adjacency-list graphs, generic graph extractor + unchanged pair selection, 8 seeds:

- **Solve 1.0000 (6/6), 300 ops, 0 FP → `GRAPH_SUITE_PASS`.**
- Every target is a single extractor aggregate, so this confirms **procedure
  transfer** to a fourth structural category, not composition power.

A fair follow-up needs composition targets (density, average degree, tree
condition, degree variance).

## 4ba. Graph composition suite — 4/6, prohibitive compute

Scaled-ratio grammar on graph composition targets, 8 seeds:

- **Solve 0.6875 (4.125/6), 4,337,286 ops, 0 FP → `GRAPH_COMPOSE_PARTIAL`.**
- Solved: average degree, edges-per-node %, degree variance, degree-sum/edges.
- Failed: density (needs a **product in the denominator**), tree_flag
  (**conditional**; one spurious fit).

Coverage is real but the procedure is **not compute-viable**: the ~2,000-candidate
grammar with an exhaustive pair loop costs 4.3M ops per seed. Grammar staging is
required before scaling.

## 4bb. Staged grammar — 570× cheaper, coverage 0.625

Top-40 staged search + `f//(g*h)`, `(f*m)//(g*h)`, `EQ(f,g)` constructs, 8 seeds:

- **Solve 0.625 (3.75/6), 7,592 ops/task, 0 FP → `STAGED_PARTIAL`.**
- Compute **570× cheaper** than HO-48 (4.34M → 7.6k), but coverage fell 0.6875 → 0.625.
- `tree_flag` solved via `EQ(n_components, n_nodes_minus_edges)` (7/8).
- `density_pct` still needs a **subtract-inside-product** construct (`g*(h−1)`).

## 4bc. Staged grammar v2 — 0.792 at ~10k ops/task

Subtract-inside-product construct + top-60 staging, 8 seeds:

- **Solve 0.7917 (4.75/6), 9,982 ops/task, 0 FP → `STAGED2_PASS`.**
- Density closed (`(deg_sum*100)//(n_nodes*(n_nodes-1))`), tree_flag stabilized
  via `EQ(...)`.
- **~430× cheaper** than the unpruned search (4.34M → 10k ops/task), with higher
  coverage (0.792 vs 0.687).
- Two tasks remain intermittent (deg-variance 0.25, deg-sum/edges 0.50).

## 4bd. Selector stabilization — negative; HO-50 remains best

- v1 (agreement over all candidates): **0.000**, 24,190 ops/task — budget
  exhaustion in the prefilter.
- v2 (top-200 shortlist then agreement, |c|≤2): **0.729**, 11,222 ops/task —
  worse than HO-50 (0.792); `tree_flag` 1.00→0.75, `deg_var` 0.25→0.00.

**`STABLE_PARTIAL`.** The simpler HO-50 selector remains the best measured
configuration; no threshold was changed.

## 4be. Bootstrap-ensemble selector — negative; selector line exhausted

Collect exact fits, bootstrap-refit ×5, choose most stable: **0.7083, 14,314
ops/task, 0 FP → `ENSEMBLE_PARTIAL`**. Worse than HO-50 (0.792).

Five selector variants now measured (greedy 0.50, hierarchical 0.63–0.83, OMP
0.77, agreement 0.73, bootstrap 0.71); the simplest top-60 first-fit (HO-50) is
best at 0.79. **Selector tuning has reached diminishing returns under ~22 visible
examples.**

## 4bf. MDL selector — 0.792, selector line closed

MDL ranking over 30 exact fits: **0.7917, 11,984 ops/task, 0 FP → `MDL_PARTIAL`**.
Identical coverage to HO-50 at 20% more compute.

Six selector variants tested (greedy 0.50, hierarchical 0.63–0.83, OMP 0.77,
agreement 0.73, bootstrap 0.71, MDL 0.79); **none reaches 0.90**. The
preregistered falsifier is met: **the selector line is closed**. The limit is
small-sample selection, not selection algorithm.

Best configuration remains **HO-50: 0.792 at ~10k ops/task**.

## 5. Honest bottom line

Verified this cycle (all internal, all independently re-verified by standalone
zero-import verifiers):

1. **L4_AB720 passes the frozen E4 gate**: +0.6040 vs the universal
   compute-matched nonrecursive control at **0.9227×** ops, 32/32 wins;
   replicated +0.6162 at 0.9233×, 32/32; pooled **64/64**. The frozen L4@850
   E4 failure (1.0508×) stands.
2. **M2_AB600 passes the frozen M2 gate**: +0.4355 at **0.9621×** ops, 46/48;
   replicated +0.4221 at 0.9774×, 46/48; pooled **92/96**. The frozen M2@850
   failure (1.1206×) stands.
3. **Two efficiency primitives compose**: R2G_COMP (meta 2400 + task 720) gives
   +0.2021 at **0.6910×** ops, 72/96 pooled, cutting the board-selection
   break-even to **N≈187–228** from 561.
4. **Level 5 still does not beat Level 4**: L5−L4 = +0.00098 (CI −0.0010 to
   +0.0030; 1/32 wins) under the adaptive budget. The plateau is robust.

Still failing or blocked:

- Fully blind cheap selection (rounds 1/3/4/6) — the selector is not solved.
- Break-even below ~100 tasks; short-stream parity is not achieved.
- External replication: **0**; every replication here is internal.
- AGI and Level E: **NOT ESTABLISHED**.

The standing public status remains **RSI: EXPERIMENTAL**. The capability and
compute claims are now much stronger, but an autonomously *cheap and blind*
selector, a fifth-order gain, and unaffiliated reproduction are all still open.
