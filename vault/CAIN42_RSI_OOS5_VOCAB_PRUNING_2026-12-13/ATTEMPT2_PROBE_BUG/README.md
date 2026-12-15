# ATTEMPT 2 — invalid probe implementation, not counted

The applicability probe passed the composite's *name string* to `ev` instead of building the
composite function, so it evaluated `A(0)` rather than `A(c(x))`. Usage was effectively noise,
pruning occurred by chance, and the recorded vocabulary sizes cannot be reproduced by a correct
probe. The independent verifier caught this on the first task. No result from this attempt is
used. Fixed: build the composite function from its chain and require 2 training examples.
