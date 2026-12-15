# Attempt 1 — INVALID (preserved, not evidence)

`ontology_audit.audit_evaluate` computed the belief-state width as
`(len(dp_policy)).bit_length() - 1` (the horizon list, length 5) instead of
`(len(dp_policy[0])).bit_length() - 1` (the 2^14 state table).  The mask was therefore 2 bits,
the DP policy actions were indexed against the wrong state, and declared bands were missed
(`AU2A` declared detection 0.333 instead of 1.000).  The DP4/EXT16/ORACLE1 rows in the same
package are valid, but the audit arms are not; the package is invalid as a whole.

Fix: use the state-table width.  Attempt 2 uses fresh seeds excluding every attempt-1 seed and
re-freezes the mechanism hash.  The attempt-1 rows are preserved here and must not be cited.
