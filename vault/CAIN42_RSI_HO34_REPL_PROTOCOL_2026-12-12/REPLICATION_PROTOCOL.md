# REPLICATION PROTOCOL — what would count, and what would not

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED

The programme has recorded **0 external replications**. This document defines,
in advance and in machine-checkable form, what a replication would have to be.
The checker `check_replication.py` returns exactly one of four verdicts; its
precedence is **INVALID > FAILED > PARTIAL > REPLICATED**, so a bundle can never
be upgraded by fixing a lower-precedence defect.

---

## 1. The bundle

A submission is one JSON file, `cain42.replication_bundle.v1`:

```json
{
  "schema": "cain42.replication_bundle.v1",
  "kit_merkle_root": "<64-hex root of the reproduction kit used>",
  "independent_operator": {"name": "...", "affiliation": "...",
                           "conflict_of_interest": "none|declared"},
  "fresh_machine": {"host_fingerprint": "...", "provisioned_at": "ISO-8601",
                    "no_network": true},
  "engine": {"version_hash": "<64-hex>", "provenance": "..."},
  "seeds": [<integers, disjoint from every original seed>],
  "endpoints": {"E1_calibration_gap": {"value": 0.0, "pass": true}, "...": {}},
  "verifier_outputs": [{"name": "...", "result": "PASS|FAIL"} × 12],
  "raw_data_sha256": "<64-hex>"
}
```

## 2. Required endpoints (all six)

| ID | Endpoint | Threshold carried from |
|---|---|---|
| `E1_calibration_gap` | reported − true gap of the repaired evaluator | HO-29 (≤1 pp) |
| `E2_true_capability` | true solve of the repaired arm vs the old arm | HO-29 (not lower) |
| `E3_query_speedup` | queries-to-1 % union vs fixed pool | HO-28 (≥1.5×) |
| `E4_depth4_robustness` | depth-4 capability under the calibrated evaluator | HO-30 |
| `E5_gap_budget_shape` | sign/shape of `gap(budget)` | HO-31/32 |
| `E6_repair_zero_gap` | repaired gap at every budget | HO-32 (0.00) |

## 3. Verdict rules

| Verdict | Condition |
|---|---|
| **INVALID** | structural violation: wrong schema; missing field; non-hex digest; missing operator/machine/engine identity; `no_network` not true; **any seed reused from HO-21…HO-32**; duplicate seeds; missing endpoint; verifier count ≠ 12 |
| **FAILED** | structure valid, but ≥1 of the 12 verifiers reports FAIL, or no endpoint passes |
| **PARTIAL** | structure valid, all verifiers pass, 1–5 of 6 endpoints pass — must be labelled partial, never quoted as replication |
| **REPLICATED** | structure valid, fresh machine, independent seeds, **all 6 endpoints and all 12 verifiers pass**, and the supplied raw-data file hashes to the declared digest |

**HO-35 amendment.** Adversarial testing showed a declared digest without the
data is unverifiable. REPLICATED now additionally requires the raw-data file and
a matching digest; a bundle without it can reach at most PARTIAL
("digest unverified"). Setting `raw_data_required: true` without supplying the
file is INVALID. Prose fields (`claimed_verdict`, `verdict`, `claim`, `status`)
are ignored entirely: a claim cannot raise a verdict above what the structured
fields support.

The 268 seeds used across HO-21…HO-32 are frozen in `original_seeds.json`.
Reusing any of them is automatic INVALID: a run on the same task instances is a
recomputation, not a replication.

## 3b. Residual attack surface (tested, not assumed)

| Attack | Result | Handling |
|---|---|---|
| Reuse original seeds | **caught** (INVALID) | 268-seed blocklist |
| Digest declared, data not supplied | **caught** (PARTIAL at best) | HO-35 rule |
| Data supplied that mismatches the digest | **caught** (INVALID) | HO-35 rule |
| Prose claims REPLICATED while fields say PARTIAL | **ignored** (PARTIAL) | claim fields never read |
| Adjacent seeds, non-strict mode | **NOT caught** (T13) | use strict mode for real submissions |
| **Adjacent seeds, strict mode** | **caught** (INVALID, T16) | signed stream allocation with a disjoint index range (HO-36) |
| Forged / tampered allocation signature | **caught** (INVALID, T17) | authority signature required |
| Attestation root over different seeds | **caught** (INVALID, T18) | root recomputed from submitted seeds |
| Fabricated but well-formed bundle | **NOT caught** | structural checks cannot detect a coherent lie |

The adjacent-seed gap is the largest known hole. Closing it requires the task
**generator** to attest that a submitted instance was not drawn from the original
stream — a capability the programme does not yet have.

## 3c. Strict mode: signed stream allocation (HO-36)

Non-strict checking cannot distinguish "adjacent seeds" from "independent seeds".
Strict mode replaces the self-declared seed list with an **authority-signed
allocation**:

```json
"generator_attestation": {
  "schema": "cain42.stream_attestation.v1",
  "generator_id": "...", "generator_version": "...",
  "start_index": 0, "count": 40, "stream_root": "<64-hex>"
},
"attestation_sig": "<hex signature under the authority key>"
```

The checker verifies the signature under `authority_pub.pem`, recomputes
`stream_root` from the submitted seeds (commitment `sha256(gen|ver|index|seed)`,
Merkle root), and requires the submitted `[start, start+count)` to be **disjoint
from every attested original range** for the same generator. The twelve original
draw streams are attested in `original_streams.json`.

A real submission therefore needs an allocation the authority actually signed —
which the authority will only issue for a genuinely new index range. **Independence
becomes a governance act, not a hash.** A colluding authority defeats it; that is
the irreducible limit.

## 4. What the checker cannot do

* It cannot verify that the operator is truly unaffiliated, that the machine is
  truly fresh, or that the engine hash corresponds to the withheld engine.
  Those are attestations; the checker only enforces that they are **declared**
  and internally consistent.
* It cannot detect a fabricated bundle whose fields are all well-formed. A
  well-formed lie passes structural checks; only human/community scrutiny of the
  raw data can catch it.
* It does not establish scientific truth. A REPLICATED verdict means an
  independent run matched the preregistered endpoints — nothing more.

## 5. Protocol tests (not replications)

`test_checker.py` fabricates fourteen bundles and checks the verdicts:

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
T13 adjacent seeds (+1 of originals) ...... REPLICATED  (documented residual risk)
T14 duplicate seeds ....................... INVALID
14/14 protocol tests passed
```

T1's REPLICATED verdict is a **protocol exercise on synthetic data** and is not
a replication; it exists only to prove the checker can reach that state. T13
passing is the point: it demonstrates an attack the checker does **not** stop.

## 6. How to submit

```bash
python3 check_replication.py your_bundle.json
# exit 0 REPLICATED · 1 PARTIAL · 2 FAILED · 3 INVALID
```

Nothing in this protocol creates an external replication. The programme's
recorded count remains **0** until a bundle is submitted by an unaffiliated
operator and passes.
