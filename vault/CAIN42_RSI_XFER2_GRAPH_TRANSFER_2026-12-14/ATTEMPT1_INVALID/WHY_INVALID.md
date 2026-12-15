# ATTEMPT 1 — INVALID (preserved, do not cite)

**Invalidating defect:** the coincident control's hidden graphs were not constrained to be
disjoint from the observable probe sets. When a hidden graph coincided with a battery input
(observed: 157/192 coincident tasks had at least one such collision), the battery label returned
`m+1` instead of `m`, which is neither branch of any declared axis. Every interval became
inconsistent and the selector returned `no_candidate`, producing the apparent 81.8 % "safe
abstention" in H6.

That is **hidden-divergence leakage through the observable battery**, not calibrated refusal.
The coincident control is invalid.

**Unaffected:** the declared-axis, held-out-axis and corrected-estimand results (H1–H5, H7, H8)
do not use the coincident construction. But the verdict depends on H6, so the whole attempt is
discarded rather than partially cited.

**Fix:** generate hidden graphs only after the observable sets (visible, battery, support) and
reject every hidden graph in their union. Attempt 2 uses fresh drand seeds excluding every seed
in this preregistration.

**Process lesson:** an adversarial control must be checked for intersection with every channel
the controller can observe. A single shared input leaks the divergence and turns a "boundary"
into an artifact.
