#!/usr/bin/env python3
"""RSI-GATE-2 driver — key-agnostic two-layer gate.

Historical invalid: OBS-1 a1, POL-1 a1, AUDIT-1 a1.
Valid: 7 sealed packages.
Injected: clean, floor (renamed cost_A), stale_hash, no_log, seed_overlap, duplicate_seeds.
Code: four design mutations + clean reference.
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import shutil
import sys
import tempfile
import time

REPO = pathlib.Path("/root/cain-studio-platform")
sys.path.insert(0, str(REPO))

from cain.meta_evo_v3.phase4_rsi_so2 import tsr_stamp  # noqa: E402
from cain.meta_evo_v10 import package_audit_v3 as P  # noqa: E402
from cain.meta_evo_v10 import preflight_audit as C  # noqa: E402
from cain.meta_evo_v10 import preflight_mutants as M  # noqa: E402

OUT = REPO / "CAIN42_RSI_GATE2_KEYAGNOSTIC_2026-12-14"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
HIST = {
    "OBS1_ATT1": "CAIN42_RSI_OBS1_OBSERVABILITY_2026-12-14/ATTEMPT1_INVALID/OBS1_PREREGISTRATION.json",
    "POL1_ATT1": "CAIN42_RSI_POL1_PROBE_POLICY_2026-12-14/ATTEMPT1_INVALID/POL1_PREREGISTRATION.json",
    "AUDIT1_ATT1": "CAIN42_RSI_AUDIT1_ONTOLOGY_AUDIT_2026-12-14/ATTEMPT1_INVALID/AUDIT1_PREREGISTRATION.json",
}
VALID = {
    "OBS1_ATT2": "CAIN42_RSI_OBS1_OBSERVABILITY_2026-12-14/OBS1_PREREGISTRATION.json",
    "POL1_ATT2": "CAIN42_RSI_POL1_PROBE_POLICY_2026-12-14/POL1_PREREGISTRATION.json",
    "AUDIT1_ATT2": "CAIN42_RSI_AUDIT1_ONTOLOGY_AUDIT_2026-12-14/AUDIT1_PREREGISTRATION.json",
    "AUDIT2": "CAIN42_RSI_AUDIT2_TWO_REGIONS_2026-12-14/AUDIT2_PREREGISTRATION.json",
    "BOUND1": "CAIN42_RSI_BOUND1_LABEL_BOUND_2026-12-14/BOUND1_PREREGISTRATION.json",
    "AUDIT3": "CAIN42_RSI_AUDIT3_MULTI_AXIS_2026-12-14/AUDIT3_PREREGISTRATION.json",
    "PREFLIGHT1": "CAIN42_RSI_PREFLIGHT1_GATE_2026-12-14/PREFLIGHT1_PREREGISTRATION.json",
}
BASE = REPO / "CAIN42_RSI_POL1_PROBE_POLICY_2026-12-14"
REF = REPO / "cain/meta_evo_v10/preflight_reference.py"
DESIGN = {"RNG_INDEPENDENCE", "STATE_WIDTH", "METRIC_DENOMINATOR", "ARM_KEY"}
DEFECTS = ("floor", "stale_hash", "no_log", "seed_overlap", "duplicate_seeds")


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def variant(name):
    d = json.loads((BASE / "POL1_PREREGISTRATION.json").read_text())
    with_log = True
    if name == "floor":
        d["hypotheses"]["H2"] = "Fixed hedge: test-A detection >= 0.95."
    elif name == "stale_hash":
        d["code_sha256"]["cain/meta_evo_v10/probe_policy.py"] = "0" * 64
    elif name == "no_log":
        with_log = False
    elif name == "seed_overlap":
        d["sample"]["dev_seeds"].append(d["test_seeds"][0])
    elif name == "duplicate_seeds":
        d["test_seeds"].append(d["test_seeds"][0])
    elif name != "clean":
        raise ValueError(name)
    t = pathlib.Path(tempfile.mkdtemp())
    (t / "P.json").write_text(json.dumps(d))
    if with_log:
        shutil.copy(BASE / "PUBLICATION_LOG.json", t / "PUBLICATION_LOG.json")
    return t / "P.json"


def gate(pkg, code):
    pf = P.audit_package(pkg)
    cf = C.audit_source(code, "gate_code")
    fs = [f"PKG:{x}" for x in pf] + [f"CODE:{x}" for x in cf]
    return ("BLOCK" if fs else "PASS"), fs


def main():
    OUT.mkdir(exist_ok=True)
    pre_path = OUT / "GATE2_PREREGISTRATION.json"
    if pre_path.exists():
        psha = sha(pre_path)
        print("RESUMED", psha[:16], flush=True)
    else:
        pre = {
            "schema": "cain42.rsi_gate2.preregistration.v1",
            "organization": "FIRME AI CORPORATION", "status_line": STATUS,
            "study_id": "RSI-GATE-2-KEYAGNOSTIC",
            "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "question": ("Does a key-agnostic full-mixture detector close the GATE-1 floor miss and "
                         "pass a fresh injected-defect set with no valid-package false alarms?"),
            "packages": {"historical_invalid": HIST, "valid": VALID},
            "injected": ["clean"] + list(DEFECTS),
            "code_mutations": sorted(DESIGN),
            "mechanism": ("A full mixture is any mixture dict with numeric coincident/head weights, "
                          "independent of its key name; a full test-A detection floor above "
                          "1 - max(no_error) is impossible.  Duplicate seeds are flagged."),
            "hypotheses": {
                "H1": "3/3 historical invalid flagged (unsealed; POL1 floor; OBS1/AUDIT1 drift).",
                "H2": "0/7 false alarms on sealed valid packages.",
                "H3": "5/5 injected defects blocked; clean passes.",
                "H4": "4/4 design code mutations blocked; clean reference passes.",
                "H5": "Combined gate blocks 9/9 defects and passes clean package + clean code.",
            },
            "decision": "TWO_LAYER_GATE_SUPPORTED iff H1-H5.",
            "external_replications": 0, "model_calls": 0,
            "code_sha256": {
                "cain/meta_evo_v10/package_audit_v3.py": sha(REPO / "cain/meta_evo_v10/package_audit_v3.py"),
                "cain/meta_evo_v10/preflight_audit.py": sha(REPO / "cain/meta_evo_v10/preflight_audit.py"),
                "cain/meta_evo_v10/preflight_mutants.py": sha(REPO / "cain/meta_evo_v10/preflight_mutants.py"),
                "cain/meta_evo_v10/preflight_reference.py": sha(REF),
            },
        }
        pre_path.write_text(json.dumps(pre, indent=1) + "\n")
        ok, tsa = tsr_stamp(pre_path)
        psha = sha(pre_path)
        print("prereg", psha[:16], "rfc3161", ok, tsa, flush=True)

    hist = {n: P.audit_package(REPO / p) for n, p in HIST.items()}
    valid = {n: P.audit_package(REPO / p) for n, p in VALID.items()}
    injected = {n: P.audit_package(variant(n)) for n in ("clean",) + DEFECTS}
    src = REF.read_text()
    clean_code = C.audit_source(src, "clean")
    code = {n: C.audit_source(M.mutate(src, *[x for x in M.MUTATIONS if x[0] == n][0][2:]), n)
            for n in DESIGN}
    combined = {}
    for n in ("clean",) + DEFECTS:
        combined[n] = gate(variant(n), src)
    for n in DESIGN:
        combined[f"code_{n}"] = gate(variant("clean"),
                                     M.mutate(src, *[x for x in M.MUTATIONS if x[0] == n][0][2:]))

    h1 = (all("NO_PUBLICATION_LOG" in hist[n] for n in HIST)
          and any(x.startswith("IMPOSSIBLE_FLOOR") for x in hist["POL1_ATT1"])
          and any(x.startswith("CODE_HASH_DRIFT") for x in hist["OBS1_ATT1"])
          and any(x.startswith("CODE_HASH_DRIFT") for x in hist["AUDIT1_ATT1"]))
    h2 = all(not v for v in valid.values())
    h3 = all(injected[n] for n in DEFECTS) and not injected["clean"]
    h4 = not clean_code and all(code[n] for n in DESIGN)
    h5 = (all(combined[k][0] == "BLOCK" for k in combined if k != "clean")
          and combined["clean"][0] == "PASS")
    H = {"H1": h1, "H2": h2, "H3": h3, "H4": h4, "H5": h5}
    verdict = "TWO_LAYER_GATE_SUPPORTED" if all(H.values()) else "PARTIAL"
    stats = {"schema": "cain42.rsi_gate2.stats.v1", "study_id": "RSI-GATE-2-KEYAGNOSTIC",
             "historical": hist, "valid": valid, "injected": injected,
             "clean_code": clean_code, "code_mutations": code,
             "combined": {k: {"decision": v[0], "findings": v[1]} for k, v in combined.items()},
             "flags": H}
    res = {"schema": "cain42.rsi_gate2.results.v1", "organization": "FIRME AI CORPORATION",
           "status_line": STATUS, "study_id": "RSI-GATE-2-KEYAGNOSTIC",
           "prereg_sha256": psha, "stats": stats, "flags": H, "verdict": verdict,
           "external_replications": 0, "model_calls": 0}
    (OUT / "GATE2_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    (OUT / "GATE2_STATS.json").write_text(json.dumps(stats, indent=1) + "\n")
    print(json.dumps(stats, indent=1))
    print("verdict", verdict, H)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
