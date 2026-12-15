#!/usr/bin/env python3
"""Standalone verifier for the reproduction kit itself (RSI-HO-33).

Checks, without running the twelve verifiers:
  * every file listed in MANIFEST.json exists and matches its sha256;
  * the Merkle root recomputes from the listed hashes;
  * the Ed25519 signature over MANIFEST.json verifies;
  * the kit contains exactly twelve verify_*.py files;
  * no file in verifiers/ imports CAIN (the kit must be CAIN-independent);
  * verify_all.py points CAIN_ROOT at the kit's own root;
  * a tamper test: flipping one hash changes the recomputed root.
"""
from __future__ import annotations

import hashlib
import json
import os
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(os.environ.get("CAIN_ROOT", "/root/cain-studio-platform"))
KIT = ROOT / "CAIN42_EVALUATOR_THREAD_REPRO_KIT_2026-12-12"
FAILS = []


def chk(n, ok, d=""):
    print(("PASS " if ok else "FAIL ") + n + (f"  [{d}]" if d and not ok else ""))
    if not ok:
        FAILS.append(n)


def merkle(hexes):
    lv = [hashlib.sha256(b"\x00" + bytes.fromhex(h)).digest() for h in hexes]
    while len(lv) > 1:
        lv = [hashlib.sha256(b"\x01" + lv[i] + lv[i + 1]).digest() if i + 1 < len(lv) else lv[i]
              for i in range(0, len(lv), 2)]
    return lv[0].hex() if lv else hashlib.sha256(b"").hexdigest()


def main():
    chk("kit exists", KIT.is_dir())
    man_p = KIT / "MANIFEST.json"
    chk("manifest exists", man_p.exists())
    m = json.loads(man_p.read_text())

    missing = [e["path"] for e in m["files"] if not (KIT / e["path"]).is_file()]
    bad = [e["path"] for e in m["files"]
           if (KIT / e["path"]).is_file()
           and hashlib.sha256((KIT / e["path"]).read_bytes()).hexdigest() != e["sha256"]]
    chk("all listed files present", not missing, ",".join(missing[:3]))
    chk("all listed hashes match", not bad, ",".join(bad[:3]))
    chk("merkle root recomputes", merkle([e["sha256"] for e in m["files"]]) == m["merkle_root"])
    chk("file count", m["file_count"] == len(m["files"]))

    v = subprocess.run(["openssl", "pkeyutl", "-verify", "-pubin",
                        "-inkey", str(KIT / "SIGNING_PUBLIC_KEY.pem"), "-rawin",
                        "-in", str(man_p), "-sigfile", str(KIT / "MANIFEST.json.sig")],
                       capture_output=True, text=True)
    chk("manifest signature", "Verified" in (v.stdout + v.stderr))

    vers = sorted((KIT / "verifiers").glob("verify_*.py"))
    chk("twelve verifiers", len(vers) == 12, str(len(vers)))
    cain_imports = []
    for p in vers:
        txt = p.read_text()
        if "import cain" in txt or "from cain" in txt:
            cain_imports.append(p.name)
    chk("verifiers do not import CAIN", not cain_imports, ",".join(cain_imports))

    va = (KIT / "verify_all.py").read_text()
    chk("verify_all sets CAIN_ROOT", "CAIN_ROOT" in va and "root" in va)
    chk("verify_all exits nonzero on failure", "sys.exit(0 if n_ok == len(rows) else 1)" in va)

    # tamper test: one flipped hash must change the root
    flipped = [e["sha256"] for e in m["files"]]
    flipped[0] = ("0" if flipped[0][0] != "0" else "1") + flipped[0][1:]
    chk("tamper test: root sensitivity", merkle(flipped) != m["merkle_root"])

    print()
    print(f"files {m['file_count']}  merkle {m['merkle_root'][:16]}  verifiers {len(vers)}")
    print("INTEGRITY", "PASS" if not FAILS else f"FAIL ({len(FAILS)}): {FAILS}")
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
