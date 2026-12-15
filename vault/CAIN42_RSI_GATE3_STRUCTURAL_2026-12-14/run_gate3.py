#!/usr/bin/env python3
"""RSI-GATE-3 driver — structural diversity of the two-layer gate.

Three base packages (BOUND-1, AUDIT-2, OBS-1 a2) × five injected defects
(floor, stale_hash, no_log, seed_overlap, duplicate_seeds) = 15 injected variants.
Primary: 15/15 blocked, 0/10 valid false alarms, 3/3 historical, 4/4 code.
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

OUT = REPO / "CAIN42_RSI_GATE3_STRUCTURAL_2026-12-14"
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
BASES = {
    "BOUND1": REPO / "CAIN42_RSI_BOUND1_LABEL_BOUND_2026-12-14",
    "AUDIT2": REPO / "CAIN42_RSI_AUDIT2_TWO_REGIONS_2026-12-14",
    "OBS1_ATT2": REPO / "CAIN42_RSI_OBS1_OBSERVABILITY_2026-12-14",
}
BASE_PREREG = {"BOUND1": "BOUND1_PREREGISTRATION.json", "AUDIT2": "AUDIT2_PREREGISTRATION.json",
               "OBS1_ATT2": "OBS1_PREREGISTRATION.json"}
DEFECTS = ("floor", "stale_hash", "no_log", "seed_overlap", "duplicate_seeds")
REF = REPO / "cain/meta_evo_v10/preflight_reference.py"
DESIGN = {"RNG_INDEPENDENCE", "STATE_WIDTH", "METRIC_DENOMINATOR", "ARM_KEY"}


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def variant(base, defect):
    d = json.loads((BASES[base] / BASE_PREREG[base]).read_text())
    with_log = True
    if defect == "floor":
        d.setdefault("mixtures", {})["cost_A"] = {"tail": 0.3, "band": 0.3,
                                                  "coincident": 0.2, "head": 0.2}
        d.setdefault("hypotheses", {})["H_floor"] = "test-A detection >= 0.95."
    elif defect == "stale_hash":
        k = next(iter(d.get("code_sha256", {})), None)
        if k is None:
            raise ValueError(f"{base} has no code_sha256")
        d["code_sha256"][k] = "0" * 64
    elif defect == "no_log":
        with_log = False
    elif defect == "seed_overlap":
        d.setdefault("sample", {}).setdefault("dev_seeds", []).append(d["test_seeds"][0])
    elif defect == "duplicate_seeds":
        d["test_seeds"].append(d["test_seeds"][0])
    elif defect != "clean":
        raise ValueError(defect)
    t = pathlib.Path(tempfile.mkdtemp())
    (t / "P.json").write_text(json.dumps(d))
    if with_log:
        shutil.copy(BASES[base] / "PUBLICATION_LOG.json", t / "PUBLICATION_LOG.json")
    return t / "P.json"


def gate(pkg, code):
    pf = P.audit_package(pkg)
    cf = C.audit_source(code, "gate_code")
    fs = [f"PKG:{x}" for x in pf] + [f"CODE:{x}" for x in cf]
    return ("BLOCK" if fs else "PASS"), fs


def main():
    OUT.mkdir(exist_ok=True)
    pre_path = OUT / "GATE3_PREREGISTRATION.json"
    if pre_path.exists():
        psha = sha(pre_path)
        print("RESUMED", psha[:16], flush=True)
    else:
        pre = {
            "schema": "cain42.rsi_gate3.preregistration.v1",
            "organization": "FIRME AI CORPORATION", "status_line": STATUS,
            "study_id": "RSI-GATE-3-STRUCTURAL",
            "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "question": ("Does the key-agnostic two-layer gate generalize across three different "
                         "package structures and five injected defect types?"),
            "bases": {k: str(v.relative_to(REPO)) for k, v in BASES.items()},
            "defects": list(DEFECTS),
            "packages": {"historical_invalid": HIST, "valid": VALID},
            "hypotheses": {
                "H1": "3/3 historical invalid flagged (replication).",
                "H2": "0/10 valid false alarms (7 sealed valid + 3 clean base copies).",
                "H3": "15/15 injected defects blocked (3 bases x 5 defects); 3/3 clean copies pass.",
                "H4": "4/4 design code mutations blocked; clean reference passes.",
                "H5": "Combined gate blocks 19/19 defects and passes clean package + clean code.",
            },
            "decision": "GATE_STRUCTURAL_SUPPORTED iff H1-H5.",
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
    injected = {}
    cleans = {}
    for base in BASES:
        cleans[base] = P.audit_package(variant(base, "clean"))
        for d in DEFECTS:
            injected[f"{base}:{d}"] = P.audit_package(variant(base, d))
    src = REF.read_text()
    clean_code = C.audit_source(src, "clean")
    code = {n: C.audit_source(M.mutate(src, *[x for x in M.MUTATIONS if x[0] == n][0][2:]), n)
            for n in DESIGN}
    combined = {}
    for base in BASES:
        combined[f"{base}:clean"] = gate(variant(base, "clean"), src)
        for d in DEFECTS:
            combined[f"{base}:{d}"] = gate(variant(base, d), src)
    for n in DESIGN:
        combined[f"code:{n}"] = gate(variant("BOUND1", "clean"),
                                     M.mutate(src, *[x for x in M.MUTATIONS if x[0] == n][0][2:]))

    h1 = (all("NO_PUBLICATION_LOG" in hist[n] for n in HIST)
          and any(x.startswith("IMPOSSIBLE_FLOOR") for x in hist["POL1_ATT1"]))
    h2 = all(not v for v in valid.values()) and all(not v for v in cleans.values())
    h3 = all(injected.values()) and not any(cleans.values())
    h4 = not clean_code and all(code[n] for n in DESIGN)
    h5 = (all(combined[k][0] == "BLOCK" for k in combined if not k.endswith(":clean"))
          and all(combined[k][0] == "PASS" for k in combined if k.endswith(":clean")))
    H = {"H1": h1, "H2": h2, "H3": h3, "H4": h4, "H5": h5}
    verdict = "GATE_STRUCTURAL_SUPPORTED" if all(H.values()) else "PARTIAL"
    stats = {"schema": "cain42.rsi_gate3.stats.v1", "study_id": "RSI-GATE-3-STRUCTURAL",
             "historical": hist, "valid": valid, "clean_copies": cleans,
             "injected": injected, "clean_code": clean_code, "code_mutations": code,
             "combined": {k: {"decision": v[0], "findings": v[1]} for k, v in combined.items()},
             "flags": H}
    res = {"schema": "cain42.rsi_gate3.results.v1", "organization": "FIRME AI CORPORATION",
           "status_line": STATUS, "study_id": "RSI-GATE-3-STRUCTURAL",
           "prereg_sha256": psha, "stats": stats, "flags": H, "verdict": verdict,
           "external_replications": 0, "model_calls": 0}
    (OUT / "GATE3_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    (OUT / "GATE3_STATS.json").write_text(json.dumps(stats, indent=1) + "\n")
    print(json.dumps(stats, indent=1))
    print("verdict", verdict, H)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
