#!/usr/bin/env python3
"""Adversarial protocol tests for check_replication.py (RSI-HO-34 + HO-35).

Builds fourteen synthetic bundles and asserts the checker's verdict. These are
PROTOCOL TESTS, not replications: every bundle is fabricated in memory or in a
temporary file, and the REPLICATED cases exist only to prove the checker can
reach that state and to document the residual attack surface.

Expected:
  T1  good bundle + matching raw data ....... REPLICATED
  T2  good bundle, no raw data .............. PARTIAL   (HO-35 tightening)
  T3  reuses original seeds ................. INVALID
  T4  missing engine hash ................... INVALID
  T5  one verifier fails .................... FAILED
  T6  one endpoint fails .................... PARTIAL
  T7  no fresh-machine record ............... INVALID
  T8  wrong schema .......................... INVALID
  T9  eleven verifiers ...................... INVALID
  T10 data does not match declared digest ... INVALID
  T11 raw_data_required but no file ......... INVALID
  T12 prose claims REPLICATED, fields PARTIAL PARTIAL  (claims ignored)
  T13 adjacent seeds (±1 of originals) ...... REPLICATED (documented residual risk)
  T14 duplicate seeds ....................... INVALID
"""
from __future__ import annotations

import copy
import hashlib
import json
import pathlib
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from check_replication import REQUIRED_ENDPOINTS, check  # noqa: E402

HEX = "a" * 64


def _base(raw_sha: str = "c" * 64) -> dict:
    return {
        "schema": "cain42.replication_bundle.v1",
        "kit_merkle_root": HEX,
        "independent_operator": {"name": "synthetic", "affiliation": "none",
                                 "conflict_of_interest": "none"},
        "fresh_machine": {"host_fingerprint": "synthetic-host",
                          "provisioned_at": "2026-01-01T00:00:00Z", "no_network": True},
        "engine": {"version_hash": "b" * 64, "provenance": "withheld engine, hash declared"},
        "seeds": [90000000 + i for i in range(40)],
        "endpoints": {e: {"value": 0.0, "pass": True} for e in REQUIRED_ENDPOINTS},
        "verifier_outputs": [{"name": f"v{i}", "result": "PASS"} for i in range(12)],
        "raw_data_sha256": raw_sha,
    }


def main() -> int:
    original = set(json.loads((HERE / "original_seeds.json").read_text())["seeds"])
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="ho35_"))
    data = tmp / "raw.json"
    data.write_text('{"rows": "synthetic"}\n')
    sha = hashlib.sha256(data.read_bytes()).hexdigest()
    other = tmp / "other.json"
    other.write_text('{"rows": "different"}\n')

    cases = []

    t1 = _base(sha)
    cases.append(("T1 good bundle + matching raw data", t1, data, "REPLICATED"))

    t2 = _base()
    cases.append(("T2 good bundle, no raw data", t2, None, "PARTIAL"))

    t3 = _base(sha)
    t3["seeds"] = sorted(original)[:40]
    cases.append(("T3 reuses original seeds", t3, data, "INVALID"))

    t4 = _base(sha)
    del t4["engine"]
    cases.append(("T4 missing engine hash", t4, data, "INVALID"))

    t5 = _base(sha)
    t5["verifier_outputs"][3]["result"] = "FAIL"
    cases.append(("T5 one verifier fails", t5, data, "FAILED"))

    t6 = _base(sha)
    t6["endpoints"]["E3_query_speedup"]["pass"] = False
    cases.append(("T6 one endpoint fails", t6, data, "PARTIAL"))

    t7 = _base(sha)
    del t7["fresh_machine"]
    cases.append(("T7 no fresh-machine record", t7, data, "INVALID"))

    t8 = _base(sha)
    t8["schema"] = "cain42.replication_bundle.v0"
    cases.append(("T8 wrong schema", t8, data, "INVALID"))

    t9 = _base(sha)
    t9["verifier_outputs"] = t9["verifier_outputs"][:11]
    cases.append(("T9 eleven verifiers", t9, data, "INVALID"))

    t10 = _base(sha)
    cases.append(("T10 data does not match digest", t10, other, "INVALID"))

    t11 = _base()
    t11["raw_data_required"] = True
    cases.append(("T11 raw_data_required, no file", t11, None, "INVALID"))

    t12 = _base(sha)
    t12["claimed_verdict"] = "REPLICATED"
    t12["endpoints"]["E5_gap_budget_shape"]["pass"] = False
    cases.append(("T12 prose claim vs fields", t12, data, "PARTIAL"))

    t13 = _base(sha)
    off = 1
    while any(s + off in original for s in sorted(original)[:40]) and off < 1000:
        off += 1
    t13["seeds"] = [s + off for s in sorted(original)[:40]]
    cases.append((f"T13 adjacent seeds (+{off})", t13, data, "REPLICATED"))

    t14 = _base(sha)
    t14["seeds"] = [90000000] * 40
    cases.append(("T14 duplicate seeds", t14, data, "INVALID"))

    ok = 0
    for name, bundle, data_p, expected in cases:
        got = check(copy.deepcopy(bundle), original, data_p)
        passed = got["verdict"] == expected
        ok += 1 if passed else 0
        print(f"{'PASS' if passed else 'FAIL'}  {name:38s} expected={expected:10s} got={got['verdict']:10s} "
              f"digest_verified={got.get('digest_verified')}")
    print()
    print(f"{ok}/{len(cases)} protocol tests passed")
    print("PROTOCOL", "PASS" if ok == len(cases) else "FAIL")
    if ok != len(cases):
        print("NOTE: T13 passing means adjacent seeds are NOT caught — an accepted residual risk, "
              "not a bug in the checker.")
    return 0 if ok == len(cases) else 1


if __name__ == "__main__":
    sys.exit(main())
