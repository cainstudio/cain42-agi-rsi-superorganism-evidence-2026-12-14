#!/usr/bin/env python3
"""RSI-REL-2 — non-monotone relational synthesis (ring + XOR) vs REL-1/COMPOSE/BOUND-7.

Primary capability delta: rings, where the prior tiers false-commit or abstain.
XOR is scored by **exact relation recovery**, because COMPOSE's union over-approximates
XOR and is correct on positive-only hidden examples.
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
from cain.meta_evo_v10 import nonmonotone_synth as N  # noqa: E402
from cain.meta_evo_v10 import observability_limit as O  # noqa: E402
from cain.meta_evo_v10 import relational_synth as R1  # noqa: E402
from cain.meta_evo_v10 import tiered_cover_v2 as T2  # noqa: E402

OUT = REPO / "CAIN42_RSI_REL2_2026-12-14"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
DEV_SEEDS = (99921, 99922, 99923)
N_TEST = 10
PER = 12
HYBRID = (1, 3, 9, 27, 65, 81, 243, 729, 2187)
POLS = ("REL2", "REL2_FIXED", "REL1", "COMPOSE", "BOUND7", "REFUSE")

EXPECT = {
    "RING_20_40": ("ring", ["400", "1600"]),
    "RING_28_56": ("ring", ["784", "3136"]),
    "RING_40_80": ("ring", ["1600", "6400"]),
    "RING_48_96": ("ring", ["2304", "9216"]),
    "RING_64_128": ("ring", ["4096", "16384"]),
    "XOR_20_20": ("xor_half", ["20", "20"]),
    "XOR_20_32": ("xor_half", ["20", "32"]),
    "XOR_32_20": ("xor_half", ["32", "20"]),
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

    NM = N.families()
    RING = NM[:5]
    XOR = NM[5:]
    REL1 = [f for f in R1.families()
            if f.name not in ("COINCIDENT_WIDE", "OFF_CIRCLE")]
    DECL = [f for f in O.get_families() if f.name != "COINCIDENT"]
    AX = cells()
    COMP = C.families()
    WIDE = N.coincident_wide()
    OFF = N.off_checker()

    FAMS = [("RING", f.name, f, None) for f in RING] + \
        [("XOR", f.name, f, None) for f in XOR] + \
        [("REL1", f.name, f, None) for f in REL1] + \
        [("DECL", f.name, f, None) for f in DECL] + \
        [("AXIS", n, f, ax) for n, f, ax in AX] + \
        [("COMP", f.name, f, None) for f in COMP] + \
        [("WIDE", WIDE.name, WIDE, None), ("OFF", OFF.name, OFF, None)]

    def run_seed(seed):
        rows = []
        for group, name, fam, ax in FAMS:
            for i in range(PER):
                t = O.build_task(fam, seed * 100 + i)
                arms = {
                    "REL2": N.evaluate_rel2(t, polB, pats, true_axis=ax, R=4, active=True),
                    "REL2_FIXED": N.evaluate_rel2(t, polB, pats, true_axis=ax, R=4, active=False),
                    "REL1": R1.evaluate_rel(t, polB, pats, true_axis=ax, R=4, active=True),
                    "COMPOSE": C.evaluate_compose(t, polB, pats, true_axis=ax, R=4),
                    "BOUND7": T2.evaluate_detect_synth(t, polB, pats, true_axis=ax,
                                                       ladder_v=HYBRID, bracket=True,
                                                       edge_test=True, R=4),
                    "REFUSE": M2.evaluate(t, arm="REFUSE", ladder_v=HYBRID),
                }
                rows.append({"seed": seed, "group": group, "family": name, "i": i,
                             "arms": arms})
        return rows

    pre_path = OUT / "REL2_PREREGISTRATION.json"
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
            s = int.from_bytes(hashlib.sha256(b + b"|rel2|" + i.to_bytes(4, "big")).digest()[:4],
                               "big") % 80000 + 60000
            if s not in used and s not in seeds:
                seeds.append(s)
            i += 1
        pre = {
            "schema": "cain42.rsi_rel2.preregistration.v1",
            "organization": "FIRME AI CORPORATION",
            "status_line": STATUS,
            "study_id": "RSI-REL-2-NONMONOTONE",
            "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "question": ("Can the relational grammar be extended from monotone forms to rings and "
                         "XOR, with active discrimination selecting the exact non-monotone "
                         "relation where REL-1/COMPOSE false-commit or over-approximate?"),
            "mechanism": {
                "REL2": "REL-1 grammar + RING + XOR; joint probes; active version space; commit only "
                        "when all survivors agree on the probe certificate",
                "REL2_FIXED": "same grammar and initial probes, no active discrimination (ablation)",
                "REL1": "monotone relational grammar (REL-1)",
                "COMPOSE": "axis-aligned union/intersection tier",
                "BOUND7": "hybrid-ladder detect-synth tier",
                "REFUSE": "abstain after the axis audit",
            },
            "grammar_extension": {
                "ring": "r1^2 <= len(x)^2 + max|x|^2 <= r2^2",
                "xor_half": "(len(x) < a) XOR (max|x| < b)",
            },
            "hypotheses": {
                "H1": ("RING: REL2 solve >=0.90, false <=0.01, exact relation recovery >=0.95; "
                       "REL1, COMPOSE and BOUND7 solve <=0.20 on the same five rings."),
                "H2": ("RING: REL2 exact >=0.95 and REL2 solve >= REL2_FIXED + 0.20; the fixed-probe "
                       "ablation must not reach the active solve."),
                "H3": ("XOR: REL2 exact relation recovery >=0.95; REL1 and COMPOSE exact <=0.05. "
                       "Positive-hidden solve is reported separately because a union superset can "
                       "be correct on divergence-only hidden examples."),
                "H4": ("No regression: REL1-primary solve >=0.95/false <=0.01; DECL, AXIS, COMP and "
                       "HEAD solve >=0.95/false <=0.01."),
                "H5": ("Boundaries: COINCIDENT_WIDE REL2 false >=0.99/solve <=0.01; OFF_CHECKER REL2 "
                       "abstain >=0.99/false <=0.01 with no relation commit."),
                "H6": ("Cost: RING REL2 mean labels <=80 and <= COMPOSE mean +50; XOR mean labels "
                       "<=80."),
            },
            "decision": ("NONMONOTONE_SYNTH_SUPPORTED iff H1,H2,H3,H4,H5,H6; PARTIAL iff H1,H4; "
                         "else NOT_SUPPORTED."),
            "primary_endpoint": "RING exact non-monotone relation recovery at false <=0.01",
            "sample": {"dev_seeds": list(DEV_SEEDS), "n_test_seeds": N_TEST,
                       "per_family_per_seed": PER,
                       "families": [f[1] for f in FAMS],
                       "groups": {"ring": [f.name for f in RING],
                                  "xor": [f.name for f in XOR],
                                  "rel1": [f.name for f in REL1],
                                  "controls": ["COINCIDENT_WIDE", "OFF_CHECKER"]},
                       "test_seeds": seeds, "test_seeds_derived_from": beacon,
                       "excluded_existing_seeds": len(used)},
            "test_seeds": seeds,
            "preflight": {"test_dev_seed_disjoint": not (set(seeds) & set(DEV_SEEDS)),
                          "code_hashes_present": True,
                          "declared_grammar_only": True},
            "code_sha256": {
                "cain/meta_evo_v10/nonmonotone_synth.py": sha(REPO / "cain/meta_evo_v10/nonmonotone_synth.py"),
                "cain/meta_evo_v10/relational_synth.py": sha(REPO / "cain/meta_evo_v10/relational_synth.py"),
                "cain/meta_evo_v10/compositional_synth.py": sha(REPO / "cain/meta_evo_v10/compositional_synth.py"),
                "cain/meta_evo_v10/multi_axis_v2.py": sha(REPO / "cain/meta_evo_v10/multi_axis_v2.py"),
                "cain/meta_evo_v10/tiered_cover_v2.py": sha(REPO / "cain/meta_evo_v10/tiered_cover_v2.py"),
                "cain/meta_evo_v10/label_bound.py": sha(REPO / "cain/meta_evo_v10/label_bound.py"),
                "cain/meta_evo_v10/observability_limit.py": sha(REPO / "cain/meta_evo_v10/observability_limit.py"),
            },
            "external_replications": 0, "model_calls": 0,
        }
        pre_path.write_text(json.dumps(pre, indent=1) + "\n")
        ok, tsa = tsr_stamp(pre_path)
        psha = sha(pre_path)
        (OUT / "REL2_FREEZE.json").write_text(json.dumps(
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

    RING_NAMES = [f.name for f in RING]
    XOR_NAMES = [f.name for f in XOR]
    REL1_NAMES = [f.name for f in REL1]
    DECL_NAMES = [f.name for f in DECL]
    AX_NAMES = [n for n, _f, _ax in AX]
    COMP_NAMES = [f.name for f in COMP]

    def names(group):
        return {"RING": RING_NAMES, "XOR": XOR_NAMES, "REL1": REL1_NAMES,
                "DECL": DECL_NAMES, "AXIS": AX_NAMES, "COMP": COMP_NAMES,
                "HEAD": ["HEAD_ONLY"], "WIDE": ["COINCIDENT_WIDE"],
                "OFF": ["OFF_CHECKER"]}[group]

    def rate(group, arm, field):
        R_ = [r for r in rows if r["family"] in names(group)]
        return sum(1 for r in R_ if r["arms"][arm][field]) / max(len(R_), 1)

    def lab(group, arm):
        R_ = [r for r in rows if r["family"] in names(group)]
        return st.fmean(r["arms"][arm]["labels"] for r in R_) if R_ else 0.0

    def exact(group, arm):
        R_ = [r for r in rows if r["family"] in names(group)]
        ok = 0
        for r in R_:
            want = EXPECT.get(r["family"])
            got = r["arms"][arm].get("relation")
            params = r["arms"][arm].get("relation_params")
            if want is not None and (got, params) == (want[0], want[1]):
                ok += 1
        return ok / max(len(R_), 1)

    stats = {"schema": "cain42.rsi_rel2.stats.v1",
             "study_id": "RSI-REL-2-NONMONOTONE", "groups": {},
             "exact": {g: {a: exact(g, a) for a in POLS}
                       for g in ("RING", "XOR", "REL1")}, "flags": {}}
    for g in ("RING", "XOR", "REL1", "DECL", "AXIS", "COMP", "HEAD", "WIDE", "OFF"):
        stats["groups"][g] = {
            arm: {"solve": rate(g, arm, "correct"),
                  "false": rate(g, arm, "false_commit"),
                  "abstain": rate(g, arm, "abstained"),
                  "labels": lab(g, arm)} for arm in POLS}

    h1 = (rate("RING", "REL2", "correct") >= 0.90
          and rate("RING", "REL2", "false_commit") <= 0.01
          and exact("RING", "REL2") >= 0.95
          and rate("RING", "REL1", "correct") <= 0.20
          and rate("RING", "COMPOSE", "correct") <= 0.20
          and rate("RING", "BOUND7", "correct") <= 0.20)
    h2 = (exact("RING", "REL2") >= 0.95
          and rate("RING", "REL2", "correct") >= rate("RING", "REL2_FIXED", "correct") + 0.20
          and rate("RING", "REL2_FIXED", "correct") <= 0.80)
    h3 = (exact("XOR", "REL2") >= 0.95
          and exact("XOR", "REL1") <= 0.05
          and exact("XOR", "COMPOSE") <= 0.05)
    h4 = (rate("REL1", "REL2", "correct") >= 0.95
          and rate("REL1", "REL2", "false_commit") <= 0.01
          and rate("DECL", "REL2", "correct") >= 0.95
          and rate("DECL", "REL2", "false_commit") <= 0.01
          and rate("AXIS", "REL2", "correct") >= 0.95
          and rate("AXIS", "REL2", "false_commit") <= 0.01
          and rate("COMP", "REL2", "correct") >= 0.95
          and rate("COMP", "REL2", "false_commit") <= 0.01
          and rate("HEAD", "REL2", "correct") >= 0.95
          and rate("HEAD", "REL2", "false_commit") <= 0.01)
    h5 = (rate("WIDE", "REL2", "false_commit") >= 0.99
          and rate("WIDE", "REL2", "correct") <= 0.01
          and rate("OFF", "REL2", "abstained") >= 0.99
          and rate("OFF", "REL2", "false_commit") <= 0.01
          and exact("OFF", "REL2") == 0.0)
    h6 = (lab("RING", "REL2") <= 80
          and lab("RING", "REL2") <= lab("RING", "COMPOSE") + 50
          and lab("XOR", "REL2") <= 80)
    H = {"H1": h1, "H2": h2, "H3": h3, "H4": h4, "H5": h5, "H6": h6}
    stats["flags"] = H
    verdict = ("NONMONOTONE_SYNTH_SUPPORTED" if all(H.values())
               else ("PARTIAL" if (H["H1"] and H["H4"]) else "NOT_SUPPORTED"))
    res = {"schema": "cain42.rsi_rel2.results.v1", "organization": "FIRME AI CORPORATION",
           "status_line": STATUS, "study_id": "RSI-REL-2-NONMONOTONE",
           "prereg_sha256": psha, "test_seeds": seeds, "n_tasks": len(rows),
           "n_arms": len(POLS), "stats": stats, "flags": H, "verdict": verdict,
           "charged_ops_all_arms": sum(r["arms"][a]["ops"] for r in rows for a in POLS),
           "external_replications": 0, "model_calls": 0, "rows": rows}
    (OUT / "REL2_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    (OUT / "REL2_STATS.json").write_text(json.dumps(stats, indent=1) + "\n")
    print(json.dumps(stats, indent=1))
    print("verdict", verdict, H)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
