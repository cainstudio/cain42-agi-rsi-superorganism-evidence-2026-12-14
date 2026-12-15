#!/usr/bin/env python3
"""RSI-BOUND-3 — no-error certification lower bound under the declared ontology.

BOUND-2's stop cover used 4 labels on head-only tasks and never selected "stop" (H7 failed).
This study asks whether that is a policy flaw or a lower bound.

A probe sequence certifies no-error iff it returns no detection and its union of hit patterns
covers *every* nonempty declared divergence candidate: otherwise a nonempty candidate could be
the truth and would have been missed.  The minimum number of probe patterns whose union covers
all nonempty candidates is therefore the exact no-error certification number kappa.

The computation is deterministic and exhaustive.  No seeds are involved.  The preregistration
is written once before the computation, and the script hash is frozen.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import pathlib
import sys

REPO = pathlib.Path("/root/cain-studio-platform")
sys.path.insert(0, str(REPO))
from cain.meta_evo_v10 import label_bound as L  # noqa: E402
from cain.meta_evo_v10 import observability_limit as O  # noqa: E402
from cain.meta_evo_v10.prereg_guard import freeze  # noqa: E402
from cain.meta_evo_v3.phase4_rsi_so2 import tsr_stamp  # noqa: E402

OUT = REPO / "CAIN42_RSI_BOUND3_NOERROR_BOUND_2026-12-14"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
STUDY = "RSI-BOUND-3-NO-ERROR-CERTIFICATION-BOUND"


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def compute():
    fams, dom, sets = L.candidate_sets()
    pats = L.unique_patterns(sets)
    nonempty = 0
    for i, s in enumerate(sets):
        if s:
            nonempty |= 1 << i
    masks = sorted({m & nonempty for m in pats if m and (m & nonempty)})
    best = None
    checks = {}
    for k in range(1, 5):
        found = None
        for comb in itertools.combinations(masks, k):
            u = 0
            for m in comb:
                u |= m
            if u == nonempty:
                found = comb
                break
        checks[f"cover_{k}"] = found is not None
        if found is not None and best is None:
            best = found
    cover = []
    for m in (best or ()):
        hits = [fams[i].name for i in range(len(fams)) if (m >> i) & 1]
        cover.append({"mask": bin(m), "hits": hits})
    return {"families": len(fams), "domain": len(dom), "nonempty_bits": bin(nonempty).count("1"),
            "patterns": len(pats), "masks": len(masks), "kappa": len(best) if best else None,
            "checks": checks, "cover": cover, "cover_union_full": bool(best)}


def main():
    OUT.mkdir(exist_ok=True)
    script = pathlib.Path(__file__).resolve()
    pre_path = OUT / "BOUND3_PREREGISTRATION.json"
    if not pre_path.exists():
        pre = {
            "schema": "cain42.rsi_bound3.preregistration.v1",
            "organization": "FIRME AI CORPORATION", "status_line": STATUS, "study_id": STUDY,
            "kind": "deterministic exact computation (no seeds, no sampling)",
            "question": ("What is the minimum number of probe patterns that certifies no-error "
                         "under the declared OBS-1 ontology, and is BOUND-2's 4-label head cost "
                         "a lower bound?"),
            "mechanism": ("A no-error certificate is a set of probe patterns whose union covers "
                          "all nonempty declared divergence candidates; exhaustive set cover over "
                          "the 32 unique hit patterns."),
            "hypotheses": {
                "H1": "kappa = 4",
                "H2": "no cover of size 1, 2 or 3 exists (exhaustive)",
                "H3": "a 4-pattern cover exists and its union is the full nonempty set",
                "H4": ("BOUND-2's sealed head-only STOP_B labels = 4.0 and stop rate = 0.0 are "
                       "consistent with the bound"),
                "H5": ("therefore the BOUND-2 H7 target (stop rate >= 0.50 on head-only) is "
                       "unattainable under the declared ontology at <4 labels; a head-specific "
                       "observable probe or cost-aware synthesis is required"),
            },
            "decision": "NO_ERROR_CERTIFICATION_BOUND_ESTABLISHED iff H1,H2,H3 and H4 are consistent.",
            "compute_accounting": "deterministic; no labels, no model calls; set-cover enumeration only",
            "code_sha256": {"bound3_cover.py": sha(script)},
            "external_replications": 0, "model_calls": 0,
        }
        freeze(pre_path, pre)
        ok, tsa = tsr_stamp(pre_path)
        (OUT / "BOUND3_FREEZE.json").write_text(json.dumps(
            {"prereg_sha256": sha(pre_path), "rfc3161_verified": bool(ok), "tsa": tsa},
            indent=1) + "\n")
        print("PREREG FROZEN", sha(pre_path)[:16], ok, tsa, flush=True)

    result = compute()
    b2 = REPO / "CAIN42_RSI_BOUND2_STOP_COVER_2026-12-14" / "BOUND2_RESULTS.json"
    b2_head = None
    if b2.exists():
        d = json.loads(b2.read_text())
        b2_head = {k: d["per_family"]["HEAD_ONLY"]["STOP_B"][k] for k in
                   ("labels", "stop_rate", "false_rate", "solve")}
    H = {
        "H1": result["kappa"] == 4,
        "H2": (not result["checks"].get("cover_1", True)
               and not result["checks"].get("cover_2", True)
               and not result["checks"].get("cover_3", True)),
        "H3": bool(result["cover"]) and result["cover_union_full"],
        "H4": bool(b2_head and b2_head["labels"] == 4.0 and b2_head["stop_rate"] == 0.0),
        "H5": result["kappa"] == 4,
    }
    verdict = ("NO_ERROR_CERTIFICATION_BOUND_ESTABLISHED"
               if H["H1"] and H["H2"] and H["H3"] and H["H4"] else "NOT_ESTABLISHED")
    res = {"schema": "cain42.rsi_bound3.results.v1", "study_id": STUDY,
           "status_line": STATUS, "prereg_sha256": sha(pre_path),
           "kind": "deterministic exact computation", "result": result,
           "bound2_head": b2_head, "flags": H, "verdict": verdict,
           "external_replications": 0, "model_calls": 0}
    (OUT / "BOUND3_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
