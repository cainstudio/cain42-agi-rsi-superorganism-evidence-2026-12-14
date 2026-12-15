#!/usr/bin/env python3
"""Standalone verifier for the cross-thread audit. Zero CAIN imports; python3 -I.
Re-reads each source file and checks every quoted metric."""
from __future__ import annotations
import hashlib, json, pathlib, sys
PKG = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent
REPO = PKG.parent
AUDIT = json.loads((PKG / "CROSS_THREAD_AUDIT.json").read_text())
FAILS = []


def chk(n, ok, d=""):
    print(("PASS " if ok else "FAIL ") + n + (f"  {d}" if d else ""))
    if not ok: FAILS.append(n)


def get(d, path):
    cur = d
    for part in path.split("."):
        cur = cur[part]
    return cur


def main():
    total = 0
    for e in AUDIT["entries"]:
        src = REPO / e["source"]
        chk(f"source exists {e['id']}", src.exists(), str(src))
        if not src.exists(): continue
        d = json.loads(src.read_text())
        for m in e["metrics"]:
            total += 1
            v = get(d, m["key"])
            ok = (abs(float(v) - float(m["expected"])) <= 1e-5
                  if isinstance(v, (int, float)) else v == m["expected"])
            chk(f"{e['id']} {m['key']}", ok, f"got {v}")
    chk("verified count", AUDIT["verified_metrics"] == total, f"{AUDIT['verified_metrics']} == {total}")
    chk("no recorded failures", AUDIT["failures"] == [])
    payload = {"schema": "cain42.rsi.cross_thread_audit.verification.v1",
               "audit_sha256": hashlib.sha256((PKG / "CROSS_THREAD_AUDIT.json").read_bytes()).hexdigest(),
               "metrics_checked": total,
               "integrity": "PASS" if not FAILS else "FAIL", "fails": FAILS}
    (PKG / "CROSS_THREAD_AUDIT_VERIFICATION.json").write_text(json.dumps(payload, indent=1) + "\n")
    print("INTEGRITY", payload["integrity"])
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
