# RSI-OOS-3 — two learned libraries compose zero-shot, and a gate selects the right subset

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Study:** `RSI-OOS-3` · **Prereg SHA-256:** `3b2ed92c…` (RFC-3161 frozen after dev, before held seeds)
**Verdict:** **`COMPOSITIONAL_LIBRARY_SUPPORTED`** — C1–C7 all pass
**External replications: 0 · Model calls: 0**

> **Attempt 1 (preserved, not counted):** the first execution produced aggregates but its
> held set was not reproducible — the unseen motif was identically depth-1, so construction
> retried ~1,000 times until a swallowed `RecursionError` admitted an invalid task, making the
> set depend on stack depth. No attempt-1 result is used. The construction was fixed (new U
> motif, 30-retry cap, role in the task id, the run dumps its own task table) and the study was
> re-executed under a new prereg with fresh drand seeds. See
> `ATTEMPT1_UNVERIFIED/README.md`.

## 1. Question

MULTIPRIM-1/XCOMP-1 showed two primitives can coexist and be **routed**; each task needed one.
OOS-1/OOS-2 learned one library and reached depth-4 as *library + one base unary*. The open
question is whether learned abstractions are **composable**: can primitives learned from two
disjoint families be chained zero-shot into a program that requires both, and can a gate pick
the right subset without paying for the union?

## 2. Design

Two disjoint development families, each library learned only from its own solved dev tasks:

* **A:** `A1 = win3_sum∘diff1`, `A2 = square∘prefix_sum`
* **B:** `B1 = mod3∘prefix_sum`, `B2 = diff1∘square`
* **U (unseen):** `diff1∘sort_asc`

Held roles per seed (8): A1, A2 (need A), B1, B2 (need B), **AB1 = B1(A1(x))**, **AB2 =
B2(A2(x))** (need both), U, binary. AB targets are filtered at construction so base search
(chains ≤2) cannot express them.

**Gate:** propose (3 examples) + validate (6) over candidates `A(L(x))`, `A(u(L(x)))` and
`A(L2(L1(x)))`; it returns the **minimal library subset** used by the first matching candidate.

Arms: `BASE`, `LIB_A`, `LIB_B`, `LIB_AB` (union, always), `GATE`, `RAND_SUBSET` (same gate
cost, random subset of the same size). 16 fresh drand seeds, 128 tasks.

## 3. Result

| arm | solve | mean ops | vs BASE |
|---|---:|---:|---:|
| BASE | 0.750 | 43,152 | 1.000× |
| LIB_A | 0.750 | 50,470 | 1.170× |
| LIB_B | 0.750 | 46,603 | 1.080× |
| LIB_AB | 1.000 | 23,771 | 0.551× |
| **GATE** | **1.000** | **17,459** | **0.405×** |
| RAND_SUBSET | 0.789 | 45,748 | 1.060× |

Composition (AB) subset:

| arm | AB solve | AB ops |
|---|---:|---:|
| **LIB_AB (both libraries)** | **1.000** | 24,166 |
| LIB_A (A only) | 0.000 | 114,646 |
| LIB_B (B only) | 0.000 | 114,646 |
| BASE | 0.000 | 93,254 |
| **GATE** | **1.000** | **20,462** |
| RAND_SUBSET | 0.156 | — |

* **C1 ✅** zero-shot composition: union 32/32; A-only 0/32; B-only 0/32; base 0/32.
* **C2 ✅** GATE AB 1.000 and GATE overall 17,459 < LIB_AB 23,771 (**0.734×**).
* **C3 ✅** A-only 1,364 ≤ 0.60 × 13,617 (**0.100×**); B-only 3,294 ≤ 0.60 × 23,095
  (**0.143×**).
* **C4 ✅** unrepresented 44,716 ≤ 1.10 × 42,643 (**1.049×**).
* **C5 ✅** overall 17,459 ≤ 0.85 × 43,152 (**0.405×**); solve 1.000 ≥ 0.750.
* **C6 ✅** GATE 17,459 < RAND_SUBSET 45,748.
* **C7 ✅** 0/645 accepted solutions hidden-wrong.
* **Verdict: `COMPOSITIONAL_LIBRARY_SUPPORTED`.**

## 4. What the data establish

1. **Learned abstractions compose zero-shot.** Two libraries, learned from disjoint families
   and never seen together, express `B(A(x))` 32/32; neither library alone solves any of those
   tasks, and base cannot express them.
2. **Subset selection is real and causal.** The gate picks `{A}`, `{B}`, `{A,B}` or `{}` per
   task, solves every task, and costs 0.405× base. Random subsets of the same sizes solve only
   15.6% of AB tasks and cost 2.6× GATE.
3. **Single libraries are a tax outside their family.** LIB_A/LIB_B are 1.17×/1.08× base
   overall because the expanded alphabet delays searches where the library does not apply —
   the OOS-1 pattern, now at the multi-library level.
4. **The gate beats the union** (0.734×) by not carrying both libraries where one (or none)
   applies.

## 5. Honest bounds

* **The AB targets are constructed** to be beyond base search; "base fails" is a manipulation
  check, not a discovery.
* **The gate is a restricted search** over three candidate shapes, not a learned applicability
  or composition policy. It knows the two-library structure in advance.
* **Unrepresented work still pays 1.049×** for the gate probes, with one seed-family close to
  the 1.10 bound.
* Two libraries, constructed motifs, one host, **external replications 0**.
* The aborted first attempt is disclosed above; it produced no counted evidence.

## 6. Verification and compute

`verify_oos3_offline.py` (zero CAIN imports) re-implements the DSL and the gate, checks the
prereg hash/status/external count/code hashes, re-checks the depth-1 exclusion on all 128
run-dumped tasks, rebuilds every gate decision, **replays all 645 accepted solutions** and
their hidden flags (0 wrong), re-runs base search on an AB sample, and recomputes aggregates,
contrasts, flags, verdict and the promotion rule: **OOS3 VERIFIED**.

Compute: **29,082,092** charged primitive applications (BASE 5.52M, LIB_A 6.46M, LIB_B 5.97M,
LIB_AB 3.04M, GATE 2.23M, RAND_SUBSET 5.86M) plus 24 dev tasks for the two libraries.
0 model calls.

## 7. Gate status

* **C (compositional discovery): PASS (bounded)** — first zero-shot composition of two
  independently learned primitive libraries.
* **D (composition-preserving selection): PASS/PARTIAL** — the gate selects the correct
  library subset; still a restricted search.
* **E (superior selection): PARTIAL/POSITIVE** — GATE dominates BASE, both singles, the union
  and random subsets on this constructed mix; 1.049× tax on unrepresented tasks.
* **G (capability per compute): PASS/POSITIVE (bounded)** — 0.405× overall, 0.100–0.143× on
  single-library tasks.
* **I (third-order): FAIL/PARTIAL** — unchanged. **O (external): FAIL (0).**

## 8. Exact next objective — OOS-4: primitives from primitives

The natural recursion is to **promote a discovered composition back into the library** and ask
whether the successor searches deeper for less:

1. After solving AB tasks, promote `B∘A` into the vocabulary as a new primitive `C`.
2. Test held tasks that require `C` (depth 5), `C` composed with a fresh unary, and `C` plus a
   fourth library — the gate must decide whether to use the composite or its parts.
3. Falsifiable prediction: with `C` promoted, depth-5 tasks become reachable at ≤0.60× the ops
   of the un-promoted union, and the promoted vocabulary does not degrade tasks that need only
   A or B (≤1.10×).
4. Keep external at 0; package OOS-1/2/3 together as a reproduction kit.

## 9. Evidence

`OOS3_PREREGISTRATION.json/.tsq/.tsr` · `OOS3_RESULTS.json` (768 raw rows, gate map) ·
`OOS3_TASKS.json` (written by the run) · `verify_oos3_offline.py` + `VERIFY_LOG.txt` ·
`ATTEMPT1_UNVERIFIED/` (aborted first execution, not counted) · code
`cain/meta_evo_v10/oos3_compositional_library.py`.
