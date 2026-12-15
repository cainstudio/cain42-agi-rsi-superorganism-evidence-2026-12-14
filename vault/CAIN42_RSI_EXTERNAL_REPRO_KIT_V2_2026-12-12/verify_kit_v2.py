#!/usr/bin/env python3
"""Verify kit v2 deterministically and check all preregistered predictions.
Zero CAIN imports; stdlib only. Internal validation, not external replication."""
from __future__ import annotations
import hashlib, json, pathlib, subprocess, sys, tempfile
PKG = pathlib.Path(__file__).resolve().parent
FAILS = []


def chk(n, ok, d=""):
    print(("PASS " if ok else "FAIL ") + n + (f"  {d}" if d else ""))
    if not ok: FAILS.append(n)


def main():
    pred = json.loads((PKG / "PREDICTIONS.json").read_text())
    expected = json.loads((PKG / "EXPECTED_OUTPUT_V2.json").read_text())
    with tempfile.TemporaryDirectory() as td:
        out = pathlib.Path(td) / "out.json"
        r = subprocess.run([sys.executable, "-I", str(PKG / "active_probe_repro_v2.py"),
                            "--out", str(out)], capture_output=True, text=True)
        chk("kit exits 0", r.returncode == 0, r.stderr[:200])
        chk("kit wrote output", out.exists())
        if not out.exists():
            return 1
        got = json.loads(out.read_text())
    for k, v in expected["success"].items():
        chk(f"success {k}", abs(got["success"][k] - v) <= 1e-6, f"{got['success'][k]} vs {v}")
    for p in pred["predictions"]:
        key = f"{p['id']}_{p['claim'].split(' ')[0]}"
        # match by id prefix in the kit's prediction keys
        matches = [k for k in got["predictions"] if k.startswith(p["id"] + "_")]
        chk(f"prediction {p['id']} present", len(matches) == 1, str(matches))
        for m in matches:
            chk(f"prediction {p['id']} true", got["predictions"][m] is True, m)
    chk("kit passed", got.get("passed") is True)
    payload = {"schema": "cain42.external_repro.kit_verification.v2",
               "expected_sha256": hashlib.sha256((PKG / "EXPECTED_OUTPUT_V2.json").read_bytes()).hexdigest(),
               "kit_sha256": hashlib.sha256((PKG / "active_probe_repro_v2.py").read_bytes()).hexdigest(),
               "predictions_sha256": hashlib.sha256((PKG / "PREDICTIONS.json").read_bytes()).hexdigest(),
               "integrity": "PASS" if not FAILS else "FAIL", "fails": FAILS,
               "external_replication_status": "0 (not attempted by an unaffiliated party)"}
    (PKG / "KIT_V2_VERIFICATION.json").write_text(json.dumps(payload, indent=1) + "\n")
    print("INTEGRITY", payload["integrity"])
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
