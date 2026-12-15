#!/usr/bin/env python3
"""Seal the supplementary confound-control package (Merkle + Ed25519 + SHA256SUMS)."""
import hashlib, json, pathlib, subprocess, time

HERE = pathlib.Path(__file__).resolve().parent
KEY = pathlib.Path("/root/.cain-meta-evo-ed25519.pem")
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
ALLOW = ["REPORT.md", "CONTROL_RESULTS.json", "run_control.py"]


def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()


def merkle(hs):
    lv = [hashlib.sha256(b"\x00" + bytes.fromhex(h)).digest() for h in hs]
    while len(lv) > 1:
        lv = [hashlib.sha256(b"\x01" + lv[i] + lv[i + 1]).digest() if i + 1 < len(lv) else lv[i]
              for i in range(0, len(lv), 2)]
    return lv[0].hex()


pub = subprocess.run(["openssl", "pkey", "-in", str(KEY), "-pubout"],
                     capture_output=True, text=True, check=True).stdout
(HERE / "SIGNING_PUBLIC_KEY.pem").write_text(pub)
entries = [{"path": f, "bytes": (HERE / f).stat().st_size, "sha256": sha(HERE / f)} for f in ALLOW]
root = merkle([e["sha256"] for e in entries])
now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
man = {"schema": "cain42.rfc6962_merkle_manifest.v1", "generated_at": now,
       "organization": "FIRME AI CORPORATION", "status_line": STATUS, "study_dir": HERE.name,
       "file_count": len(entries), "merkle_root": root,
       "key_disclosure": "Internal FIRME AI CORPORATION Ed25519 key; integrity, not truth.",
       "files": entries}
mp = HERE / "MERKLE_MANIFEST.json"
mp.write_text(json.dumps(man, indent=1) + "\n")
sig = HERE / "MERKLE_MANIFEST.json.sig"
subprocess.run(["openssl", "pkeyutl", "-sign", "-rawin", "-inkey", str(KEY), "-in", str(mp),
                "-out", str(sig)], check=True)
v = subprocess.run(["openssl", "pkeyutl", "-verify", "-pubin", "-inkey",
                    str(HERE / "SIGNING_PUBLIC_KEY.pem"), "-rawin", "-in", str(mp),
                    "-sigfile", str(sig)], capture_output=True, text=True)
ok = v.returncode == 0 and "Signature Verified Successfully" in (v.stdout + v.stderr)
if not ok:
    raise SystemExit("sig failed")
allf = sorted(p for p in HERE.iterdir() if p.is_file() and p.name != "SHA256SUMS.txt")
(HERE / "SHA256SUMS.txt").write_text("".join(f"{sha(p)}  {p.name}\n" for p in allf))
print("sealed", HERE.name, len(entries), "files; merkle", root[:16], "sig", ok)
