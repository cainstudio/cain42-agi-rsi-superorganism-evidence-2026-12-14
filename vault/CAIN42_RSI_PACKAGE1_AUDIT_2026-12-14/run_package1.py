#!/usr/bin/env python3
"""RSI-PACKAGE-1 driver — package-level audit of historical invalid and valid preregistrations.

Historical invalid: OBS-1 attempt 1, POL-1 attempt 1, AUDIT-1 attempt 1.
Valid task packages: OBS-1 a2, POL-1 a2, AUDIT-1 a2, AUDIT-2, BOUND-1, AUDIT-3.
Other valid: PREFLIGHT-1 (non-task mutation benchmark).
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import sys
import time

REPO = pathlib.Path("/root/cain-studio-platform")
sys.path.insert(0, str(REPO))

from cain.meta_evo_v3.phase4_rsi_so2 import tsr_stamp  # noqa: E402
from cain.meta_evo_v10 import package_audit as A  # noqa: E402

OUT = REPO / "CAIN42_RSI_PACKAGE1_AUDIT_2026-12-14"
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
EXPECT = {
    "OBS1_ATT1": "CODE_HASH_MISMATCH",
    "POL1_ATT1": "IMPOSSIBLE_FLOOR",
    "AUDIT1_ATT1": "CODE_HASH_MISMATCH",
}


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def main():
    OUT.mkdir(exist_ok=True)
    pre_path = OUT / "PACKAGE1_PREREGISTRATION.json"
    if pre_path.exists():
        pre = json.loads(pre_path.read_text())
        psha = sha(pre_path)
        print("RESUMED", psha[:16], flush=True)
    else:
        pre = {
            "schema": "cain42.rsi_package1.preregistration.v1",
            "organization": "FIRME AI CORPORATION", "status_line": STATUS,
            "study_id": "RSI-PACKAGE-1-PREREG-AUDIT",
            "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "question": ("Can a package-level audit of pre-registrations detect the historical "
                         "invalid attempts from the preserved files, without false-alarming on "
                         "sealed valid packages?"),
            "packages": {"historical_invalid": HIST, "valid_task": VALID_TASK,
                         "valid_other": VALID_OTHER},
            "expected_findings": EXPECT,
            "checks": {"CODE_HASH_MISMATCH": "prereg hash differs from the current module",
                       "SEED_OVERLAP": "test and dev seeds intersect",
                       "IMPOSSIBLE_FLOOR": "full-mixture detection floor > 1 - no-error mass",
                       "NO_NEGATIVE_CONTROL": "no coincident/head control in the package"},
            "hypotheses": {
                "H1": "3/3 historical invalid packages are flagged, with the expected finding.",
                "H2": "0 semantic false alarms on the 6 valid task packages.",
                "H3": "The valid a2 counterparts of the historical studies are clean.",
                "H4": ("Context findings are reported and explained: BOUND1 module drift after "
                       "BOUND2 extended label_bound.py; PREFLIGHT1 is a non-task mutation "
                       "benchmark, so the negative-control check is not applicable."),
            },
            "decision": ("PACKAGE_AUDIT_SUPPORTED iff H1, H2, H3; PARTIAL if H1 but H2 fails; "
                         "else NOT_SUPPORTED.  H4 is a scope report."),
            "external_replications": 0, "model_calls": 0,
            "code_sha256": {"cain/meta_evo_v10/package_audit.py":
                            sha(REPO / "cain/meta_evo_v10/package_audit.py")},
        }
        pre_path.write_text(json.dumps(pre, indent=1) + "\n")
        ok, tsa = tsr_stamp(pre_path)
        psha = sha(pre_path)
        print("prereg", psha[:16], "rfc3161", ok, tsa, flush=True)

    results = {}
    for group, table in (("historical_invalid", HIST), ("valid_task", VALID_TASK),
                         ("valid_other", VALID_OTHER)):
        results[group] = {}
        for name, rel in table.items():
            p = REPO / rel
            findings = A.audit_package(p) if p.exists() else ["MISSING_PACKAGE"]
            results[group][name] = {"path": rel, "findings": findings,
                                    "semantic": [f for f in findings if f.startswith(SEMANTIC)],
                                    "provenance": [f for f in findings if f.startswith("CODE_HASH")]}

    hist_ok = {}
    for name, expect in EXPECT.items():
        fs = results["historical_invalid"][name]["findings"]
        hist_ok[name] = any(f.startswith(expect) for f in fs)
    h1 = all(hist_ok.values())
    valid_sem = {n: results["valid_task"][n]["semantic"] for n in VALID_TASK}
    h2 = all(not v for v in valid_sem.values())
    h3 = all(not results["valid_task"][n]["findings"]
             for n in ("OBS1_ATT2", "POL1_ATT2", "AUDIT1_ATT2"))
    other = {n: results["valid_other"][n] for n in VALID_OTHER}
    h4 = True  # context findings are reported, not counted as semantic false alarms
    H = {"H1": h1, "H2": h2, "H3": h3, "H4": h4}
    verdict = "PACKAGE_AUDIT_SUPPORTED" if h1 and h2 and h3 else ("PARTIAL" if h1 else "NOT_SUPPORTED")

    stats = {
        "schema": "cain42.rsi_package1.stats.v1",
        "study_id": "RSI-PACKAGE-1-PREREG-AUDIT",
        "historical": {n: {"findings": results["historical_invalid"][n]["findings"],
                           "expected": EXPECT[n], "hit": hist_ok[n]} for n in HIST},
        "valid_task": {n: results["valid_task"][n] for n in VALID_TASK},
        "valid_other": other,
        "historical_detection": f"{sum(hist_ok.values())}/{len(hist_ok)}",
        "semantic_false_alarms": sum(1 for v in valid_sem.values() if v),
        "valid_task_n": len(VALID_TASK),
        "flags": H,
    }
    res = {
        "schema": "cain42.rsi_package1.results.v1",
        "organization": "FIRME AI CORPORATION", "status_line": STATUS,
        "study_id": "RSI-PACKAGE-1-PREREG-AUDIT",
        "prereg_sha256": psha, "results": results, "stats": stats,
        "flags": H, "verdict": verdict,
        "external_replications": 0, "model_calls": 0,
    }
    (OUT / "PACKAGE1_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    (OUT / "PACKAGE1_STATS.json").write_text(json.dumps(stats, indent=1) + "\n")
    print(json.dumps(stats, indent=1))
    print("verdict", verdict, "flags", H)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
