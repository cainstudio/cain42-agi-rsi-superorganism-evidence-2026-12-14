#!/usr/bin/env python3
"""RSI-REL-1 — relational divergence synthesis vs the COMPOSE/BOUND-7 tiers.

Confirmatory study: non-axis-aligned relations (shifted diagonal, additive band/ray, product ray,
ratio band/ray) plus declared/compositional/head/out-of-grammar controls.
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import statistics as st
import sys
import time

REPO = pathlib.Path("/root/cain-studio-platform")
sys.path.insert(0, str(REPO))

from cain.meta_evo_v3.phase4_rsi_so2 import get_drand_beacon, tsr_stamp  # noqa: E402
from cain.meta_evo_v10 import compositional_synth as C  # noqa: E402
from cain.meta_evo_v10 import label_bound as L  # noqa: E402
from cain.meta_evo_v10 import multi_axis as M  # noqa: E402
from cain.meta_evo_v10 import multi_axis_v2 as M2  # noqa: E402
from cain.meta_evo_v10 import observability_limit as O  # noqa: E402
from cain.meta_evo_v10 import relational_synth as R  # noqa: E402
from cain.meta_evo_v10 import tiered_cover_v2 as T2  # noqa: E402

OUT = REPO / "CAIN42_RSI_REL1_2026-12-14"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
DEV_SEEDS = (99901, 99902, 99903)
N_TEST = 12
PER = 16
HYBRID = (1, 3, 9, 27, 65, 81, 243, 729, 2187)
POLS = ("REL", "REL_FIXED", "COMPOSE", "BOUND7", "REFUSE")

PRIMARY = ("DIFF_LINE_8", "DIFF_BAND_8_2", "SUM_BAND_40_80", "SUM_BAND_96_160",
           "SUM_GT_48", "PROD_GT_512", "RATIO_BAND_2_4")
SECONDARY = ("RATIO_GT_3",)
EXPECT = {
    "DIFF_LINE_8": ("diff_line", ["8"]),
    "DIFF_BAND_8_2": ("diff_band", ["8", "2"]),
    "SUM_BAND_40_80": ("sum_band", ["40", "80"]),
    "SUM_BAND_96_160": ("sum_band", ["96", "160"]),
    "SUM_GT_48": ("sum_gt", ["48"]),
    "PROD_GT_512": ("prod_gt", ["512"]),
    "RATIO_BAND_2_4": ("ratio_band", ["2", "4"]),
    "RATIO_GT_3": ("ratio_gt", ["3"]),
}


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def cells():
    return [("LEN20_38", M.len_band(20, 38), "len"),
            ("MAG20_38", M.mag_band(20, 38), "mag"),
            ("LEN60_72", M.len_band(60, 72), "len"),
            ("MAG60_72", M.mag_band(60, 72), "mag")]


def main():
    OUT.mkdir(exist_ok=True)
    fams_dom, dom, sets = L.candidate_sets()
    pats = L.unique_patterns(sets)
    priorB = L.prior_weights(fams_dom, {"tail": 0.6, "band": 0.2,
                                        "coincident": 0.1, "head": 0.1})
    _, polB = L.dp(priorB, pats, R=4)

    REL = R.families()
    REL_BY_NAME = {f.name: f for f in REL}
    DECL = [f for f in O.get_families() if f.name != "COINCIDENT"]
    AX = cells()
    COMP = C.families()
    FAMS = [("REL", f.name, f, None) for f in REL] + \
        [("DECL", f.name, f, None) for f in DECL] + \
        [("AXIS", n, f, ax) for n, f, ax in AX] + \
        [("COMP", f.name, f, None) for f in COMP]
    CONTROL = {"COINCIDENT_WIDE", "OFF_CIRCLE"}

    def run_seed(seed):
        rows = []
        for group, name, fam, ax in FAMS:
            for i in range(PER):
                t = O.build_task(fam, seed * 100 + i)
                arms = {
                    "REL": R.evaluate_rel(t, polB, pats, true_axis=ax, R=4, active=True),
                    "REL_FIXED": R.evaluate_rel(t, polB, pats, true_axis=ax, R=4, active=False),
                    "COMPOSE": C.evaluate_compose(t, polB, pats, true_axis=ax, R=4),
                    "BOUND7": T2.evaluate_detect_synth(t, polB, pats, true_axis=ax,
                                                       ladder_v=HYBRID, bracket=True,
                                                       edge_test=True, R=4),
                    "REFUSE": M2.evaluate(t, arm="REFUSE", ladder_v=HYBRID),
                }
                rows.append({"seed": seed, "group": group, "family": name, "i": i,
                             "arms": arms})
        return rows

    pre_path = OUT / "REL1_PREREGISTRATION.json"
    if pre_path.exists():
        pre = json.loads(pre_path.read_text())
        seeds = pre["test_seeds"]
        psha = sha(pre_path)
        print("RESUMED", psha[:16], flush=True)
    else:
        beacon = get_drand_beacon()
        used = set(DEV_SEEDS)
        for p in sorted(REPO.glob("CAIN42_RSI_*/*PREREGISTRATION*.json")):
            try:
                d = json.loads(p.read_text())
            except Exception:
                continue
            stack = [d]
            while stack:
                x = stack.pop()
                if isinstance(x, dict):
                    for k, v in x.items():
                        if isinstance(v, list) and "seed" in k.lower():
                            used.update(z for z in v if isinstance(z, int))
                        elif isinstance(v, (dict, list)):
                            stack.append(v)
                elif isinstance(x, list):
                    stack.extend(z for z in x if isinstance(z, (dict, list)))
        b = bytes.fromhex(beacon["randomness"])
        seeds, i = [], 0
        while len(seeds) < N_TEST:
            s = int.from_bytes(hashlib.sha256(b + b"|rel1|" + i.to_bytes(4, "big")).digest()[:4],
                               "big") % 80000 + 60000
            if s not in used and s not in seeds:
                seeds.append(s)
            i += 1
        pre = {
            "schema": "cain42.rsi_rel1.preregistration.v1",
            "organization": "FIRME AI CORPORATION",
            "status_line": STATUS,
            "study_id": "RSI-REL-1-RELATIONAL-SYNTHESIS",
            "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "question": ("Can an active version space over a declared relational grammar recover "
                         "non-axis-aligned divergences that the COMPOSE/BOUND-7 tiers refuse or "
                         "silently false-commit?"),
            "mechanism": {
                "REL": "joint probes [v]*l; declared relational grammar; active split; commit only "
                       "when all surviving candidates agree on the probe certificate",
                "REL_FIXED": "same grammar and initial probes, no active discrimination (ablation)",
                "COMPOSE": "axis-aligned union/intersection tier (COMPOSE-1)",
                "BOUND7": "hybrid-ladder detect-synth tier (BOUND-7)",
                "REFUSE": "abstain after the axis audit",
            },
            "grammar": {
                "diff_line": "max|x| == len(x)+k",
                "diff_band": "|max|x|-len(x)-k| <= d",
                "sum_band": "a <= len(x)+max|x| <= b",
                "sum_gt": "len(x)+max|x| > t",
                "prod_gt": "len(x)*max|x| > t",
                "ratio_band": "lo <= max|x|/len(x) <= hi",
                "ratio_gt": "max|x|/len(x) > r",
            },
            "hypotheses": {
                "H1": ("PRIMARY: REL pooled solve >=0.90 and false <=0.01; COMPOSE and BOUND7 "
                       "pooled solve <=0.10 on the same 7 families."),
                "H2": ("PRIMARY: exact relation kind+parameter recovery >=0.95; REL_FIXED solve "
                       "<=0.20; REL solve >= REL_FIXED + 0.30 (active discrimination is causal)."),
                "H3": ("No regression: DECL solve >=0.95/false <=0.01; AXIS solve >=0.95/false "
                       "<=0.01; COMP solve >=0.95/false <=0.01; HEAD solve >=0.99/false <=0.01."),
                "H4": ("Boundaries: COINCIDENT_WIDE REL false >=0.99 and solve <=0.01 (f=0 is not "
                       "claimed fixed); OFF_CIRCLE REL false <=0.05 (out-of-grammar abstention)."),
                "H5": ("Cost: PRIMARY REL mean labels <=70 and <= COMPOSE mean labels + 40."),
                "H6": ("SECONDARY RATIO_GT_3 (COMPOSE already solves by a spurious magnitude band): "
                       "REL solve >=0.90 and exact relation recovery >=0.95."),
            },
            "decision": ("RELATIONAL_SYNTH_SUPPORTED iff H1,H2,H3,H4,H5; PARTIAL iff H1,H3; "
                         "else NOT_SUPPORTED."),
            "primary_endpoint": ("REL pooled solve on the 7 relational families at false <=0.01, "
                                 "with exact relation recovery"),
            "sample": {"dev_seeds": list(DEV_SEEDS), "n_test_seeds": N_TEST,
                       "per_family_per_seed": PER,
                       "families": [f[1] for f in FAMS],
                       "groups": {"primary": list(PRIMARY), "secondary": list(SECONDARY),
                                  "controls": sorted(CONTROL)},
                       "test_seeds": seeds, "test_seeds_derived_from": beacon,
                       "excluded_existing_seeds": len(used)},
            "test_seeds": seeds,
            "preflight": {"test_dev_seed_disjoint": not (set(seeds) & set(DEV_SEEDS)),
                          "code_hashes_present": True,
                          "declared_grammar_only": True},
            "code_sha256": {
                "cain/meta_evo_v10/relational_synth.py": sha(REPO / "cain/meta_evo_v10/relational_synth.py"),
                "cain/meta_evo_v10/compositional_synth.py": sha(REPO / "cain/meta_evo_v10/compositional_synth.py"),
                "cain/meta_evo_v10/multi_axis_v2.py": sha(REPO / "cain/meta_evo_v10/multi_axis_v2.py"),
                "cain/meta_evo_v10/tiered_cover_v2.py": sha(REPO / "cain/meta_evo_v10/tiered_cover_v2.py"),
                "cain/meta_evo_v10/label_bound.py": sha(REPO / "cain/meta_evo_v10/label_bound.py"),
                "cain/meta_evo_v10/observability_limit.py": sha(REPO / "cain/meta_evo_v10/observability_limit.py"),
            },
            "external_replications": 0,
            "model_calls": 0,
        }
        pre_path.write_text(json.dumps(pre, indent=1) + "\n")
        ok, tsa = tsr_stamp(pre_path)
        psha = sha(pre_path)
        (OUT / "REL1_FREEZE.json").write_text(json.dumps(
            {"prereg_sha256": psha, "rfc3161_verified": bool(ok), "tsa": tsa}, indent=1) + "\n")
        print("PREREG", psha[:16], ok, tsa, seeds, flush=True)

    if "--freeze-only" in sys.argv:
        print("FROZEN_ONLY", psha)
        return 0

    ckpt = OUT / "CHECKPOINT.jsonl"
    done = {}
    if ckpt.exists():
        for line in ckpt.read_text().splitlines():
            if line.strip():
                rec = json.loads(line)
                done[str(rec["seed"])] = rec
    for s in seeds:
        if str(s) in done:
            continue
        rows = run_seed(s)
        rec = {"seed": s, "rows": rows}
        with ckpt.open("a") as fh:
            fh.write(json.dumps(rec) + "\n")
        done[str(s)] = rec
        print("seed", s, "done", flush=True)

    rows = [r for s in seeds for r in done[str(s)]["rows"]]
    seen = {}
    for r in rows:
        seen[(r["seed"], r["family"], r["i"])] = r
    rows = list(seen.values())

    DECL_NAMES = [f.name for f in DECL]
    AX_NAMES = [n for n, _f, _ax in AX]
    COMP_NAMES = [f.name for f in COMP]
    HEAD = ["HEAD_ONLY"]
    WIDE = ["COINCIDENT_WIDE"]
    OFF = ["OFF_CIRCLE"]

    def names(group):
        if group == "PRIMARY":
            return list(PRIMARY)
        if group == "SECONDARY":
            return list(SECONDARY)
        if group == "DECL":
            return DECL_NAMES
        if group == "AXIS":
            return AX_NAMES
        if group == "COMP":
            return COMP_NAMES
        if group == "HEAD":
            return HEAD
        if group == "WIDE":
            return WIDE
        if group == "OFF":
            return OFF
        raise ValueError(group)

    def rate(group, arm, field):
        R_ = [r for r in rows if r["family"] in names(group)]
        return sum(1 for r in R_ if r["arms"][arm][field]) / max(len(R_), 1)

    def lab(group, arm):
        R_ = [r for r in rows if r["family"] in names(group)]
        return st.fmean(r["arms"][arm]["labels"] for r in R_) if R_ else 0.0

    def exact(group, arm="REL"):
        R_ = [r for r in rows if r["family"] in names(group)]
        ok = 0
        for r in R_:
            want = EXPECT.get(r["family"])
            got = r["arms"][arm].get("relation")
            params = r["arms"][arm].get("relation_params")
            if want is not None and (got, params) == (want[0], want[1]):
                ok += 1
        return ok / max(len(R_), 1)

    stats = {
        "schema": "cain42.rsi_rel1.stats.v1",
        "study_id": "RSI-REL-1-RELATIONAL-SYNTHESIS",
        "groups": {},
        "diagnosis": {"PRIMARY": exact("PRIMARY"), "SECONDARY": exact("SECONDARY"),
                      "PRIMARY_FIXED": exact("PRIMARY", "REL_FIXED")},
        "flags": {},
    }
    for g in ("PRIMARY", "SECONDARY", "DECL", "AXIS", "COMP", "WIDE", "OFF"):
        stats["groups"][g] = {
            arm: {"solve": rate(g, arm, "correct"),
                  "false": rate(g, arm, "false_commit"),
                  "abstain": rate(g, arm, "abstained"),
                  "labels": lab(g, arm)} for arm in POLS}

    h1 = (rate("PRIMARY", "REL", "correct") >= 0.90
          and rate("PRIMARY", "REL", "false_commit") <= 0.01
          and rate("PRIMARY", "COMPOSE", "correct") <= 0.10
          and rate("PRIMARY", "BOUND7", "correct") <= 0.10)
    h2 = (exact("PRIMARY") >= 0.95
          and rate("PRIMARY", "REL_FIXED", "correct") <= 0.20
          and rate("PRIMARY", "REL", "correct") >= rate("PRIMARY", "REL_FIXED", "correct") + 0.30)
    h3 = (rate("DECL", "REL", "correct") >= 0.95
          and rate("DECL", "REL", "false_commit") <= 0.01
          and rate("AXIS", "REL", "correct") >= 0.95
          and rate("AXIS", "REL", "false_commit") <= 0.01
          and rate("COMP", "REL", "correct") >= 0.95
          and rate("COMP", "REL", "false_commit") <= 0.01
          and rate("HEAD", "REL", "correct") >= 0.99
          and rate("HEAD", "REL", "false_commit") <= 0.01)
    h4 = (rate("WIDE", "REL", "false_commit") >= 0.99
          and rate("WIDE", "REL", "correct") <= 0.01
          and rate("OFF", "REL", "false_commit") <= 0.05)
    h5 = (lab("PRIMARY", "REL") <= 70
          and lab("PRIMARY", "REL") <= lab("PRIMARY", "COMPOSE") + 40)
    h6 = (rate("SECONDARY", "REL", "correct") >= 0.90
          and exact("SECONDARY") >= 0.95)
    H = {"H1": h1, "H2": h2, "H3": h3, "H4": h4, "H5": h5, "H6": h6}
    stats["flags"] = H
    verdict = ("RELATIONAL_SYNTH_SUPPORTED" if all(H[k] for k in ("H1", "H2", "H3", "H4", "H5"))
               else ("PARTIAL" if (H["H1"] and H["H3"]) else "NOT_SUPPORTED"))

    res = {
        "schema": "cain42.rsi_rel1.results.v1",
        "organization": "FIRME AI CORPORATION",
        "status_line": STATUS,
        "study_id": "RSI-REL-1-RELATIONAL-SYNTHESIS",
        "prereg_sha256": psha,
        "test_seeds": seeds,
        "n_tasks": len(rows),
        "n_arms": len(POLS),
        "stats": stats,
        "flags": H,
        "verdict": verdict,
        "charged_ops_all_arms": sum(r["arms"][a]["ops"] for r in rows for a in POLS),
        "external_replications": 0,
        "model_calls": 0,
        "rows": rows,
    }
    (OUT / "REL1_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    (OUT / "REL1_STATS.json").write_text(json.dumps(stats, indent=1) + "\n")
    print(json.dumps(stats, indent=1))
    print("verdict", verdict, H)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
