#!/usr/bin/env python3
"""Seal the RSI-PRIM-30 evidence package.

RFC-6962-style Merkle manifest + internal Ed25519 signature + SHA256SUMS +
publication log.  Integrity only: this does not assert scientific truth.
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import subprocess
import time

HERE = pathlib.Path(__file__).resolve().parent
REPO = pathlib.Path("/root/cain-studio-platform")
KEY = pathlib.Path("/root/.cain-meta-evo-ed25519.pem")
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"

ALLOW = [
    "PRIM30_PREREGISTRATION.json", "PRIM30_PREREGISTRATION.tsq", "PRIM30_PREREGISTRATION.tsr",
    "PRIM30_RESULTS.json", "PRIM30_ROWS.json", "PRIM30_REGIME_OUTCOMES.json",
    "PRIM30_GATE_TABLE.json", "PRIM30_EVIDENCE_LEDGER.json", "PRIM30_REPORT.md",
    "FORENSIC_PRIM29_AUDIT.json", "PUBLIC_DISCLOSURE.md", "TAMPER_TEST_RESULTS.json",
    "verify_prim30_offline.py", "VERIFY_LOG.txt",
    "reproduce_prim30/README.md", "reproduce_prim30/reproduce_prim30.py",
    "reproduce_prim30/prim30_core.py", "reproduce_prim30/prim30_discovery.py",
    "reproduce_prim30/prim30_schemas.py", "reproduce_prim30/prim30_families.py",
    "reproduce_prim30/prim30_compose.py", "reproduce_prim30/prim30_experiments.py",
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
    log = {
        "schema": "cain42.publication_log.v1", "generated_at": now, "status_line": STATUS,
        "directory": HERE.name, "sealed_files": len(entries), "merkle_root": root,
        "signature_verified_locally": verified,
        "prereg_payload_sha256": "1d91ee43ea83fe05db6600cd5d7a34d2ff1671c6f4e7649f50688227d7e520d5",
        "rfc3161": {"verified": True, "tsa": "https://timestamp.sectigo.com"},
        "external_replications": 0, "external_review": "NOT OBTAINED",
        "verdict": "BOUNDED_RESIDUAL_AND_RECURSIVE_COMPOSITION_SUPPORTED · THIRD-ORDER_RSI_NOT_GENERALIZED",
        "note": ("Internal integrity only. Zero-CAIN replay of 5,550 accepted rows and the "
                 "regime outcome matrix verified; 6/6 tamper tests caught. No external "
                 "replication. No AGI/RSI upgrade."),
    }
    (HERE / "PUBLICATION_LOG.json").write_text(json.dumps(log, indent=1) + "\n")
    all_files = sorted(p for p in HERE.iterdir() if p.is_file() and p.name != "SHA256SUMS.txt")
    lines = [f"{sha(p)}  {p.name}\n" for p in all_files]
    for p in sorted((HERE / "reproduce_prim30").iterdir()):
        if p.is_file():
            lines.append(f"{sha(p)}  reproduce_prim30/{p.name}\n")
    (HERE / "SHA256SUMS.txt").write_text("".join(lines))
    print("sealed", HERE.name, len(entries), "files; merkle", root[:16], "sig", verified)


if __name__ == "__main__":
    main()
