# ATTEMPT 1 — INVALID (preserved, do not cite)

**Invalidating defect:** the `FIXED_MAXORD` arm parsed its axis as `"maxord"` (from
`arm.split("_",1)[1].lower()`) while the axis key is `"max_ord"`. The fixed max-ordinal control
therefore had no candidate on every task (`no_candidate` 576/576), so the "best fixed arm" and
"mean fixed ops" baselines were computed from an arm that could not run.

**Scope:** the primary transfer arms (`SELECTOR`, `ORACLE_AXIS`, `REFUSE`, `NORMAL_BRANCH`) and
the held-out/coincident controls are unaffected. The frozen verdict (`NOT_SUPPORTED`, driven by
H5 and H8) is also unaffected. But the fixed-arm baseline and per-axis fixed table are invalid,
so the whole attempt is discarded rather than partially cited.

**Fix:** an explicit arm→axis map (`FIXED_MAXORD → max_ord`) in `string_axes.py` and the
verifier. Attempt 2 uses fresh drand seeds excluding every seed in this preregistration.

**Process lesson:** the zero-CAIN verifier caught a control-arm semantic bug that the aggregate
results did not expose. Arms that never fire (`no_candidate` everywhere) must be treated as a
failed control, not as a zero.
