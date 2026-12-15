#!/usr/bin/env python3
"""Seal the RSI-AUDIT-1 evidence package.

RFC-6962 Merkle manifest, Ed25519 signature, SHA256SUMS and a publication log.  Integrity
only: this does not assert scientific truth, external review or replication.
"""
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
    "AUDIT1_PREREGISTRATION.json", "AUDIT1_PREREGISTRATION.tsq", "AUDIT1_PREREGISTRATION.tsr",
    "AUDIT1_RESULTS.json", "AUDIT1_STATS.json", "REPORT.md",
    "run_audit1.py", "verify_audit1_offline.py", "VERIFY_LOG.txt",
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
        "key_disclosure": ("Signed with an internal FIRME AI CORPORATION Ed25519 key "
                           "(SIGNING_PUBLIC_KEY.pem). NOT an external CA signature and NOT a "
                           "statement that the scientific claims are true."),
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
        raise SystemExit(f"signature verification failed: {v.stdout}{v.stderr}")
    all_files = sorted(p for p in HERE.iterdir() if p.is_file() and p.name != "SHA256SUMS.txt")
    (HERE / "SHA256SUMS.txt").write_text("".join(f"{sha(p)}  {p.name}\n" for p in all_files))
    code = {rel: sha(pathlib.Path("/root/cain-studio-platform") / rel) for rel in (
        "cain/meta_evo_v10/ontology_audit.py",
        "cain/meta_evo_v10/label_bound.py",
        "cain/meta_evo_v10/observability_limit.py",
        "cain/meta_evo_v10/probe_policy.py",
        "CAIN42_RSI_AUDIT1_ONTOLOGY_AUDIT_2026-12-14/run_audit1.py",
        "CAIN42_RSI_AUDIT1_ONTOLOGY_AUDIT_2026-12-14/verify_audit1_offline.py",
    )}
    log = {
        "schema": "cain42.publication_log.v1", "generated_at": now, "status_line": STATUS,
        "directory": HERE.name, "sealed_files": len(entries), "merkle_root": root,
        "signature_verified_locally": verified, "code_hashes": code,
        "external_replications": 0, "external_review": "NOT OBTAINED",
        "note": ("Internal integrity only. No external replication. No AGI/RSI upgrade. "
                 "The audit is a safety/refusal mechanism, not a solver for undeclared types."),
    }
    (HERE / "PUBLICATION_LOG.json").write_text(json.dumps(log, indent=1) + "\n")
    print("sealed", HERE.name, len(entries), "files; merkle", root[:16], "sig", verified)


if __name__ == "__main__":
    main()
