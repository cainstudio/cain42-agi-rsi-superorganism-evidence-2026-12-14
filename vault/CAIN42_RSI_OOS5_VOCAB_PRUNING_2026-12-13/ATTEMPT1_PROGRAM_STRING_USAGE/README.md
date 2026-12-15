# ATTEMPT 1 — negative result, not counted

Prereg frozen before this run. USAGE marked a promoted primitive as used only if the winning
program string contained its chain. On two seeds a depth-5 task was solved by an equivalent
shortcut program, so a needed composite was never marked used and was pruned at the warm-up
boundary; two later C tasks then failed (F2 solve 0.958 < 1.000). Verdict NOT_SUPPORTED.

The finding is real but the policy was mis-specified: "not chosen by the solver" is not the
same as "not applicable". Fixed by marking a composite used if a cheap 1-example applicability
probe (A(c(x)) or A(u(c(x)))) can match, independent of which program the search chose. The
study was re-executed under a new prereg with fresh drand seeds; this attempt is preserved and
not counted.
