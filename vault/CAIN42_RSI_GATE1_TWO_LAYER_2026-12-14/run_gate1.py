#!/usr/bin/env python3
"""RSI-GATE-1 driver — two-layer preflight gate validation.

Package layer: package_audit_v2 on 3 historical invalid, 7 valid, and 5 injected variants
(clean, floor, stale-hash, no-log, seed-overlap).
Code layer: preflight_audit on the clean reference and four historical code mutations.
Combined gate: BLOCK if either layer finds anything.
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
from cain.meta_evo_v10 import package_audit_v2 as P  # noqa: E402
from cain.meta_evo_v10 import preflight_audit as C  # noqa: E402
from cain.meta_evo_v10 import preflight_mutants as M  # noqa: E402

OUT = REPO / "CAIN42_RSI_GATE1_TWO_LAYER_2026-12-14"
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
BASE_PKG = REPO / "CAIN42_RSI_POL1_PROBE_POLICY_2026-12-14"
REF = REPO / "cain/meta_evo_v10/preflight_reference.py"
DESIGN = {"RNG_INDEPENDENCE", "STATE_WIDTH", "METRIC_DENOMINATOR", "ARM_KEY"}


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def make_variant(name, transform, with_log):
    d = json.loads((BASE_PKG / "POL1_PREREGISTRATION.json").read_text())
    transform(d)
    tmp = pathlib.Path(tempfile.mkdtemp())
    (tmp / "P.json").write_text(json.dumps(d))
    if with_log:
        shutil.copy(BASE_PKG / "PUBLICATION_LOG.json", tmp / "PUBLICATION_LOG.json")
    return tmp / "P.json"


def gate(pkg_path, code_src):
    pf = P.audit_package(pkg_path)
    cf = C.audit_source(code_src, "gate_code")
    findings = [f"PKG:{f}" for f in pf] + [f"CODE:{f}" for f in cf]
    return ("BLOCK" if findings else "PASS"), findings


def main():
    OUT.mkdir(exist_ok=True)
    pre_path = OUT / "GATE1_PREREGISTRATION.json"
    if pre_path.exists():
        pre = json.loads(pre_path.read_text())
        psha = sha(pre_path)
        print("RESUMED", psha[:16], flush=True)
    else:
        pre = {
            "schema": "cain42.rsi_gate1.preregistration.v1",
            "organization": "FIRME AI CORPORATION", "status_line": STATUS,
            "study_id": "RSI-GATE-1-TWO-LAYER",
            "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "question": ("Does a two-layer gate (sealed-package provenance/semantics + code "
                         "preflight) fix the PACKAGE-1 false positives and block injected "
                         "package defects and code mutations?"),
            "packages": {"historical_invalid": HIST, "valid": VALID},
            "injected": ["clean", "floor", "stale_hash", "no_log", "seed_overlap"],
            "code_mutations": [n for n, _h, _o, _w in M.MUTATIONS if n in DESIGN],
            "hypotheses": {
                "H1": "3/3 historical invalid packages flagged; all are NO_PUBLICATION_LOG; POL1 also IMPOSSIBLE_FLOOR; OBS1/AUDIT1 also CODE_HASH_DRIFT.",
                "H2": "0/7 false alarms on the sealed valid packages.",
                "H3": "4/4 injected package defects blocked; the clean package passes.",
                "H4": "4/4 design code mutations blocked; the clean reference passes.",
                "H5": "The combined gate BLOCKs every defect pair and PASSes clean package + clean code.",
            },
            "decision": "TWO_LAYER_GATE_SUPPORTED iff H1-H5.",
            "external_replications": 0, "model_calls": 0,
            "code_sha256": {
                "cain/meta_evo_v10/package_audit_v2.py": sha(REPO / "cain/meta_evo_v10/package_audit_v2.py"),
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
    h1 = (all("NO_PUBLICATION_LOG" in f for f in hist.values())
          and any(x.startswith("IMPOSSIBLE_FLOOR") for x in hist["POL1_ATT1"])
          and any(x.startswith("CODE_HASH_DRIFT") for x in hist["OBS1_ATT1"])
          and any(x.startswith("CODE_HASH_DRIFT") for x in hist["AUDIT1_ATT1"]))
    h2 = all(not f for f in valid.values())

    variants = {}
    def clean(d): pass
    def floor(d): d["hypotheses"]["H2"] = "Fixed hedge: test-A detection >= 0.95."
    def stale(d): d["code_sha256"]["cain/meta_evo_v10/probe_policy.py"] = "0" * 64
    def nolog(d): pass
    def seed(d): d["sample"]["dev_seeds"].append(d["test_seeds"][0])
    specs = (("clean", clean, True), ("floor", floor, True), ("stale_hash", stale, True),
             ("no_log", nolog, False), ("seed_overlap", seed, True))
    for name, fn, wl in specs:
        p = make_variant(name, fn, wl)
        variants[name] = {"findings": P.audit_package(p), "blocked": bool(P.audit_package(p))}
    h3 = all(variants[n]["blocked"] for n in ("floor", "stale_hash", "no_log", "seed_overlap")) \
        and not variants["clean"]["blocked"]

    src = REF.read_text()
    clean_find = C.audit_source(src, "clean_ref")
    code = {}
    for n, held, old, new in M.MUTATIONS:
        if n in DESIGN:
            code[n] = C.audit_source(M.mutate(src, old, new), f"code_{n}")
    h4 = not clean_find and all(code[n] for n in DESIGN)

    combined = {}
    for name, _fn, _wl in specs:
        p = make_variant(name, _fn, _wl)
        combined[name] = gate(p, src)
    for n in DESIGN:
        p = make_variant("clean", clean, True)
        combined[f"code_{n}"] = gate(p, M.mutate(src, *[x for x in M.MUTATIONS if x[0] == n][0][2:]))
    h5 = all(v[0] == "BLOCK" for k, v in combined.items() if k != "clean") and \
        combined["clean"][0] == "PASS"

    H = {"H1": h1, "H2": h2, "H3": h3, "H4": h4, "H5": h5}
    verdict = "TWO_LAYER_GATE_SUPPORTED" if all(H.values()) else "PARTIAL"
    stats = {"schema": "cain42.rsi_gate1.stats.v1", "study_id": "RSI-GATE-1-TWO-LAYER",
             "historical": hist, "valid": valid, "injected": variants,
             "code_mutations": code, "clean_code": clean_find,
             "combined": {k: {"decision": v[0], "findings": v[1]} for k, v in combined.items()},
             "flags": H}
    res = {"schema": "cain42.rsi_gate1.results.v1", "organization": "FIRME AI CORPORATION",
           "status_line": STATUS, "study_id": "RSI-GATE-1-TWO-LAYER",
           "prereg_sha256": psha, "stats": stats, "flags": H, "verdict": verdict,
           "external_replications": 0, "model_calls": 0}
    (OUT / "GATE1_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    (OUT / "GATE1_STATS.json").write_text(json.dumps(stats, indent=1) + "\n")
    print(json.dumps(stats, indent=1))
    print("verdict", verdict, H)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
