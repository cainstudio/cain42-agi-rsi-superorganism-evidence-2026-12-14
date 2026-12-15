# RSI-HO-34 — REPLICATION ACCEPTANCE PROTOCOL: TESTED BEFORE ANYONE RUNS IT

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Deliverables:** `REPLICATION_PROTOCOL.md`, `check_replication.py`,
`test_checker.py`, `original_seeds.json`
**Protocol tests:** **8/8 PASS**
**External replications recorded:** **0** (unchanged)

---

## 1. Why this cycle

HO-33 shipped a reproduction kit that a stranger can run (12/12 verifiers from a
clean copy). That is a prerequisite for replication, not a replication. The
programme has recorded **0 external replications** in its entire history and had
never defined what would count — leaving a predictable failure mode: a future
"replication" accepted on reused seeds, a missing engine identity, or a
self-reported pass.

This cycle defines and **tests** the acceptance rule before any submission
exists.

## 2. The rule

A bundle must carry: kit Merkle root, independent operator identity, a fresh
machine record with `no_network=true`, a 64-hex engine hash, seed list, six named
endpoints, twelve verifier outputs, and a raw-data digest.

| Verdict | Condition |
|---|---|
| **INVALID** | structural violation, including **any seed reused** from the 268 frozen original seeds |
| **FAILED** | ≥1 verifier fails, or no endpoint passes |
| **PARTIAL** | 1–5 endpoints pass (never quotable as replication) |
| **REPLICATED** | fresh machine + independent seeds + all 6 endpoints + all 12 verifiers pass |

Precedence **INVALID > FAILED > PARTIAL > REPLICATED** prevents upgrading a
bundle by fixing a lower-precedence defect.

## 3. Test evidence

```
T1 good fresh bundle ................ REPLICATED
T2 reuses original seeds ............ INVALID
T3 missing engine hash .............. INVALID
T4 one verifier fails ............... FAILED
T5 one endpoint fails ............... PARTIAL
T6 no fresh-machine record .......... INVALID
T7 wrong schema ..................... INVALID
T8 eleven verifiers ................. INVALID

8/8 protocol tests passed
PROTOCOL PASS
```

CLI verified on written bundles: good → `REPLICATED`, exit 0; reuse-original →
`INVALID`, exit 3.

**T1 is a protocol exercise on synthetic data, not a replication.** It exists only
to prove the checker can reach the REPLICATED state.

## 4. What this does and does not establish

**Does:** a submitted bundle cannot be accepted on reused seeds, a missing engine
identity, a missing fresh-machine record, an incomplete endpoint set, or a failed
verifier. The rule is now machine-checkable and frozen.

**Does not:** verify that an operator is truly unaffiliated, that the machine is
truly fresh, or that a declared engine hash matches the withheld engine. A
well-formed fabricated bundle passes structural checks; only scrutiny of raw data
by people can catch it. **No replication is created by this document.**

## 5. Honest limits

* The checker enforces declarations and arithmetic, not honesty.
* The six endpoint thresholds are inherited from HO-28…HO-32 and inherit their
  limitations (one DSL family, self-constructed tasks, finite truth sets).
* The 268-seed blocklist only prevents exact seed reuse; a determined submitter
  could use nearby seeds on the same task generator, which is why the protocol
  also requires a declared engine hash and raw data.

## 6. Exact next objective — HO-35

**Test whether the protocol can be defeated by a near-miss bundle.** Construct
adversarial submissions that (a) use seeds adjacent to the originals, (b) present
a passing bundle whose raw-data digest does not match the declared data, and
(c) claim PARTIAL endpoints as REPLICATED in the prose but not the fields.
Acceptance: the checker rejects (b) at the digest level once a raw-data file is
supplied, and the protocol is amended to require the raw-data file, not just its
digest. If (a) or (c) cannot be caught structurally, say so explicitly and
record the residual attack surface.

## 7. Evidence index

* `REPLICATION_PROTOCOL.md` — the rule
* `check_replication.py` — the checker (INVALID/FAILED/PARTIAL/REPLICATED)
* `test_checker.py` — eight protocol tests, 8/8 PASS
* `original_seeds.json` — 268 frozen seeds from HO-21…HO-32
* copied into the reproduction kit under `replication/`
