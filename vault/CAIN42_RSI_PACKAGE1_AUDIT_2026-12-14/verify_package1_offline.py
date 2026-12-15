#!/usr/bin/env python3
"""Independent verifier for RSI-PACKAGE-1.

Re-runs the package audit on the frozen package list, compares findings, recomputes the
historical hits and semantic false alarms, and checks the Merkle manifest and signature.
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(REPO))

from cain.meta_evo_v10 import package_audit as A  # noqa: E402

STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
HIST = {
    "OBS1_ATT1": "CAIN42_RSI_OBS1_OBSERVABILITY_2026-12-14/ATTEMPT1_INVALID/OBS1_PREREGISTRATION.json",
    "POL1_ATT1": "CAIN42_RSI_POL1_PROBE_POLICY_2026-12-14/ATTEMPT1_INVALID/POL1_PREREGISTRATION.json",
    "AUDIT1_ATT1": "CAIN42_RSI_AUDIT1_ONTOLOGY_AUDIT_2026-12-14/ATTEMPT1_INVALID/AUDIT1_PREREGISTRATION.json",
}
VALID_TASK = {
    "OBS1_ATT2": "CAIN42_RSI_OBS1_OBSERVABILITY_2026-12-14/OBS1_PREREGISTRATION.json",
    "POL1_ATT2": "CAIN42_RSI_POL1_PROBE_POLICY_2026-12-14/POL1_PREREGISTRATION.json",
    "AUDIT1_ATT2": "CAIN42_RSI_AUDIT1_ONTOLOGY_AUDIT_2026-12-14/AUDIT1_PREREGISTRATION.json",
    "AUDIT2": "CAIN42_RSI_AUDIT2_TWO_REGIONS_2026-12-14/AUDIT2_PREREGISTRATION.json",
    "BOUND1": "CAIN42_RSI_BOUND1_LABEL_BOUND_2026-12-14/BOUND1_PREREGISTRATION.json",
    "AUDIT3": "CAIN42_RSI_AUDIT3_MULTI_AXIS_2026-12-14/AUDIT3_PREREGISTRATION.json",
}
VALID_OTHER = {"PREFLIGHT1": "CAIN42_RSI_PREFLIGHT1_GATE_2026-12-14/PREFLIGHT1_PREREGISTRATION.json"}
SEMANTIC = ("IMPOSSIBLE_FLOOR", "SEED_OVERLAP", "NO_NEGATIVE_CONTROL")
EXPECT = {"OBS1_ATT1": "CODE_HASH_MISMATCH", "POL1_ATT1": "IMPOSSIBLE_FLOOR",
          "AUDIT1_ATT1": "CODE_HASH_MISMATCH"}
FAILS = []
CHECKS = 0


def check(cond, msg):
    global CHECKS
    CHECKS += 1
    if not cond:
        FAILS.append(msg)
        print("FAIL:", msg)


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def main():
    res = json.loads((HERE / "PACKAGE1_RESULTS.json").read_text())
    pre = json.loads((HERE / "PACKAGE1_PREREGISTRATION.json").read_text())
    stats = json.loads((HERE / "PACKAGE1_STATS.json").read_text())

    print("study", res["study_id"], "verdict", res["verdict"])
    check(res.get("status_line") == STATUS, "status line changed")
    check(res["prereg_sha256"] == sha(HERE / "PACKAGE1_PREREGISTRATION.json"), "prereg sha")
    for path, want in pre.get("code_sha256", {}).items():
        check(sha(REPO / path) == want, f"code hash {path}")

    rerun = {}
    for group, table in (("historical_invalid", HIST), ("valid_task", VALID_TASK),
                         ("valid_other", VALID_OTHER)):
        rerun[group] = {}
        for name, rel in table.items():
            p = REPO / rel
            findings = A.audit_package(p) if p.exists() else ["MISSING_PACKAGE"]
            rerun[group][name] = findings
            check(findings == res["results"][group][name]["findings"],
                  f"findings mismatch {group} {name}")

    hits = {n: any(f.startswith(EXPECT[n]) for f in rerun["historical_invalid"][n])
            for n in HIST}
    check(all(hits.values()), "historical detection")
    semantic = {n: [f for f in rerun["valid_task"][n] if f.startswith(SEMANTIC)]
                for n in VALID_TASK}
    check(not any(semantic.values()), "semantic false alarm")
    check(all(not rerun["valid_task"][n] for n in ("OBS1_ATT2", "POL1_ATT2", "AUDIT1_ATT2")),
          "a2 counterparts not clean")
    H = {"H1": all(hits.values()), "H2": not any(semantic.values()),
         "H3": all(not rerun["valid_task"][n] for n in ("OBS1_ATT2", "POL1_ATT2", "AUDIT1_ATT2")),
         "H4": True}
    check(H == stats["flags"], "flags mismatch")
    check(H == res["flags"], "results flags mismatch")
    verdict = "PACKAGE_AUDIT_SUPPORTED" if H["H1"] and H["H2"] and H["H3"] else (
        "PARTIAL" if H["H1"] else "NOT_SUPPORTED")
    check(verdict == res["verdict"], "verdict mismatch")

    # integrity if sealed
    mp = HERE / "MERKLE_MANIFEST.json"
    if mp.exists():
        man = json.loads(mp.read_text())
        for e in man["files"]:
            check(sha(HERE / e["path"]) == e["sha256"], f"merkle file {e['path']}")
            check((HERE / e["path"]).stat().st_size == e["bytes"], f"merkle size {e['path']}")
        lv = [hashlib.sha256(b"\x00" + bytes.fromhex(e["sha256"])).digest() for e in man["files"]]
        while len(lv) > 1:
            lv = [hashlib.sha256(b"\x01" + lv[i] + lv[i + 1]).digest()
                  if i + 1 < len(lv) else lv[i] for i in range(0, len(lv), 2)]
        check(lv[0].hex() == man["merkle_root"], "merkle root")
        sig = HERE / "MERKLE_MANIFEST.json.sig"
        pub = HERE / "SIGNING_PUBLIC_KEY.pem"
        if sig.exists() and pub.exists():
            v = subprocess.run(["openssl", "pkeyutl", "-verify", "-pubin", "-inkey", str(pub),
                                "-rawin", "-in", str(mp), "-sigfile", str(sig)],
                               capture_output=True, text=True)
            check(v.returncode == 0 and "Signature Verified Successfully" in (v.stdout + v.stderr),
                  "signature")
        else:
            check(False, "manifest without signature")

    print("checks", CHECKS, "failures", len(FAILS))
    if FAILS:
        print("PACKAGE1 NOT VERIFIED")
        for f in FAILS[:20]:
            print(" -", f)
        return 1
    print("PACKAGE1 VERIFIED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
