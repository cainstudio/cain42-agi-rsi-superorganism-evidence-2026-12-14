#!/usr/bin/env python3
"""Seal the RSI-PRIM-31 evidence package. Integrity only."""
from __future__ import annotations

import hashlib
import json
import pathlib
import subprocess
import time

HERE = pathlib.Path(__file__).resolve().parent
KEY = pathlib.Path("/root/.cain-meta-evo-ed25519.pem")
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"

ALLOW = [
    "PRIM31_PREREGISTRATION.json", "PRIM31_PREREGISTRATION.tsq",
    "PRIM31_PREREGISTRATION.tsr", "PRIM31_RESULTS.json", "PRIM31_ROWS.json",
    "PRIM31_GATE_TABLE.json", "PRIM31_REPORT.md", "PUBLIC_DISCLOSURE.md",
    "PRIM31_EVIDENCE_LEDGER.json", "verify_prim31_offline.py", "VERIFY_LOG.txt",
    "TAMPER_TEST_RESULTS.json",
]


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def merkle(hexes):
    lv = [hashlib.sha256(b"\x00" + bytes.fromhex(h)).digest() for h in hexes]
    while len(lv) > 1:
        lv = [hashlib.sha256(b"\x01" + lv[i] + lv[i + 1]).digest()
              if i + 1 < len(lv) else lv[i] for i in range(0, len(lv), 2)]
    return lv[0].hex()


def main():
    missing = [f for f in ALLOW if not (HERE / f).exists()]
    if missing:
        raise SystemExit(f"missing: {missing}")
    pub = subprocess.run(["openssl", "pkey", "-in", str(KEY), "-pubout"],
                         capture_output=True, text=True, check=True).stdout
    (HERE / "SIGNING_PUBLIC_KEY.pem").write_text(pub)
    entries = [{"path": f, "bytes": (HERE / f).stat().st_size, "sha256": sha(HERE / f)}
               for f in ALLOW]
    root = merkle([e["sha256"] for e in entries])
    now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    manifest = {
        "schema": "cain42.rfc6962_merkle_manifest.v1",
        "generated_at": now, "organization": "FIRME AI CORPORATION", "status_line": STATUS,
        "study_dir": HERE.name, "file_count": len(entries), "merkle_root": root,
        "key_disclosure": ("Internal FIRME AI CORPORATION Ed25519 key. NOT an external CA "
                           "signature and NOT a statement that the scientific claims are true."),
        "files": entries,
    }
    mp = HERE / "MERKLE_MANIFEST.json"
    mp.write_text(json.dumps(manifest, indent=1) + "\n")
    sig = HERE / "MERKLE_MANIFEST.json.sig"
    subprocess.run(["openssl", "pkeyutl", "-sign", "-rawin", "-inkey", str(KEY),
                    "-in", str(mp), "-out", str(sig)], check=True)
    v = subprocess.run(["openssl", "pkeyutl", "-verify", "-pubin", "-inkey",
                        str(HERE / "SIGNING_PUBLIC_KEY.pem"), "-rawin", "-in", str(mp),
                        "-sigfile", str(sig)], capture_output=True, text=True)
    verified = v.returncode == 0 and "Signature Verified Successfully" in (v.stdout + v.stderr)
    if not verified:
        raise SystemExit("signature verify failed")
    log = {
        "schema": "cain42.publication_log.v1", "generated_at": now, "status_line": STATUS,
        "directory": HERE.name, "sealed_files": len(entries), "merkle_root": root,
        "signature_verified_locally": verified,
        "prereg_payload_sha256": "f5a8c525e5d3e3f548bdc5c1753ffe9944dbf418c3d365d15cb612c153e57ffe",
        "external_replications": 0, "external_review": "NOT OBTAINED",
        "verdict": "COVERAGE_THIRD_ORDER_NOT_SUPPORTED",
        "note": ("Negative confirmatory result preserved. 0/50 coverage candidates eligible; "
                 "fallback to default; sub-invention trigger 48/48 at 1.11x flat cost. "
                 "No external replication. No AGI/RSI upgrade."),
    }
    (HERE / "PUBLICATION_LOG.json").write_text(json.dumps(log, indent=1) + "\n")
    all_files = sorted(p for p in HERE.iterdir() if p.is_file() and p.name != "SHA256SUMS.txt")
    (HERE / "SHA256SUMS.txt").write_text("".join(f"{sha(p)}  {p.name}\n" for p in all_files))
    print("sealed", HERE.name, len(entries), "files; merkle", root[:16], "sig", verified)


if __name__ == "__main__":
    main()
