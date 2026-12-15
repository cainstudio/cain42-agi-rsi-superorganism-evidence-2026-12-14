# RSI-HO-36 — SIGNED STREAM ALLOCATION: THE ADJACENT-SEED HOLE IS CLOSED IN STRICT MODE

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Deliverables:** `attest_stream.py`, `original_streams.json` (12 signed streams),
`test_attestation.py`, amended `check_replication.py` strict mode,
`REPLICATION_PROTOCOL.md §3c`
**Tests:** 4/4 strict mode, 14/14 base protocol
**External replications recorded:** **0** (unchanged)

---

## 1. The hole this cycle targeted

HO-35 accepted a documented attack: seeds shifted by one from the originals
passed as REPLICATED (T13). A self-declared seed list cannot distinguish
"adjacent" from "independent".

## 2. The mechanism

Independence is now an **authority-signed allocation**, not a list:

* commitment `c(i, s) = sha256(generator_id | version | index | seed)`;
* `stream_root` = Merkle root over a contiguous index range of commitments;
* the authority signs `(generator_id, version, start_index, count, stream_root)`;
* the twelve original draw streams are attested in `original_streams.json`;
* a submission must carry a signed attestation whose range is **disjoint** from
  every original range for the same generator, and whose root **recomputes** from
  the submitted seeds.

## 3. Result — the attack is caught

| Test | Attack | Verdict |
|---|---|---|
| T15 | fresh signed allocation, disjoint range | **REPLICATED** |
| **T16** | **adjacent seeds (+1) with a signed allocation over the original range** | **INVALID** (range overlap) |
| T17 | tampered attestation signature | **INVALID** |
| T18 | attestation root computed over different seeds | **INVALID** |

```
4/4 strict-mode tests passed
STRICT PASS
```

T16 is the direct successor to HO-35's T13: the same adjacent-seed submission,
now rejected because the signed range overlaps an attested original range.

## 4. What this buys and what it does not

**Buys:** a submission cannot obtain REPLICATED by shifting seeds. It needs an
allocation the authority actually signed for a new index range, and the signature
plus root recomputation make forgery and misdescription fail.

**Does not buy:** protection against a colluding or careless authority that signs
an overlapping range, or against a well-formed fabrication built on a genuinely
issued allocation. **Independence is now a governance act** — the authority's
signature — not a cryptographic property of the data. That is the irreducible
limit, and it is stated in the protocol rather than papered over.

## 5. Relation to the thread

| Study | Independence question |
|---|---|
| HO-34 | seed blocklist, structural checks |
| HO-35 | raw-data digest, claim fields ignored; adjacent seeds accepted (T13) |
| **HO-36** | **signed stream allocation; adjacent seeds rejected (T16)** |

## 6. Honest limits

* All tests are synthetic; none is a replication. The external count stays 0.
* The authority key is the programme's internal Ed25519 key; trust in it is
  trust in the programme, not in a third party.
* A real external replication still requires the withheld engine; the signed
  allocation only certifies the *draw stream*.

## 7. Exact next objective — HO-37

**Make the authority unnecessary: verify independence from the generator's own
behaviour.** Replace the trusted-signature step with a test the replicator can
run alone: draw a candidate stream and check that no task instance collides with
the original transcript under a *behavioural* fingerprint (task function values
on a fixed probe battery), not just a seed index. Acceptance: two adjacent draws
are shown to collide behaviourally with probability ≥ 0.9 on this family, so a
submitted stream can be rejected without trusting any signer.

If behavioural fingerprints collide too often for independent draws as well, then
this task family cannot support independent replication *at all*, and that must
be published as a structural limitation of the benchmark rather than a protocol
gap.

## 8. Evidence index

* `attest_stream.py` — issue/verify signed stream allocations
* `original_streams.json` — 12 signed original streams
* `authority_pub.pem` — authority verification key
* `test_attestation.py` + `TEST_LOG.txt` — 4/4 strict-mode tests
* amended `CAIN42_RSI_HO34_REPL_PROTOCOL_2026-12-12/check_replication.py`
* reproduction kit `replication/` — updated and re-sealed
