# Post-seal addendum — concurrent RSI-SCHEMA-1 and the division of labour

**Status:** post-seal addendum. Not part of `MERKLE_MANIFEST.json`; it does not modify the
frozen preregistration, results, report or sealed hashes.

## What landed concurrently

`RSI-SCHEMA-1` (commit `4e9aaf03d`) was committed while this cycle was running. It addresses the
**next** boundary: when the truth is outside the declared class `UNION`, a schema-conditioned
inventor (`count_gt(c)`, `guard_sum(M)`) infers the parameter from the residual and solves
3,072/3,072 tasks with 0 false commits, at 1.09× BASE ops. Its own H4 failed: with the *wrong*
schema declared, false commits return (7.5 % overall, 37 % on `count>60`). Its conclusion — the
class boundary has moved up to the schema library — is compatible with this cycle.

## Division of labour

* **SCHEMA-1** answers: after a residual is observed, can the system *invent* a schema that
  explains it? Yes, when the declared schema matches the truth; no, when it does not.
* **OBS-1 (this cycle)** answers: *can the residual be observed at all, and at what label cost?*
  Random probing follows `1-(1-f)^r` in support mass `f`; a single extremal probe detects an
  aligned tail in one label; the same probe detects nothing on an interior band; at `f=0` every
  observable probe fails.

The two results compose:

```
observability (OBS-1)  ->  detection/abstention  ->  schema invention (SCHEMA-1)
```

OBS-1 also explains a SCHEMA-1 observation: SCHEMA-1 notes that a single extremal probe is
insufficient for `count(v>100)` because the base controller can commit a program that agrees on
that one probe. In OBS-1 terms, the error is not aligned with the extremal probe; the fix is
either a probe that targets the relevant region or a schema that makes the parameter explicit.
This is a mechanistic link, not a competing claim.

## What OBS-1 does not claim

* It does not solve the divergence; after detection the controller abstains. SCHEMA-1 is the
  solve line.
* It does not claim a universal probe design; the interior-band result is the explicit
  counterexample.
* It does not claim external replication; 0 external, one host, constructed families.

## Corrected next objective

Do **not** re-run schema-conditioned parameter invention; SCHEMA-1 has the powered result. The
next study should combine the two lines under a single cost/safety objective:

1. **Cost-aware probe policy:** choose among extremal, random-`r`, and visible-support probes
   using a label-free estimate of support mass/alignment; primary endpoint is detection per
   label on a mixed tail/band family, beating the best fixed policy on held-out families.
2. **Triggered schema invention:** only after a detected witness, invoke SCHEMA-1's constraint
   inference; compare with always-invent and blind enumeration, compute-matched, with the
   withheld-witness control.
3. **Boundary controls:** `f=0` coincident and wrong-schema must still defeat every arm. No
   mechanism may claim to solve them without hidden leakage.

No AGI/RSI/Level-E change. AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.
