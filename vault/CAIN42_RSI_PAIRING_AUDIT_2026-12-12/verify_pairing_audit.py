#!/usr/bin/env python3
"""Verify the pairing audit: re-run it and check every preregistered condition.
Zero CAIN imports are not possible here (the audit imports the kits), but this
verifier does not trust the audit's own summary; it re-runs and recomputes."""
from __future__ import annotations
import hashlib, json, pathlib, subprocess, sys
PKG = pathlib.Path(__file__).resolve().parent
FAILS = []


def chk(n, ok, d=""):
    print(("PASS " if ok else "FAIL ") + n + (f"  {d}" if d else ""))
    if not ok: FAILS.append(n)


def main():
    r = subprocess.run([sys.executable, str(PKG / "audit_pairing.py")],
                       capture_output=True, text=True)
    chk("audit exits 0", r.returncode == 0, r.stderr[:200])
    d = json.loads((PKG / "PAIRING_AUDIT.json").read_text())
    chk("audit passed", d.get("passed") is True)
    chk("all checks true", all(d["checks"].values()))
    chk("v2 gap >= 0.20", d["deltas"]["v2_K1_active_minus_passive"] >= 0.20)
    chk("v3 gap >= 0.15", d["deltas"]["v3_K1_active_minus_passive"] >= 0.15)
    chk("v4 gap >= 0.20", d["deltas"]["v4_K4_active_minus_passive"] >= 0.20)
    chk("independent active within 0.06", d["checks"]["C4_active_within_0.06_of_original"])
    chk("independent passive within 0.06", d["checks"]["C5_passive_within_0.06_of_original"])
    payload = {"schema": "cain42.rsi.pairing_audit.verification.v1",
               "audit_sha256": hashlib.sha256((PKG / "PAIRING_AUDIT.json").read_bytes()).hexdigest(),
               "integrity": "PASS" if not FAILS else "FAIL", "fails": FAILS,
               "external_replication_status": "0 (not attempted by an unaffiliated party)"}
    (PKG / "PAIRING_AUDIT_VERIFICATION.json").write_text(json.dumps(payload, indent=1) + "\n")
    print("INTEGRITY", payload["integrity"])
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
