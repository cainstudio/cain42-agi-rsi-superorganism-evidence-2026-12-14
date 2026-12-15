#!/usr/bin/env python3
"""Machine-checkable replication acceptance checker (RSI-HO-34, tightened by HO-35).

Ingests a submitted replication bundle (JSON) and optionally the raw data file
it claims to describe, and returns exactly one of

    REPLICATED | PARTIAL | FAILED | INVALID

Precedence: INVALID > FAILED > PARTIAL > REPLICATED.

HO-35 amendment. Adversarial testing showed that a declared digest without the
data is unverifiable, so REPLICATED now additionally requires the supplied data
file to hash to the declared digest. A bundle without a verifiable data file can
reach at most PARTIAL ("digest unverified"). A bundle that sets
`raw_data_required: true` and supplies no file is INVALID.

Prose fields such as `claimed_verdict` are deliberately ignored: a claim cannot
raise a verdict above what the structured fields support.

Usage:
    python3 check_replication.py bundle.json [--original-seeds f] [--raw-data f]

Exit codes: 0 REPLICATED, 1 PARTIAL, 2 FAILED, 3 INVALID.
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
REQUIRED_ENDPOINTS = (
    "E1_calibration_gap",
    "E2_true_capability",
    "E3_query_speedup",
    "E4_depth4_robustness",
    "E5_gap_budget_shape",
    "E6_repair_zero_gap",
)
REQUIRED_VERIFIERS = 12
HEX64 = set("0123456789abcdef")
CLAIM_FIELDS = ("claimed_verdict", "verdict", "claim", "status")


def _is_hex64(s) -> bool:
    return isinstance(s, str) and len(s) == 64 and set(s.lower()) <= HEX64


def _canonical(att: dict) -> bytes:
    return json.dumps(att, sort_keys=True, separators=(",", ":")).encode()


def _commitment(gen: str, ver: str, index: int, seed: int) -> str:
    return hashlib.sha256(f"{gen}|{ver}|{index}|{seed}".encode()).hexdigest()


def _stream_root(gen: str, ver: str, start: int, seeds: list[int]) -> str:
    hs = [_commitment(gen, ver, start + i, s) for i, s in enumerate(seeds)]
    lv = [hashlib.sha256(b"\x00" + bytes.fromhex(h)).digest() for h in hs]
    while len(lv) > 1:
        lv = [hashlib.sha256(b"\x01" + lv[i] + lv[i + 1]).digest() if i + 1 < len(lv) else lv[i]
              for i in range(0, len(lv), 2)]
    return lv[0].hex() if lv else hashlib.sha256(b"").hexdigest()


def _verify_att_sig(att: dict, sig_hex: str, pub: pathlib.Path) -> bool:
    try:
        sig = bytes.fromhex(sig_hex)
    except Exception:
        return False
    with tempfile.NamedTemporaryFile(delete=False) as f:
        f.write(_canonical(att))
        msg = f.name
    sigp = msg + ".sig"
    pathlib.Path(sigp).write_bytes(sig)
    r = subprocess.run(["openssl", "pkeyutl", "-verify", "-pubin", "-inkey", str(pub),
                        "-rawin", "-in", msg, "-sigfile", sigp], capture_output=True, text=True)
    pathlib.Path(msg).unlink(missing_ok=True)
    pathlib.Path(sigp).unlink(missing_ok=True)
    return "Verified" in (r.stdout + r.stderr)


def _fail(msg: str) -> dict:
    return {"verdict": "INVALID", "reason": msg, "digest_verified": False}


def check(bundle: dict, original_seeds: set[int], raw_data_path=None,
          streams: dict | None = None, authority_pub: pathlib.Path | None = None) -> dict:
    # --- structure and independence: any violation is INVALID -------------
    if bundle.get("schema") != "cain42.replication_bundle.v1":
        return _fail("schema mismatch")
    for k in ("kit_merkle_root", "independent_operator", "fresh_machine",
              "engine", "seeds", "endpoints", "verifier_outputs", "raw_data_sha256"):
        if k not in bundle:
            return _fail(f"missing field: {k}")

    if not _is_hex64(bundle.get("kit_merkle_root")):
        return _fail("kit_merkle_root is not a 64-hex digest")
    if not _is_hex64(bundle.get("raw_data_sha256")):
        return _fail("raw_data_sha256 is not a 64-hex digest")

    op = bundle["independent_operator"] or {}
    if not op.get("name") or not op.get("affiliation"):
        return _fail("independent_operator requires name and affiliation")
    if op.get("conflict_of_interest") not in ("none", "declared"):
        return _fail("conflict_of_interest must be 'none' or 'declared'")

    fm = bundle["fresh_machine"] or {}
    if not fm.get("host_fingerprint"):
        return _fail("fresh_machine requires a host fingerprint")
    if fm.get("no_network") is not True:
        return _fail("fresh_machine must record no_network=true")
    if not fm.get("provisioned_at"):
        return _fail("fresh_machine requires provisioned_at")

    eng = bundle["engine"] or {}
    if not _is_hex64(eng.get("version_hash")):
        return _fail("engine.version_hash is not a 64-hex digest (withheld engine must still be identified)")

    seeds = bundle.get("seeds")
    if not isinstance(seeds, list) or not seeds:
        return _fail("seeds must be a non-empty list")
    if not all(isinstance(s, int) for s in seeds):
        return _fail("seeds must be integers")
    overlap = original_seeds & set(seeds)
    if overlap:
        return _fail(f"seeds overlap the original experiments ({len(overlap)} reused) — not independent")
    if len(set(seeds)) != len(seeds):
        return _fail("duplicate seeds in bundle")

    eps = bundle.get("endpoints")
    if not isinstance(eps, dict):
        return _fail("endpoints must be an object")
    missing = [e for e in REQUIRED_ENDPOINTS if e not in eps]
    if missing:
        return _fail(f"missing endpoints: {','.join(missing)}")
    for e in REQUIRED_ENDPOINTS:
        if not isinstance(eps[e], dict) or not isinstance(eps[e].get("pass"), bool):
            return _fail(f"endpoint {e} must carry a boolean 'pass'")

    vs = bundle.get("verifier_outputs")
    if not isinstance(vs, list) or len(vs) != REQUIRED_VERIFIERS:
        return _fail(f"verifier_outputs must list exactly {REQUIRED_VERIFIERS} verifiers")
    if not all(isinstance(v, dict) and v.get("result") in ("PASS", "FAIL") for v in vs):
        return _fail("each verifier_output requires result PASS/FAIL")

    # --- HO-35: raw data must be supplied and hash-verified ---------------
    rdr = bundle.get("raw_data_required", False)
    if not isinstance(rdr, bool):
        return _fail("raw_data_required must be boolean")
    digest_verified = False
    if raw_data_path is not None:
        data_p = pathlib.Path(raw_data_path)
        if not data_p.is_file():
            return _fail("supplied raw data file not found")
        if hashlib.sha256(data_p.read_bytes()).hexdigest() != str(bundle["raw_data_sha256"]).lower():
            return _fail("raw_data_sha256 does not match the supplied data file")
        digest_verified = True
    elif rdr:
        return _fail("raw_data_required is true but no data file was supplied")

    # --- HO-36 strict mode: signed stream allocation ----------------------
    attestation_ok = False
    if streams is not None:
        att = bundle.get("generator_attestation")
        sig = bundle.get("attestation_sig")
        if not isinstance(att, dict) or not isinstance(sig, str):
            return _fail("strict mode requires generator_attestation and attestation_sig")
        if att.get("schema") != "cain42.stream_attestation.v1":
            return _fail("generator_attestation schema mismatch")
        if authority_pub is None or not _verify_att_sig(att, sig.strip(), authority_pub):
            return _fail("stream attestation signature does not verify under the authority key")
        if att.get("count") != len(seeds):
            return _fail("attestation count does not match the seed list")
        gen, ver, start = att.get("generator_id"), att.get("generator_version"), att.get("start_index")
        if not gen or not ver or not isinstance(start, int):
            return _fail("attestation requires generator_id, generator_version and start_index")
        if _stream_root(gen, ver, start, seeds) != att.get("stream_root"):
            return _fail("stream_root does not recompute from the submitted seeds")
        lo, hi = start, start + len(seeds)
        for s in streams.get("streams", []):
            a = s["attestation"]
            if a.get("generator_id") != gen:
                continue
            alo, ahi = a["start_index"], a["start_index"] + a["count"]
            if lo < ahi and alo < hi:
                return _fail(f"index range [{lo},{hi}) overlaps attested original range [{alo},{ahi})")
        attestation_ok = True

    # --- outcome: FAILED > PARTIAL > REPLICATED ---------------------------
    if any(v["result"] != "PASS" for v in vs):
        return {"verdict": "FAILED", "digest_verified": digest_verified,
                "reason": f"{sum(1 for v in vs if v['result'] != 'PASS')} verifier(s) failed"}
    n_pass = sum(1 for e in REQUIRED_ENDPOINTS if eps[e]["pass"])
    if n_pass == 0:
        return {"verdict": "FAILED", "digest_verified": digest_verified,
                "reason": "no endpoint passed"}
    if n_pass < len(REQUIRED_ENDPOINTS):
        return {"verdict": "PARTIAL", "digest_verified": digest_verified,
                "reason": f"{n_pass}/{len(REQUIRED_ENDPOINTS)} endpoints passed"}
    if not digest_verified:
        return {"verdict": "PARTIAL", "digest_verified": False, "attestation_ok": attestation_ok,
                "reason": "all endpoints pass but the raw data was not supplied, so the digest is unverified"}
    if streams is not None and not attestation_ok:
        return {"verdict": "PARTIAL", "digest_verified": True, "attestation_ok": False,
                "reason": "all endpoints pass but no valid stream attestation was supplied"}
    return {"verdict": "REPLICATED", "digest_verified": True, "attestation_ok": attestation_ok,
            "reason": "independent attested seeds, fresh machine, verified data, all endpoints and verifiers pass"}


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print("usage: check_replication.py bundle.json [--original-seeds f] [--raw-data f]", file=sys.stderr)
        return 3
    bundle_p = pathlib.Path(argv[1])
    seeds_p = HERE / "original_seeds.json"
    raw_p = None
    streams_p = None
    pub_p = None
    i = 2
    while i < len(argv):
        if argv[i] == "--streams" and i + 1 < len(argv):
            streams_p = pathlib.Path(argv[i + 1]); i += 2
        elif argv[i] == "--authority-pub" and i + 1 < len(argv):
            pub_p = pathlib.Path(argv[i + 1]); i += 2
        elif argv[i] == "--original-seeds" and i + 1 < len(argv):
            seeds_p = pathlib.Path(argv[i + 1]); i += 2
        elif argv[i] == "--raw-data" and i + 1 < len(argv):
            raw_p = pathlib.Path(argv[i + 1]); i += 2
        else:
            i += 1
    if not bundle_p.is_file():
        print("INVALID: bundle not found", file=sys.stderr)
        return 3
    try:
        bundle = json.loads(bundle_p.read_text())
    except Exception as e:
        print(f"INVALID: unparseable bundle ({e})", file=sys.stderr)
        return 3
    try:
        original = set(json.loads(seeds_p.read_text())["seeds"])
    except Exception as e:
        print(f"INVALID: cannot load original seeds ({e})", file=sys.stderr)
        return 3
    streams = json.loads(streams_p.read_text()) if streams_p else None
    out = check(bundle, original, raw_p, streams=streams, authority_pub=pub_p)
    print(json.dumps(out, indent=1))
    return {"REPLICATED": 0, "PARTIAL": 1, "FAILED": 2, "INVALID": 3}[out["verdict"]]


if __name__ == "__main__":
    sys.exit(main(sys.argv))
