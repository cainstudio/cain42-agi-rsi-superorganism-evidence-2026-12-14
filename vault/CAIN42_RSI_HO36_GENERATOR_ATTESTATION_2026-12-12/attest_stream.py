#!/usr/bin/env python3
"""Signed stream allocation for the task generator (RSI-HO-36).

Independence cannot be proved from a self-declared seed list: an attacker can
shift every seed by one and produce a bundle that looks fresh. The strongest
achievable mechanism is an **authority-issued allocation**: the generator
authority signs a (generator id, version, index range, stream root) tuple, and a
replication must carry an attestation whose signed range is disjoint from every
attested original range.

What this buys: an adjacent-seed submission either reuses the original range
(overlap -> INVALID) or fabricates a disjoint range (signature -> INVALID).
What it cannot buy: a colluding or careless authority, or a forged-but-valid
allocation. Independence is therefore a governance act, not a hash.

Usage:
    python3 attest_stream.py issue --gen-id G --version V --start N --seeds-json f --out att.json --sig-out sig.hex
    python3 attest_stream.py verify att.json sig.hex
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent


def commitment(gen_id: str, version: str, index: int, seed: int) -> str:
    return hashlib.sha256(f"{gen_id}|{version}|{index}|{seed}".encode()).hexdigest()


def stream_root(gen_id: str, version: str, start: int, seeds: list[int]) -> str:
    hs = [commitment(gen_id, version, start + i, s) for i, s in enumerate(seeds)]
    lv = [hashlib.sha256(b"\x00" + bytes.fromhex(h)).digest() for h in hs]
    while len(lv) > 1:
        lv = [hashlib.sha256(b"\x01" + lv[i] + lv[i + 1]).digest() if i + 1 < len(lv) else lv[i]
              for i in range(0, len(lv), 2)]
    return lv[0].hex() if lv else hashlib.sha256(b"").hexdigest()


def canonical(att: dict) -> bytes:
    return json.dumps(att, sort_keys=True, separators=(",", ":")).encode()


def sign(att: dict, priv: pathlib.Path) -> str:
    with tempfile.NamedTemporaryFile(delete=False) as f:
        f.write(canonical(att))
        msg = f.name
    sigp = msg + ".sig"
    subprocess.run(["openssl", "pkeyutl", "-sign", "-inkey", str(priv), "-rawin",
                    "-in", msg, "-out", sigp], check=True, capture_output=True)
    sig = pathlib.Path(sigp).read_bytes().hex()
    pathlib.Path(msg).unlink(missing_ok=True)
    pathlib.Path(sigp).unlink(missing_ok=True)
    return sig


def verify(att: dict, sig_hex: str, pub: pathlib.Path) -> bool:
    with tempfile.NamedTemporaryFile(delete=False) as f:
        f.write(canonical(att))
        msg = f.name
    sigp = msg + ".sig"
    pathlib.Path(sigp).write_bytes(bytes.fromhex(sig_hex))
    r = subprocess.run(["openssl", "pkeyutl", "-verify", "-pubin", "-inkey", str(pub),
                        "-rawin", "-in", msg, "-sigfile", sigp], capture_output=True, text=True)
    pathlib.Path(msg).unlink(missing_ok=True)
    pathlib.Path(sigp).unlink(missing_ok=True)
    return "Verified" in (r.stdout + r.stderr)


def issue(gen_id: str, version: str, start: int, seeds: list[int], priv: pathlib.Path) -> tuple[dict, str]:
    att = {"schema": "cain42.stream_attestation.v1", "generator_id": gen_id,
           "generator_version": version, "start_index": start, "count": len(seeds),
           "stream_root": stream_root(gen_id, version, start, seeds)}
    return att, sign(att, priv)


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    i = sub.add_parser("issue")
    i.add_argument("--gen-id", required=True)
    i.add_argument("--version", required=True)
    i.add_argument("--start", type=int, required=True)
    i.add_argument("--seeds-json", required=True)
    i.add_argument("--priv", default="/root/.cain-ho10-ho11-ed25519.pem")
    i.add_argument("--out", required=True)
    i.add_argument("--sig-out", required=True)
    v = sub.add_parser("verify")
    v.add_argument("att")
    v.add_argument("sig")
    v.add_argument("--pub", default=str(HERE / "authority_pub.pem"))
    a = ap.parse_args(argv)

    if a.cmd == "issue":
        seeds = json.loads(pathlib.Path(a.seeds_json).read_text())
        if isinstance(seeds, dict):
            seeds = seeds["seeds"]
        att, sig = issue(a.gen_id, a.version, a.start, seeds, pathlib.Path(a.priv))
        pathlib.Path(a.out).write_text(json.dumps(att, indent=1) + "\n")
        pathlib.Path(a.sig_out).write_text(sig + "\n")
        print("attested", att["generator_id"], "range", att["start_index"], "+", att["count"],
              "root", att["stream_root"][:16])
        return 0
    att = json.loads(pathlib.Path(a.att).read_text())
    sig = pathlib.Path(a.sig).read_text().strip()
    ok = verify(att, sig, pathlib.Path(a.pub))
    print("ATTESTATION", "VALID" if ok else "INVALID")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
