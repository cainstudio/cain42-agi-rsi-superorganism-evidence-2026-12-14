# RSI-HO-35 — ADVERSARIAL TEST OF THE REPLICATION PROTOCOL: ONE HOLE CLOSED, ONE ACCEPTED

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Deliverables:** amended `check_replication.py`, `test_checker.py` (14 cases),
`REPLICATION_PROTOCOL.md` §3b (residual attack surface), test log
**Tests:** **14/14 PASS**
**Protocol amendment:** REPLICATED now requires the raw data, not just its digest
**External replications recorded:** **0** (unchanged)

---

## 1. What this cycle did

HO-34 defined the acceptance rule and tested the obvious cases. This cycle
attacks it: three adversarial submissions plus the residual-risk probes.

## 2. Amendment forced by the attack

| Attack | Before HO-35 | After HO-35 |
|---|---|---|
| digest declared, data not supplied | REPLICATED possible | **PARTIAL at best** ("digest unverified") |
| supplied data mismatches declared digest | not checked | **INVALID** |
| `raw_data_required: true` without a file | not checked | **INVALID** |
| prose `claimed_verdict: REPLICATED` while fields say PARTIAL | — | **ignored**; verdict stays PARTIAL |

The checker never reads claim fields. A verdict can only be raised by making the
structured fields true and supplying data that hashes correctly.

## 3. Test evidence — 14/14

```
T1  good bundle + matching raw data ....... REPLICATED
T2  good bundle, no raw data .............. PARTIAL
T3  reuses original seeds ................. INVALID
T4  missing engine hash ................... INVALID
T5  one verifier fails .................... FAILED
T6  one endpoint fails .................... PARTIAL
T7  no fresh-machine record ............... INVALID
T8  wrong schema .......................... INVALID
T9  eleven verifiers ...................... INVALID
T10 data does not match declared digest ... INVALID
T11 raw_data_required but no file ......... INVALID
T12 prose claims REPLICATED, fields PARTIAL PARTIAL
T13 adjacent seeds (+1 of originals) ...... REPLICATED   ← residual risk
T14 duplicate seeds ....................... INVALID
```

## 4. The hole I could not close

**T13 passes.** A bundle with seeds shifted by one from the originals is accepted
as REPLICATED. The blocklist only stops exact reuse; adjacent seeds draw
near-identical task instances from the same generator. Structurally, the checker
cannot distinguish this from a genuinely independent draw.

What stands against it: the declared engine hash, the fresh-machine record, and
human scrutiny of the raw data. **That is weaker than a guarantee**, and it is
now written into the protocol (§3b) rather than left implicit.

Closing it would require the task **generator** to attest that a submitted
instance was not drawn from the original stream. The programme does not have
that capability; claiming otherwise would be fabrication.

## 5. Second accepted hole

A fabricated but well-formed bundle passes every structural check. No checker
can detect a coherent lie; only review of raw data by people can. This is stated
in the protocol and is the reason a REPLICATED verdict is a *precondition for
scrutiny*, not a conclusion.

## 6. Honest limits

* The amendment makes REPLICATED strictly harder; no prior verdict was upgraded.
* The 268-seed blocklist is a necessary but not sufficient independence test.
* All tests are synthetic; none is a replication. The external count remains 0.

## 7. Exact next objective — HO-36

**Make independence a property of the task generator, not of a seed list.**
Design a generator that emits a per-instance provenance commitment (committed
task description + generator version + draw index) such that a submitted
instance can be checked against the original stream *without* trusting the
submitter. Acceptance: two adjacent draws are identifiable as adjacent by
commitment alone, so T13 flips to INVALID.

If that cannot be built with the current generator, record that the programme
cannot certify independence for this task family and that external replication
of it is therefore **unverifiable by construction** — a limitation that must be
published, not hidden.

## 8. Evidence index

* `TEST_LOG.txt` — 14/14 on the final checker
* `check_replication.py`, `test_checker.py`, `REPLICATION_PROTOCOL.md` — amended copies
* `CAIN42_RSI_HO34_REPL_PROTOCOL_2026-12-12/` — canonical amended source, re-sealed
* reproduction kit `replication/` — updated and re-sealed
