# Attempt 1 — INVALID (preserved, not evidence)

The detection endpoint was averaged over the full mixture, including 40 % `COINCIDENT` and
`HEAD_ONLY` tasks where detection is 0 by definition.  The H2 floor (test-A detection >= 0.85)
was therefore impossible (the maximum is 0.60), and H4 accepted a policy that detected less but
used fewer labels (`SEQ4T25` 0.391 detection at 3.0 labels vs fixed 0.546 at 9.3), rewarding
cheap partial detection without non-inferiority.

Fix: detection is conditional on **divergent** tasks (tails + bands), with the divergence
mixture declared separately; label cost is averaged over the full mixture (including no-error
tasks); H4 requires detection non-inferiority (>= best fixed - 0.05) **and** lower full-mixture
label cost.  Attempt 2 uses fresh seeds excluding every attempt-1 seed.
