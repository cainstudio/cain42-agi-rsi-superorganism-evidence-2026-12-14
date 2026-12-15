#!/usr/bin/env python3
"""RSI-REL-3 — piecewise/conditional relational synthesis vs REL-2/COMPOSE/BOUND-7."""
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
from cain.meta_evo_v10 import piecewise_synth as P  # noqa: E402
from cain.meta_evo_v10 import relational_synth as R1  # noqa: E402
from cain.meta_evo_v10 import tiered_cover_v2 as T2  # noqa: E402

OUT = REPO / "CAIN42_RSI_REL3_2026-12-14"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
DEV_SEEDS = (99931, 99932, 99933)
N_TEST = 8
PER = 12
HYBRID = (1, 3, 9, 27, 65, 81, 243, 729, 2187)
POLS = ("PW", "PW_FIXED", "REL2", "COMPOSE", "BOUND7", "REFUSE")

PW_EXPECT = {
    "PW_RING_SUM": str(("len", 24, ("ring", (400, 1600)), ("sum", (40, 80)))),
    "PW_SUM_RING": str(("len", 32, ("sum", (40, 80)), ("ring", (1600, 6400)))),
    "PW_DIAG_SUM": str(("len", 32, ("diff", (8,)), ("sum", (96, 160)))),
    "PW_RATIO_SUM": str(("v", 48, ("ratio", (2, 4)), ("sum", (40, 80)))),
    "PW_XOR_RING": str(("v", 32, ("xor", (20, 20)), ("ring", (400, 1600)))),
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

    PW = P.families()
    NM = N.families()
    DECL = [f for f in O.get_families() if f.name != "COINCIDENT"]
    REL1 = [f for f in R1.families() if f.name not in ("COINCIDENT_WIDE", "OFF_CIRCLE")]
    AX = cells()
    COMP = C.families()
    WIDE = N.coincident_wide()
    OFF = N.off_checker()

    FAMS = [("PW", f.name, f, None) for f in PW] + \
        [("REL2", f.name, f, None) for f in NM] + \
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
                    "PW": P.evaluate_pw(t, polB, pats, true_axis=ax, R=4, active=True),
                    "PW_FIXED": P.evaluate_pw(t, polB, pats, true_axis=ax, R=4, active=False),
                    "REL2": N.evaluate_rel2(t, polB, pats, true_axis=ax, R=4, active=True),
                    "COMPOSE": C.evaluate_compose(t, polB, pats, true_axis=ax, R=4),
                    "BOUND7": T2.evaluate_detect_synth(t, polB, pats, true_axis=ax,
                                                       ladder_v=HYBRID, bracket=True,
                                                       edge_test=True, R=4),
                    "REFUSE": M2.evaluate(t, arm="REFUSE", ladder_v=HYBRID),
                }
                rows.append({"seed": seed, "group": group, "family": name, "i": i,
                             "arms": arms})
        return rows

    pre_path = OUT / "REL3_PREREGISTRATION.json"
    if pre_path.exists():
        pre = json.loads(pre_path.read_text())
        seeds = pre["test_seeds"]
        psha = sha(pre_path)
        print("RESUMED", psha[:16], flush=True)
    else:
        beacon = get_drand_beacon()
        b = bytes.fromhex(beacon["randomness"])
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
        seeds, i = [], 0
        while len(seeds) < N_TEST:
            s = int.from_bytes(hashlib.sha256(b + b"|rel3|" + i.to_bytes(4, "big")).digest()[:4],
                               "big") % 80000 + 60000
            if s not in used and s not in seeds:
                seeds.append(s)
            i += 1
        pre = {
            "schema": "cain42.rsi_rel3.preregistration.v1",
            "organization": "FIRME AI CORPORATION", "status_line": STATUS,
            "study_id": "RSI-REL-3-PIECEWISE",
            "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "question": ("Can a declared piecewise/conditional relational grammar recover truths "
                         "whose relation changes across declared regions, where REL-2's global "
                         "relation false-commits or abstains?"),
            "mechanism": {
                "PW": "piecewise grammar: split on len or max; branch relation on each side; "
                      "active version space; REL-2 prior retained only when consistent on a "
                      "cross-region audit",
                "PW_FIXED": "same grammar and initial probes, no active discrimination",
                "REL2": "global non-monotone relational tier",
                "COMPOSE": "axis-aligned union/intersection tier",
                "BOUND7": "hybrid-ladder detect-synth tier",
                "REFUSE": "abstain after the axis audit",
            },
            "grammar": {
                "splits": ["len<20", "len<24", "len<32", "len<40", "len<48",
                           "v<24", "v<32", "v<48"],
                "branches": ["ring", "sum_band", "diff_line", "sum_gt", "ratio_band",
                             "xor_half", "false"],
                "n_candidates": len(P.CANDS),
            },
            "hypotheses": {
                "H1": "PW solve >=0.90, false <=0.01, exact piecewise >=0.95; REL2 solve <=0.10 on the five piecewise families.",
                "H2": "PW exact >=0.95 and PW solve >= PW_FIXED + 0.20.",
                "H3": "No regression: REL2 rings/XOR solve >=0.95/false <=0.01; REL1, DECL, AXIS, COMP, HEAD solve >=0.95/false <=0.01.",
                "H4": "COINCIDENT_WIDE false >=0.99/solve <=0.01; OFF_CHECKER abstain >=0.99/false <=0.01.",
                "H5": "PW mean labels <=140 and <= REL2 mean +70.",
                "H6": "Exact piecewise recovery on all five families >=0.95.",
            },
            "decision": "PIECEWISE_SYNTH_SUPPORTED iff H1-H6; PARTIAL iff H1,H3; else NOT_SUPPORTED.",
            "primary_endpoint": "exact piecewise recovery at false <=0.01",
            "sample": {"dev_seeds": list(DEV_SEEDS), "n_test_seeds": N_TEST,
                       "per_family_per_seed": PER,
                       "families": [f[1] for f in FAMS],
                       "test_seeds": seeds, "test_seeds_derived_from": beacon,
                       "excluded_existing_seeds": len(used)},
            "test_seeds": seeds,
            "preflight": {"test_dev_seed_disjoint": not (set(seeds) & set(DEV_SEEDS)),
                          "code_hashes_present": True,
                          "declared_grammar_only": True},
            "code_sha256": {
                "cain/meta_evo_v10/piecewise_synth.py": sha(REPO / "cain/meta_evo_v10/piecewise_synth.py"),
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
        (OUT / "REL3_FREEZE.json").write_text(json.dumps(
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

    PW_NAMES = [f.name for f in PW]
    REL2_NAMES = [f.name for f in NM]
    REL1_NAMES = [f.name for f in REL1]
    DECL_NAMES = [f.name for f in DECL]
    AX_NAMES = [n for n, _f, _ax in AX]
    COMP_NAMES = [f.name for f in COMP]

    def names(group):
        return {"PW": PW_NAMES, "REL2": REL2_NAMES, "REL1": REL1_NAMES,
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
            want = PW_EXPECT.get(r["family"])
            got = r["arms"][arm].get("piecewise")
            if want is not None and got is not None and got[0] == want:
                ok += 1
        return ok / max(len(R_), 1)

    stats = {"schema": "cain42.rsi_rel3.stats.v1",
             "study_id": "RSI-REL-3-PIECEWISE", "groups": {},
             "exact": {"PW": {"PW": exact("PW", "PW"), "PW_FIXED": exact("PW", "PW_FIXED")}},
             "flags": {}}
    for g in ("PW", "REL2", "REL1", "DECL", "AXIS", "COMP", "HEAD", "WIDE", "OFF"):
        stats["groups"][g] = {
            arm: {"solve": rate(g, arm, "correct"),
                  "false": rate(g, arm, "false_commit"),
                  "abstain": rate(g, arm, "abstained"),
                  "labels": lab(g, arm)} for arm in POLS}
    h1 = (rate("PW", "PW", "correct") >= 0.90
          and rate("PW", "PW", "false_commit") <= 0.01
          and exact("PW", "PW") >= 0.95
          and rate("PW", "REL2", "correct") <= 0.10)
    h2 = (exact("PW", "PW") >= 0.95
          and rate("PW", "PW", "correct") >= rate("PW", "PW_FIXED", "correct") + 0.20)
    h3 = (rate("REL2", "PW", "correct") >= 0.95
          and rate("REL2", "PW", "false_commit") <= 0.01
          and rate("REL1", "PW", "correct") >= 0.95
          and rate("REL1", "PW", "false_commit") <= 0.01
          and rate("DECL", "PW", "correct") >= 0.95
          and rate("DECL", "PW", "false_commit") <= 0.01
          and rate("AXIS", "PW", "correct") >= 0.95
          and rate("AXIS", "PW", "false_commit") <= 0.01
          and rate("COMP", "PW", "correct") >= 0.95
          and rate("COMP", "PW", "false_commit") <= 0.01
          and rate("HEAD", "PW", "correct") >= 0.95
          and rate("HEAD", "PW", "false_commit") <= 0.01)
    h4 = (rate("WIDE", "PW", "false_commit") >= 0.99
          and rate("WIDE", "PW", "correct") <= 0.01
          and rate("OFF", "PW", "abstained") >= 0.99
          and rate("OFF", "PW", "false_commit") <= 0.01)
    h5 = (lab("PW", "PW") <= 140
          and lab("PW", "PW") <= lab("PW", "REL2") + 70)
    h6 = exact("PW", "PW") >= 0.95
    H = {"H1": h1, "H2": h2, "H3": h3, "H4": h4, "H5": h5, "H6": h6}
    stats["flags"] = H
    verdict = ("PIECEWISE_SYNTH_SUPPORTED" if all(H.values())
               else ("PARTIAL" if (H["H1"] and H["H3"]) else "NOT_SUPPORTED"))
    res = {"schema": "cain42.rsi_rel3.results.v1", "organization": "FIRME AI CORPORATION",
           "status_line": STATUS, "study_id": "RSI-REL-3-PIECEWISE",
           "prereg_sha256": psha, "test_seeds": seeds, "n_tasks": len(rows),
           "n_arms": len(POLS), "stats": stats, "flags": H, "verdict": verdict,
           "charged_ops_all_arms": sum(r["arms"][a]["ops"] for r in rows for a in POLS),
           "external_replications": 0, "model_calls": 0, "rows": rows}
    (OUT / "REL3_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    (OUT / "REL3_STATS.json").write_text(json.dumps(stats, indent=1) + "\n")
    print(json.dumps(stats, indent=1))
    print("verdict", verdict, H)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
