# RSI-HO-33 — REPRODUCTION KIT FOR THE EVALUATOR-REPAIR THREAD

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Deliverable:** `CAIN42_EVALUATOR_THREAD_REPRO_KIT_2026-12-12/`
**Kit Merkle root at HO-33:** `9a4525c144232957…` (168 files)
**Current kit root (after HO-34 additions):** `d94cbf7ef183f0b0…` (172 files)
**Kit signature:** Ed25519, verifies (`verify_kit_offline.py` PASS)
**Clean-copy acceptance:** **12/12 verifiers PASS**

---

## 1. What was missing

After twelve studies (HO-21…HO-32), the thread had twelve sealed packages and
twelve zero-import verifiers, but **no single command a stranger could run**.
The programme's public surface has recorded **0 external replications** since its
inception. This cycle builds the artefact that makes an attempt possible.

## 2. What the kit contains

| Component | Count | Notes |
|---|---:|---|
| Evidence packages | 12 | HO-21…HO-32, each with prereg, RFC-3161 token, results, report, seal |
| Independent verifiers | 12 | zero CAIN imports; recompute every endpoint |
| Pinned source bytes | 15 | exact files whose hashes the preregs commit to |
| `verify_all.py` | 1 | sets `CAIN_ROOT` to the kit's own root and runs all twelve |
| `README.md`, `Dockerfile` | 2 | instructions + dependency-free image |
| `MANIFEST.json` + `.sig` + `SHA256SUMS.txt` | 3 | Merkle root over 168 files, Ed25519-signed (4 root-level self-files excluded by design) |

Only this thread's twelve studies are included; other concurrent studies that
share the HO numbering are excluded by explicit allowlist.

## 3. Acceptance test — run on the final artefact

The kit was copied to a directory outside the repository and executed with no
CAIN installation and no network:

```
verify_ho21_evaluator_audit.py       PASS  INTEGRITY PASS
...
verify_ho32_truth_repair.py          PASS  INTEGRITY PASS

12/12 verifiers PASS
KIT PASS
```

Manifest self-check on the clean copy: **168/168 files match**, 0 mismatches.
Kit verifier (`verify_kit_offline.py`): **PASS**, including a tamper-sensitivity
test on the Merkle root.

## 4. What this does and does not establish

**Does:** the twelve records are internally consistent, hash-pinned,
statistically reproducible, tamper-detecting, and executable without CAIN.

**Does not:** prove the scientific claims; re-run the engine; substitute for an
unaffiliated researcher. **External replications remain 0.** A kit that runs is
a prerequisite for replication, not a replication.

## 5. How an external researcher would use it

```bash
docker build -t cain-repro-kit .
docker run --rm cain-repro-kit          # expect: KIT PASS
```

or, without Docker:

```bash
python3 verify_all.py                   # Python 3.11+, openssl CLI
```

To attempt a **live-engine** replication (which this kit does not contain), the
researcher needs the withheld engine and the task generators; that must be
arranged with the authors and would be recorded as a replication only once
completed.

## 6. Honest limits

* Record-level reproduction only; no engine execution, no new data.
* The kit inherits every limitation of the twelve studies: one DSL family,
  self-constructed tasks, finite truth sets (so measured gaps are lower bounds).
* The signature is an internal Ed25519 key, not an external CA.
* No reviewer, timestamp beyond the RFC-3161 tokens, or replication claim is
  invented anywhere in this kit.

## 7. Exact next objective — HO-34

**Define and test the replication acceptance protocol before anyone runs it.**
Write a machine-checkable `REPLICATION_PROTOCOL.md` + verifier that specifies:

1. what counts as a replication (fresh machine, withheld engine, ≥40 tasks, the
   six preregistered endpoints, independent seed source);
2. what would count as a *partial* replication and how it must be labelled;
3. an automatic checker that ingests a submitted replication bundle and returns
   REPLICATED / PARTIAL / FAILED / INVALID, rejecting bundles that reuse the
   original seeds or data.

Acceptance: the checker returns INVALID on a deliberately contaminated bundle
(original seeds), and the protocol is published with the kit. This prevents a
future "replication" from being accepted on non-independent data — the failure
mode the programme has never guarded against.

## 8. Evidence index

* `CAIN42_EVALUATOR_THREAD_REPRO_KIT_2026-12-12/` — the kit (144 files, sealed)
* `CAIN42_RSI_HO33_REPRO_KIT_2026-12-12/TEST_LOG.txt` — clean-copy output
* `CAIN42_RSI_HO33_REPRO_KIT_2026-12-12/verify_kit_offline.py` — kit verifier
* `cain/ho10_power/build_repro_kit.py` — deterministic kit builder
