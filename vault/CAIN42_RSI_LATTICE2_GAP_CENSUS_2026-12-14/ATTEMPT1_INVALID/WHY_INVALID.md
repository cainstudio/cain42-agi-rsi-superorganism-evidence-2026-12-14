# ATTEMPT 1 — INVALID (preserved, do not cite)

**Invalidating defect:** gap bands were constructed as `center ± 4`. For narrow lattice
intervals this overlapped the lattice endpoints, so the band was not a gap at all:

* `MAG_GAP_13` = [9,17] contains the audit values 9 and 17;
* `LEN_GAP_12` = [8,16], `LEN_GAP_20` = [16,24], `LEN_GAP_28` = [24,32] contain both endpoints.

Those bands were ladder-covered and solved 1.000, but the frozen H3 required the
"cover-detectable" class to solve ≤ 0.05. H3 therefore failed for a construction reason, not a
coverage effect. The census classification was contaminated.

**Unaffected:** the genuine magnitude gaps and the wide length gaps; H1/H2/H4–H7. But the census
claim depends on the classification, so the whole attempt is discarded.

**Fix:** define each band *strictly interior* to its gap (e.g. 9–15 between 8 and 16; 21–29
between 17 and 33). Attempt 2 uses fresh seeds excluding every seed in this preregistration.
