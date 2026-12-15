#!/usr/bin/env python3
"""Verify the reproduction kit runs deterministically and matches EXPECTED_OUTPUT.
Zero CAIN imports; Python stdlib only. This is internal validation, not
external replication."""
from __future__ import annotations
import hashlib, json, pathlib, subprocess, sys, tempfile
PKG = pathlib.Path(__file__).resolve().parent
FAILS = []


def chk(n, ok, d=""):
    print(("PASS " if ok else "FAIL ") + n + (f"  {d}" if d else ""))
    if not ok: FAILS.append(n)


def main():
    expected = json.loads((PKG / "EXPECTED_OUTPUT.json").read_text())
    with tempfile.TemporaryDirectory() as td:
        out = pathlib.Path(td) / "out.json"
        r = subprocess.run([sys.executable, "-I", str(PKG / "active_probe_repro.py"),
                            "--out", str(out)], capture_output=True, text=True)
        chk("kit exits 0", r.returncode == 0, r.stderr[:200])
        chk("kit wrote output", out.exists())
        if not out.exists():
            return 1
        got = json.loads(out.read_text())
    chk("schema", got.get("schema") == expected["schema"])
    chk("trials", got.get("trials") == expected["trials"])
    for k, v in expected["success"].items():
        chk(f"success {k}", abs(got["success"][k] - v) <= 1e-6, f"{got['success'][k]} vs {v}")
    chk("claim reproduced", got.get("claim") == expected["claim"])
    chk("checks reproduced", got.get("checks") == expected["checks"])
    chk("kit passed", got.get("passed") is True)
    payload = {"schema": "cain42.external_repro.kit_verification.v1",
               "expected_sha256": hashlib.sha256((PKG / "EXPECTED_OUTPUT.json").read_bytes()).hexdigest(),
               "kit_sha256": hashlib.sha256((PKG / "active_probe_repro.py").read_bytes()).hexdigest(),
               "integrity": "PASS" if not FAILS else "FAIL", "fails": FAILS,
               "external_replication_status": "0 (not attempted by an unaffiliated party)"}
    (PKG / "KIT_VERIFICATION.json").write_text(json.dumps(payload, indent=1) + "\n")
    print("INTEGRITY", payload["integrity"])
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
