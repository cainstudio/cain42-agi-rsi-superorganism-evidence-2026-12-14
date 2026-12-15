# CAIN-42 replication kit: IGNITION-1

> **Second pilot:** [results and data](v2/README.md). The improver improved once; no compounding was found.

**Status: the confirmatory run has not happened, and the design is not frozen.** This kit reproduces the dev-only pilot (rows 200 to 223). Reproducing a pilot is a software check, not a scientific replication. `verify.py check` on the pilot reports one expected FAIL: the equal-cost gate, explained in section 11 of the draft.

Needs: gcc, Python 3.9+, any Linux or macOS machine. No network, credentials, GPU or CAIN software.

```
./replicate.sh pilot 200 201          # re-run two published pilot replicates, compare bytes
./replicate.sh confirm 0 N-1 <salt>   # only after the freeze; salt = first 16 hex digits of YOUR drand round
```

Byte-identical output depends on the maths library (`exp`, `log`) and compiler. If bytes differ on your machine, report that: the statistics can still be compared.

## Which kind of check did you do?

Five kinds are counted separately and never added together.

| Class | What you did | Counts as scientific replication? |
|---|---|---|
| 1 | verified hashes, signatures, timestamps | no |
| 2 | recomputed statistics from our rows | no |
| 3 | rebuilt from our source, same seeds | no |
| 4 | ran our engine with your own fresh drand salt | live reproduction, not independent confirmation of the idea |
| 5 | unaffiliated group, own design or own implementation, own seeds | **yes** |

A reviewer who is paid by, employed by or related to the project is recorded as **independence not established**. Failures are published the same way as successes.
