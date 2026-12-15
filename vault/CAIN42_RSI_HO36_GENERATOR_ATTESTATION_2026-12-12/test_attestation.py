#!/usr/bin/env python3
"""Strict-mode tests for signed stream attestations (RSI-HO-36).

Uses the amended checker in the HO-34 package with `streams` and
`authority_pub`, i.e. the mode a real submission must use.

Expected:
  T15 fresh signed allocation, disjoint range .... REPLICATED
  T16 adjacent seeds with the SAME signed range ... INVALID (overlap)
  T17 tampered attestation signature .............. INVALID
  T18 attestation root over different seeds ....... INVALID (root mismatch)
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "CAIN42_RSI_HO34_REPL_PROTOCOL_2026-12-12"))
from attest_stream import issue, stream_root  # noqa: E402
from check_replication import REQUIRED_ENDPOINTS, check  # noqa: E402

PRIV = pathlib.Path("/root/.cain-ho10-ho11-ed25519.pem")
PUB = HERE / "authority_pub.pem"
def _find(name: str) -> pathlib.Path:
    for c in (HERE / name, HERE.parent / "CAIN42_RSI_HO34_REPL_PROTOCOL_2026-12-12" / name,
              REPO / "CAIN42_RSI_HO34_REPL_PROTOCOL_2026-12-12" / name):
        if c.is_file():
            return c
    raise FileNotFoundError(name)


STREAMS = json.loads(_find("original_streams.json").read_text())
ORIGINAL_SEEDS = set(json.loads(_find("original_seeds.json").read_text())["seeds"])


def bundle(seeds, att, sig, raw_sha):
    b = {
        "schema": "cain42.replication_bundle.v1",
        "kit_merkle_root": "a" * 64,
        "independent_operator": {"name": "synthetic", "affiliation": "none",
                                 "conflict_of_interest": "none"},
        "fresh_machine": {"host_fingerprint": "synthetic-host",
                          "provisioned_at": "2026-01-01T00:00:00Z", "no_network": True},
        "engine": {"version_hash": "b" * 64, "provenance": "withheld engine, hash declared"},
        "seeds": seeds,
        "endpoints": {e: {"value": 0.0, "pass": True} for e in REQUIRED_ENDPOINTS},
        "verifier_outputs": [{"name": f"v{i}", "result": "PASS"} for i in range(12)],
        "raw_data_sha256": raw_sha,
        "generator_attestation": att,
        "attestation_sig": sig,
    }
    return b


def main() -> int:
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="ho36_"))
    data = tmp / "raw.json"
    data.write_text('{"rows": "synthetic"}\n')
    sha = hashlib.sha256(data.read_bytes()).hexdigest()

    first = STREAMS["streams"][0]["attestation"]
    gen, ver = first["generator_id"], first["generator_version"]

    cases = []

    # T15: a genuinely fresh allocation, signed, disjoint range
    fresh_seeds = [50000000 + i for i in range(40)]
    att15, sig15 = issue(gen, ver, 1000000, fresh_seeds, PRIV)
    cases.append(("T15 fresh signed allocation, disjoint", bundle(fresh_seeds, att15, sig15, sha), "REPLICATED"))

    # T16: adjacent seeds, but a (mis-issued) signed allocation over the ORIGINAL range
    orig_seeds = [int(x) for x in json.loads(
        next((REPO / "CAIN42_RSI_HO21_EVALUATOR_AUDIT_2026-12-12").glob("*PREREGISTRATION.json")).read_text()
    )["seeds"]] if (REPO / "CAIN42_RSI_HO21_EVALUATOR_AUDIT_2026-12-12").is_dir() else sorted(ORIGINAL_SEEDS)[:12]
    adj = [s + 1 for s in orig_seeds]
    att16, sig16 = issue(gen, ver, first["start_index"], adj, PRIV)
    cases.append(("T16 adjacent seeds, overlapping range", bundle(adj, att16, sig16, sha), "INVALID"))

    # T17: valid allocation with a tampered signature
    bad_sig = ("0" if sig15[0] != "0" else "1") + sig15[1:]
    cases.append(("T17 tampered attestation signature", bundle(fresh_seeds, att15, bad_sig, sha), "INVALID"))

    # T18: attestation whose root was computed over different seeds
    att18 = dict(att15)
    att18["stream_root"] = stream_root(gen, ver, 1000000, [1, 2, 3])
    att18, sig18 = issue(gen, ver, 1000000, fresh_seeds, PRIV)  # valid sig …
    att18["stream_root"] = stream_root(gen, ver, 1000000, [1, 2, 3])  # … over wrong root, sig now stale
    cases.append(("T18 root over different seeds", bundle(fresh_seeds, att18, sig18, sha), "INVALID"))

    ok = 0
    for name, b, expected in cases:
        got = check(b, ORIGINAL_SEEDS, data, streams=STREAMS, authority_pub=PUB)
        passed = got["verdict"] == expected
        ok += 1 if passed else 0
        print(f"{'PASS' if passed else 'FAIL'}  {name:44s} expected={expected:10s} got={got['verdict']:10s} "
              f"att_ok={got.get('attestation_ok')}")
    print()
    print(f"{ok}/{len(cases)} strict-mode tests passed")
    print("STRICT", "PASS" if ok == len(cases) else "FAIL")
    return 0 if ok == len(cases) else 1


if __name__ == "__main__":
    sys.exit(main())
