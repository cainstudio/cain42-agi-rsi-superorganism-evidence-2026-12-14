# RSI-OOS-2 — a solve-time gate makes amortised primitives a conditional win, and unlocks depth-4

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-OOS-2` · **Prereg SHA-256:** `c7196586…` (RFC-3161 frozen after dev, before held seeds)
**Verdict:** **`CONDITIONAL_LIBRARY_SUPPORTED`** — G1, G2, H1–H6 all pass
**External replications: 0 · Model calls: 0**

## 1. Why this study

OOS-1 showed that a vocabulary compressed from solved tasks makes fresh same-motif tasks
**7.5× cheaper** (0.134× ops), but used unconditionally it is a **net cost**: 1.61× base on an
unseen motif, 1.41× on binary tasks, 1.24× overall. The concurrent PRIM-8 independently found
the same pattern for a learned fitter order (0.135× same-family, 1.018× transfer). The question
that pattern forces is: **can the system decide at solve time whether its amortised knowledge
applies?**

## 2. Mechanism — propose-and-validate gate

Before choosing a search space, the gate asks whether any library-containing candidate
`A(L(x))` or `A(u(L(x)))` matches **3 disjoint training examples (proposal)** and then
**6 further disjoint examples (validation)**. Cost ≈1.5k primitive applications, independent
of the main search. If it engages, the library space is searched; otherwise the base space.

This is a small library-restricted synthesis used as a search prior — **not** a domain-general
applicability classifier. That distinction matters for scope.

Held tasks also include **depth-4 targets** `A(u(motif(x)))`, which base search (chains of
length ≤2) cannot express. With the library, the same target is a 2-chain over the expanded
alphabet. Depth-4 targets were filtered at construction so base search cannot match their
visible examples; base's 0.0 depth-4 solve is therefore a **manipulation check**, verified by
re-running base search on a sample.

Arms: `BASE`, `UNCOND`, `GATE`, `RAND_GATE` (same decision cost, engages at the measured gate
rate at random). 16 fresh drand seeds × 8 tasks = **128 tasks**.

## 3. Result

| arm | accepted solve | hidden-correct | mean ops | vs BASE |
|---|---:|---:|---:|---:|
| BASE | 0.750 | 0.742 | 46,110 | 1.000× |
| UNCOND | 1.000 | 0.992 | 31,062 | 0.674× |
| **GATE** | **1.000** | **0.992** | **23,780** | **0.516×** |
| RAND_GATE | 0.922 | 0.906 | 36,112 | 0.783× |

*"Accepted" = matched train+val; "hidden-correct" = accepted and hidden-exact, over all
tasks. Five of 470 accepted solutions failed hidden examples (FP 1.06%).*

| subset | GATE | BASE | ratio |
|---|---:|---:|---:|
| represented (M1–M3, D4M1, D4M2) | **5,500** | 42,494 | **0.129×** |
| unrepresented (M4, bin) | 54,248 | 52,137 | **1.040×** |
| depth-4 (D4M1, D4M2) | **11,371** (solve 1.00) | 93,254 (solve 0.00) | — |

Gate behaviour: **80/80** represented tasks engaged; **47/48** unrepresented tasks
disengaged (one binary false positive).

* **G1 ✅** represented engagement 1.000 ≥ 0.90.
* **G2 ✅** unrepresented disengagement 0.979 ≥ 0.80.
* **H1 ✅** GATE depth-4 solve 1.000 ≥ 0.90; BASE 0.000 (constructed, see §2).
* **H2 ✅** represented 5,500 ≤ 0.60 × 42,494 = 25,496 → **0.129×**.
* **H3 ✅** unrepresented 54,248 ≤ 1.10 × 52,137 = 57,351 → **1.040×**.
* **H4 ✅** overall 23,780 ≤ 0.85 × 46,110 = 39,194 → **0.516×**; GATE solve ≥ BASE.
* **H5 ✅** GATE 23,780 < RAND_GATE 36,112: the gate's *decisions* matter, not just its rate.
* **H6 ✅** FP 5/470 = 1.06% ≤ 2%.
* **Verdict: `CONDITIONAL_LIBRARY_SUPPORTED`.**

## 4. What the data establish

1. **A solve-time gate converts amortisation from a net cost into a net win.** GATE dominates
   BASE on both solve (1.000 vs 0.750) and cost (0.516×) on this mix, and dominates UNCOND
   (31,062 → 23,780) and RAND_GATE (36,112 → 23,780).
2. **The saving survives gating.** Represented tasks are 0.129× base, close to OOS-1's
   ungated 0.134×, while the unrepresented tax falls from 1.61× to 1.04×.
3. **The library is a capability expansion, not only a speedup.** Depth-4 targets, beyond the
   base grammar by construction, are solved 32/32 with the library and 0/32 without.
4. **Gate accuracy is causal.** Random engagement at the same rate solves only 0.922 and
   costs 1.52× GATE.

## 5. Honest bounds

* **The depth-4 advantage is constructed.** Targets were filtered so base cannot match them;
  the claim is that the library *makes them reachable*, not that base would fail on a natural
  distribution.
* **The gate is a mini-search, not a learned predictor.** It checks the same grammar shapes
  the library search uses. It is therefore a search prior with a known blind spot: a motif
  used in a form the gate does not probe (e.g., inside a binary expression) would be missed.
* **Unrepresented work still pays ~4%** for the gate probes, and one binary task engaged
  spuriously. Both are charged.
* **One host, constructed families, 16 seeds. External replications: 0.**

## 6. Verification and compute

`verify_oos2_offline.py` (zero CAIN imports) re-implements the DSL and the gate and:
* checks prereg hash, status, external count, code hashes;
* re-checks the depth-1 exclusion on all **128** tasks;
* rebuilds every gate decision and compares to the run;
* **replays all 470 accepted solutions** against train/test, and checks each hidden-outcome
  flag (5 wrong, exactly as recorded);
* re-runs base search on a depth-4 sample, confirming base cannot express it;
* recomputes aggregates, contrasts, flags and verdict.

`VERIFY_LOG.txt`: **OOS2 VERIFIED**.

Compute: **17,544,222** charged primitive applications (BASE 5.90M, UNCOND 3.98M,
GATE 3.04M, RAND_GATE 4.62M) plus 36 dev tasks for library learning. 0 model calls.

## 7. Gate status

* **D (composition-preserving selection): PASS/PARTIAL** — first solve-time gate that keeps a
  learned primitive's benefit while bounding its tax; the gate is a search prior, not a
  general classifier.
* **E (superior selection): PARTIAL/POSITIVE** — GATE dominates BASE, UNCOND and RAND_GATE on
  this constructed mix; unrepresented tasks still pay ~4%.
* **G (capability per compute): PASS/POSITIVE (bounded)** — 0.129× represented, 1.040×
  unrepresented, 0.516× overall.
* **I (third-order): FAIL/PARTIAL** — unchanged. **O (external): FAIL (0).**

## 8. Exact next objective — OOS-3

1. **Learn the gate instead of hand-specifying it**: cheap probe features (length change,
  output-range statistics, signature distance to each library primitive) → applicability
  prediction trained on dev tasks, tested on **ambiguous partially-matching tasks** where the
  current gate is expected to err.
2. **Cross-domain library transfer**: learn the vocabulary on sequence tasks and test it on
  graph tasks (and the reverse), with the gate deciding applicability; preregister the
  prediction that the gate will correctly disengage and that forced transfer will not help.
3. Package OOS-1/OOS-2 as a self-contained reproduction kit; external count stays 0.

## 9. Evidence

`OOS2_PREREGISTRATION.json/.tsq/.tsr` · `OOS2_RESULTS.json` (512 raw rows, gate map) ·
`OOS2_TASKS.json` (128 tasks, deterministically regenerated; no search) ·
`verify_oos2_offline.py` + `VERIFY_LOG.txt` · code
`cain/meta_evo_v10/oos2_conditional_library.py`.
