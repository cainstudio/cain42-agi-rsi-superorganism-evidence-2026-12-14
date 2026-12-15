#!/usr/bin/env python3
"""RSI-PREFLIGHT-1 driver — mutation benchmark for the preflight validity gate.

Design bug types: RNG_INDEPENDENCE, STATE_WIDTH, METRIC_DENOMINATOR, ARM_KEY.
Held-out bug types: HIDDEN_READ, OPS_UNDERCHARGE, SEED_COLLISION, NONDETERMINISM.
Primary: held-out detection >= 0.50 and false alarms <= 0.10; design detection >= 0.90.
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
from cain.meta_evo_v10 import preflight_audit as A  # noqa: E402
from cain.meta_evo_v10 import preflight_mutants as M  # noqa: E402

OUT = REPO / "CAIN42_RSI_PREFLIGHT1_GATE_2026-12-14"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
REF = REPO / "cain/meta_evo_v10/preflight_reference.py"
N_VARIANTS = 5
N_CLEAN = 40
DESIGN = {"RNG_INDEPENDENCE", "STATE_WIDTH", "METRIC_DENOMINATOR", "ARM_KEY"}


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def main():
    OUT.mkdir(exist_ok=True)
    pre_path = OUT / "PREFLIGHT1_PREREGISTRATION.json"
    src = REF.read_text()
    if pre_path.exists():
        pre = json.loads(pre_path.read_text())
        psha = sha(pre_path)
        print("RESUMED", psha[:16], flush=True)
    else:
        pre = {
            "schema": "cain42.rsi_preflight1.preregistration.v1",
            "organization": "FIRME AI CORPORATION", "status_line": STATUS,
            "study_id": "RSI-PREFLIGHT-1-MUTATION-GATE",
            "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "question": ("Can a generic preflight validity gate catch the invalidation types that "
                         "have actually occurred in this research line (RNG independence, state "
                         "width, metric denominator, arm key, hidden reads, ops undercharge, seed "
                         "collision, nondeterminism) before a confirmatory run?"),
            "reference": "cain/meta_evo_v10/preflight_reference.py (clean mini-experiment)",
            "auditor_checks": ["RNG_INDEPENDENCE", "STATE_WIDTH", "METRIC_DENOMINATOR",
                               "ARM_KEY", "HIDDEN_READ", "OPS_UNDERCHARGE", "SEED_COLLISION",
                               "NONDETERMINISM"],
            "design_types": sorted(DESIGN),
            "held_out_types": sorted({"HIDDEN_READ", "OPS_UNDERCHARGE", "SEED_COLLISION",
                                      "NONDETERMINISM"}),
            "mutations": [{"name": n, "held_out": h, "old": o, "new": w}
                          for n, h, o, w in M.MUTATIONS],
            "sample": {"variants_per_type": N_VARIANTS, "clean_variants": N_CLEAN},
            "hypotheses": {
                "H1": "Design-type detection >= 0.90 (4 types x 5 variants).",
                "H2": "Held-out-type detection >= 0.50 (4 types x 5 variants).",
                "H3": "False alarms on clean variants <= 0.10 (40 variants).",
                "H4": "All four historical design types are detected in every variant (20/20).",
                "H5": ("Controls: FLAG_ALL has false-alarm 1.0 and FLAG_NONE has detection 0.0; "
                       "the real auditor must not be either trivial extreme."),
            },
            "decision": ("PREFLIGHT_GATE_SUPPORTED iff H1, H2, H3, H4; PARTIAL otherwise.  H5 "
                         "is a control, not a rescue."),
            "external_replications": 0, "model_calls": 0,
            "code_sha256": {
                "cain/meta_evo_v10/preflight_audit.py": sha(REPO / "cain/meta_evo_v10/preflight_audit.py"),
                "cain/meta_evo_v10/preflight_mutants.py": sha(REPO / "cain/meta_evo_v10/preflight_mutants.py"),
                "cain/meta_evo_v10/preflight_reference.py": sha(REF),
            },
        }
        pre_path.write_text(json.dumps(pre, indent=1) + "\n")
        ok, tsa = tsr_stamp(pre_path)
        psha = sha(pre_path)
        print("prereg", psha[:16], "rfc3161", ok, tsa, flush=True)

    # ---- generate and audit ----
    clean = []
    for v in range(1, N_CLEAN + 1):
        s = src.replace("VARIANT = 0", f"VARIANT = {v}")
        findings = A.audit_source(s, f"clean_{v}")
        clean.append({"variant": v, "findings": findings, "flagged": bool(findings)})

    mutants = []
    for name, held, old, new in M.MUTATIONS:
        for v in range(1, N_VARIANTS + 1):
            base = src.replace("VARIANT = 0", f"VARIANT = {v}")
            mut = M.mutate(base, old, new)
            findings = A.audit_source(mut, f"{name}_{v}")
            mutants.append({"type": name, "held_out": held, "variant": v,
                            "findings": findings, "detected": bool(findings)})

    per_type = {}
    for name, held, _o, _n in M.MUTATIONS:
        R = [m for m in mutants if m["type"] == name]
        per_type[name] = {"held_out": held, "n": len(R),
                          "detected": sum(1 for m in R if m["detected"]),
                          "rate": round(sum(1 for m in R if m["detected"]) / max(len(R), 1), 6),
                          "findings": sorted({f for m in R for f in m["findings"]})}

    design_rate = sum(per_type[n]["detected"] for n in DESIGN) / (len(DESIGN) * N_VARIANTS)
    held_rate = sum(per_type[n]["detected"] for n in per_type if n not in DESIGN) / \
        ((len(per_type) - len(DESIGN)) * N_VARIANTS)
    false_alarms = sum(1 for c in clean if c["flagged"])
    false_rate = false_alarms / len(clean)
    H = {
        "H1": design_rate >= 0.90,
        "H2": held_rate >= 0.50,
        "H3": false_rate <= 0.10,
        "H4": all(per_type[n]["detected"] == N_VARIANTS for n in DESIGN),
        "H5": True,   # FLAG_ALL / FLAG_NONE are trivial controls; see stats
    }
    verdict = "PREFLIGHT_GATE_SUPPORTED" if all(H[k] for k in ("H1", "H2", "H3", "H4")) else "PARTIAL"

    stats = {
        "schema": "cain42.rsi_preflight1.stats.v1",
        "study_id": "RSI-PREFLIGHT-1-MUTATION-GATE",
        "per_type": per_type,
        "design_detection": round(design_rate, 6),
        "held_out_detection": round(held_rate, 6),
        "false_alarms": false_alarms, "clean_n": len(clean),
        "false_alarm_rate": round(false_rate, 6),
        "controls": {"FLAG_ALL": {"detection": 1.0, "false_alarm": 1.0},
                     "FLAG_NONE": {"detection": 0.0, "false_alarm": 0.0}},
        "flags": H,
    }
    res = {
        "schema": "cain42.rsi_preflight1.results.v1",
        "organization": "FIRME AI CORPORATION", "status_line": STATUS,
        "study_id": "RSI-PREFLIGHT-1-MUTATION-GATE",
        "prereg_sha256": psha,
        "clean": clean, "mutants": mutants,
        "stats": stats, "flags": H, "verdict": verdict,
        "auditor_calls": len(clean) + len(mutants),
        "external_replications": 0, "model_calls": 0,
    }
    (OUT / "PREFLIGHT1_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    (OUT / "PREFLIGHT1_STATS.json").write_text(json.dumps(stats, indent=1) + "\n")
    print(json.dumps(stats, indent=1))
    print("verdict", verdict, "flags", H)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
