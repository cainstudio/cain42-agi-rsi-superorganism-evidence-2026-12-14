# ATTEMPT 1 — not usable as evidence

The first execution (prereg frozen 2026-12-13T16:51:07Z) completed and produced aggregates,
but its tasks cannot be independently replayed:

* task ids omitted the role, so two roles that recursed to the same counter collided;
* more importantly, the U role used `sum(parity_mask(sort_asc(x)))`, which is identically
  `sum(parity_mask(x))` (depth-1). Construction therefore retried ~1,000 times until a
  swallowed RecursionError let an invalid task through, making the held set depend on
  interpreter stack depth (non-reproducible).

No result from this attempt is counted. The code was fixed (U = `sort_asc+diff1`, recursion
capped at 30, role in the task id, run dumps its own task table) and the study was
re-executed under a new prereg with fresh drand seeds.
