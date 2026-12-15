# LEARNED SUB-PROGRAM LIBRARY — HIGHER CAPABILITY PER OP, LOWER ABSOLUTE CAPABILITY

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 1. Design

**Mine (dev seeds 8201–8204):** run the depth-4 search on development tasks and
record every composition that solved a task. Recurring triples:

| Composition | Solves |
|---|---:|
| `sum(pos_mask(abs_diff1(x)))` | 3 |
| `abs_max(nz_filter(diff1(x)))` | 2 |
| `sum(nz_filter(abs_diff1(x)))` | 2 |
| `abs_max(diff1(diff1(x)))` | 1 |
| `sign_changes(nz_filter(diff1(x)))` | 1 |
| `sum(pos_mask(diff1(x)))` | 1 |

The top 6 form the learned library.

**Confirm (24 fresh seeds, 42 protected tasks):**

- **A**: frozen engine alone, budget 1000.
- **B**: frozen engine, budget 600, then the 6 learned compositions × 11 reducers
  with the remaining ops.

## 2. Result

| Arm | Solve | Ops | Cap / 10k ops | FP | Library solves |
|---|---:|---:|---:|---:|---:|
| **A (engine 1000)** | **0.7599** | 24,820 | 0.3062 | 0 | 0 |
| B (engine 600 + library) | 0.6290 | 18,341 | **0.3429** | 0 | 67 |

- B − A: **−0.1310** (95% CI −0.1609 to −0.1010), **0 wins / 22 losses**.
- Ops ratio: **0.7390×**.
- **Verdict: `LEARNED_LIBRARY_NOT_SUPPORTED`** (fails the capability criterion).

## 3. The nuance that matters

The library is **12% more capable per 10k ops** (0.3429 vs 0.3062), and it solved
67 task-instances. But because it spends only 18.3k ops, it never uses the full
budget, so its **absolute** capability is lower than the engine's broad search at
1000 ops.

In other words: learned compositions are *efficient*, but the engine's wider
search finds more solutions in total. The library is a good way to spend a small
budget, not a replacement for search depth.

This is the first intervention in this line that improved capability per op
without a capability loss on its own spend; the failure is specifically against
the equal-budget absolute-capability criterion.

## 4. Equal-op top-up test — also negative

B' = engine 600 + learned library + engine top-up to 1000 total ops; A = engine
1000. 24 fresh seeds:

| Arm | Solve | Ops | FP |
|---|---:|---:|---:|
| A (engine 1000) | **0.7778** | 24,456 | 0 |
| B' (600 + library + top-up) | 0.7093 | 24,167 | 0 |

- B' − A: **−0.0685** (95% CI −0.0922 to −0.0447), **2 wins / 20 losses**.
- Ops ratio **0.9882×**.
- **Verdict: `TOPOUT_NOT_SUPPORTED`** (fails non-inferiority −0.02).

Even with the saved ops returned to engine search, the library path trails. The
mined compositions are largely redundant with what the engine already searches,
and the fresh top-up pass pays rediscovery cost.

## 4b. What would test it fairly

The decisive follow-up is an **equal-op** design:

- **B'**: engine 600 + library, then continue engine search with the saved ops
  until the total reaches 1000.

If B' matches or beats A at equal total ops, the library is a genuine
efficiency primitive. If B' still trails, the library is a niche tool.

## 5. Status

| Claim | Status |
|---|---|
| Mined library beats 400 more engine ops in absolute capability | **NO** (−0.1310) |
| Mined library improves capability per op | **YES** (exploratory, +12%) |
| Library solves tasks the 600-op engine misses | **YES** (67 instances) |
| Equal-op top-up test | **NOT YET RUN** |
| External replication | **0** |

## 6. Evidence

- `RSI_HO16_LIBRARY.json` (mined library)
- `RSI_HO16_LIBRARY_PREREGISTRATION.json` (+ RFC-3161 `.tsr`)
- `RSI_HO16_LIBRARY_RESULTS.json`
- Code: `cain/meta_evo_v10/ho16_learned_library.py`
- External replication: **0**
