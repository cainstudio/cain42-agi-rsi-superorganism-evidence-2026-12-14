# OW-2 deviations and corrections

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED

## D1 — VAL20 was independently sampled, not nested

The module docstring says VAL20 is "VAL10's 10 + 10 more". The implementation
did **not** nest them: each arm drew `k` fresh probes with its own RNG key
(`ow2|val|seed|atom|k`). Consequences:

- 4 cases accepted under VAL10 were rejected under VAL20 and vice versa;
- the dose-response is a net effect, not a per-case monotone one.

The frozen preregistered H3 gate was defined on net counts (VAL20 < VAL10 with
≥3 net new detections) and passes (27 new, 4 reverse). The clean nested test is
deferred to OW-3 rather than retrofitted post hoc. This is disclosed in
`OW2_RESULTS.md` §6.

## D2 — Preregistration v1 superseded before data

v1 selected all eight near-miss pairs on the same condition (`first == -7`).
The rule was corrected to rotate conditions and deltas. No results existed at
revision time. v1, its RFC-3161 token, and its TSA record are preserved in this
package (`*_v1_SUPERSEDED.*`).

## D3 — Post-hoc mechanism analysis

The `k` (identification depth) vs detection association (ρ = +0.50) and the
`P(detect) ≈ 1 − (1−q)^k` model are **post hoc**, n = 8 atoms. They are
reported as a hypothesis for OW-3, not as a confirmed result. H6 (q alone)
was preregistered and is falsified.
