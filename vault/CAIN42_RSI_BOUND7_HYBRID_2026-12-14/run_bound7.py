#!/usr/bin/env python3
"""RSI-BOUND-7 — hybrid ladder: recover MAG60_72 at +1 label over the scaled ladder."""
from __future__ import annotations
import hashlib, json, pathlib, statistics as st, sys, time
REPO = pathlib.Path("/root/cain-studio-platform"); sys.path.insert(0, str(REPO))
from cain.meta_evo_v3.phase4_rsi_so2 import get_drand_beacon, tsr_stamp  # noqa: E402
from cain.meta_evo_v10 import label_bound as L  # noqa: E402
from cain.meta_evo_v10 import multi_axis as M  # noqa: E402
from cain.meta_evo_v10 import multi_axis_v2 as M2  # noqa: E402
from cain.meta_evo_v10 import observability_limit as O  # noqa: E402
from cain.meta_evo_v10 import tiered_cover as T  # noqa: E402
from cain.meta_evo_v10 import tiered_cover_v2 as T2  # noqa: E402

OUT = REPO / "CAIN42_RSI_BOUND7_HYBRID_2026-12-14"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
DEV_SEEDS = (99881, 99882, 99883); N_TEST = 12; PER = 16
HYBRID = (1, 3, 9, 27, 65, 81, 243, 729, 2187)
POLS = ("OLD", "SCALED", "HYBRID", "FULL_EDGE", "COVER", "REFUSE")


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def cells():
    return [("LEN20_38", M.len_band(20, 38), "len"), ("MAG20_38", M.mag_band(20, 38), "mag"),
            ("LEN60_72", M.len_band(60, 72), "len"), ("MAG60_72", M.mag_band(60, 72), "mag")]


def main():
    OUT.mkdir(exist_ok=True)
    fams_dom, dom, sets = L.candidate_sets(); pats = L.unique_patterns(sets)
    priorB = L.prior_weights(fams_dom, {"tail": 0.6, "band": 0.2, "coincident": 0.1, "head": 0.1})
    _, polB = L.dp(priorB, pats, R=4)
    DECL = O.get_families(); AX = cells()
    FAMS = [("DECL", f.name, f, None) for f in DECL] + \
        [("AXIS", n, f, ax) for n, f, ax in AX] + [
            ("UNION", "UNION20_38", M.union_band(20, 38), None)]

    def run_seed(seed):
        rows = []
        for group, name, fam, ax in FAMS:
            for i in range(PER):
                t = O.build_task(fam, seed * 100 + i)
                arms = {
                    "OLD": T.evaluate_detect_synth(t, polB, pats, true_axis=ax, R=4),
                    "SCALED": T2.evaluate_detect_synth(t, polB, pats, true_axis=ax,
                                                      ladder_v=M2.LADDER_SCALED, bracket=True,
                                                      edge_test=True, R=4),
                    "HYBRID": T2.evaluate_detect_synth(t, polB, pats, true_axis=ax,
                                                      ladder_v=HYBRID, bracket=True,
                                                      edge_test=True, R=4),
                    "FULL_EDGE": T2.evaluate_detect_synth(t, polB, pats, true_axis=ax,
                                                         ladder_v=M2.LADDER_FULL, bracket=True,
                                                         edge_test=True, R=4),
                    "COVER": L.evaluate_dp(t, polB, pats, R=4),
                    "REFUSE": M2.evaluate(t, arm="REFUSE", ladder_v=HYBRID),
                }
                rows.append({"seed": seed, "group": group, "family": name, "i": i, "arms": arms})
        return rows

    pre_path = OUT / "BOUND7_PREREGISTRATION.json"
    if pre_path.exists():
        pre = json.loads(pre_path.read_text()); seeds = pre["test_seeds"]; psha = sha(pre_path)
        print("RESUMED", psha[:16], flush=True)
    else:
        beacon = get_drand_beacon(); used = set(DEV_SEEDS)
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
        b = bytes.fromhex(beacon["randomness"]); seeds = []; i = 0
        while len(seeds) < N_TEST:
            s = int.from_bytes(hashlib.sha256(b + b"|bound7|" + i.to_bytes(4, "big")).digest()[:4],
                               "big") % 80000 + 60000
            if s not in used and s not in seeds:
                seeds.append(s)
            i += 1
        pre = {"schema": "cain42.rsi_bound7.preregistration.v1", "organization": "FIRME AI CORPORATION",
               "status_line": STATUS, "study_id": "RSI-BOUND-7-HYBRID",
               "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               "question": ("Can a minimal hybrid ladder (scaled + 65) recover the scaled-ladder "
                            "MAG60_72 miss at <=35 labels on large tails?"),
               "hybrid_ladder": list(HYBRID),
               "mechanism": {"scaled": "BOUND-6 scaled ladder {1,3,9,27,81,243,729,2187}",
                             "hybrid": "scaled + 65 (declared cell boundary)",
                             "full": "BOUND-6 full ladder",
                             "tier": "BOUND-6 detect-synth with bracket + tail-edge test"},
               "hypotheses": {
                   "H1": "HYBRID MAG60_72 solve >=0.95; SCALED MAG60_72 solve <=0.05 (miss + fix).",
                   "H2": "HYBRID pooled DECL solve >=0.90 and large tails >=0.90, false <=0.01.",
                   "H3": "HYBRID large-tail labels <=35.",
                   "H4": "HYBRID axis cells solve >=0.95; union false <=0.05/solve <=0.10; head false <=0.01/solve >=0.99; coincident false >=0.99.",
                   "H5": "FULL_EDGE axis 1.000 and large labels <=40 (BOUND-6 replication).",
                   "H6": "HYBRID DECL and large labels <= SCALED + 1.5 (cost of the fix)."},
               "decision": "HYBRID_LADDER_SUPPORTED iff H1,H2,H3,H4; PARTIAL iff H1,H2,H4; else NOT_SUPPORTED.",
               "primary_endpoint": "HYBRID MAG60_72 + pooled DECL at <=35 large labels",
               "sample": {"dev_seeds": list(DEV_SEEDS), "n_test_seeds": N_TEST,
                          "per_family_per_seed": PER, "families": [f[1] for f in FAMS],
                          "test_seeds": seeds, "test_seeds_derived_from": beacon,
                          "excluded_existing_seeds": len(used)},
               "test_seeds": seeds,
               "preflight": {"test_dev_seed_disjoint": not (set(seeds) & set(DEV_SEEDS)),
                             "code_hashes_present": True},
               "code_sha256": {"cain/meta_evo_v10/multi_axis_v2.py": sha(REPO / "cain/meta_evo_v10/multi_axis_v2.py"),
                               "cain/meta_evo_v10/tiered_cover_v2.py": sha(REPO / "cain/meta_evo_v10/tiered_cover_v2.py"),
                               "cain/meta_evo_v10/multi_axis.py": sha(REPO / "cain/meta_evo_v10/multi_axis.py"),
                               "cain/meta_evo_v10/tiered_cover.py": sha(REPO / "cain/meta_evo_v10/tiered_cover.py"),
                               "cain/meta_evo_v10/label_bound.py": sha(REPO / "cain/meta_evo_v10/label_bound.py")},
               "external_replications": 0, "model_calls": 0}
        pre_path.write_text(json.dumps(pre, indent=1) + "\n")
        ok, tsa = tsr_stamp(pre_path); psha = sha(pre_path)
        (OUT / "BOUND7_FREEZE.json").write_text(json.dumps(
            {"prereg_sha256": psha, "rfc3161_verified": bool(ok), "tsa": tsa}, indent=1) + "\n")
        print("PREREG", psha[:16], ok, tsa, seeds, flush=True)

    ckpt = OUT / "CHECKPOINT.jsonl"; done = {}
    if ckpt.exists():
        for line in ckpt.read_text().splitlines():
            if line.strip():
                rec = json.loads(line); done[str(rec["seed"])] = rec
    for s in seeds:
        if str(s) in done:
            continue
        rows = run_seed(s); rec = {"seed": s, "rows": rows}
        with ckpt.open("a") as fh:
            fh.write(json.dumps(rec) + "\n")
        done[str(s)] = rec; print("seed", s, "done", flush=True)
    rows = [r for s in seeds for r in done[str(s)]["rows"]]
    _seen = {}
    for r in rows:
        _seen[(r["seed"], r["family"], r["i"])] = r
    rows = list(_seen.values())

    DECL_NONEMPTY = [f.name for f in DECL if f.f > 0]
    LARGE = ["TAIL_MAG_513", "TAIL_MAG_1025"]
    AXNAMES = [n for n, _f, _ax in AX]

    def rate(names, arm, field):
        R = [r for r in rows if r["family"] in names]
        return sum(1 for r in R if r["arms"][arm][field]) / max(len(R), 1)

    def lab(names, arm):
        R = [r for r in rows if r["family"] in names]
        return st.fmean(r["arms"][arm]["labels"] for r in R) if R else 0

    h1 = rate(["MAG60_72"], "HYBRID", "correct") >= 0.95 and rate(["MAG60_72"], "SCALED", "correct") <= 0.05
    h2 = (rate(DECL_NONEMPTY, "HYBRID", "correct") >= 0.90
          and rate(LARGE, "HYBRID", "correct") >= 0.90
          and rate(LARGE, "HYBRID", "false_commit") <= 0.01)
    h3 = lab(LARGE, "HYBRID") <= 35
    h4 = (rate(AXNAMES, "HYBRID", "correct") >= 0.95
          and rate(["UNION20_38"], "HYBRID", "false_commit") <= 0.05
          and rate(["UNION20_38"], "HYBRID", "correct") <= 0.10
          and rate(["HEAD_ONLY"], "HYBRID", "false_commit") <= 0.01
          and rate(["HEAD_ONLY"], "HYBRID", "correct") >= 0.99
          and rate(["COINCIDENT"], "HYBRID", "false_commit") >= 0.99)
    h5 = rate(AXNAMES, "FULL_EDGE", "correct") >= 0.99 and lab(LARGE, "FULL_EDGE") <= 40
    h6 = (lab(DECL_NONEMPTY, "HYBRID") <= lab(DECL_NONEMPTY, "SCALED") + 1.5
          and lab(LARGE, "HYBRID") <= lab(LARGE, "SCALED") + 1.5)
    H = {"H1": h1, "H2": h2, "H3": h3, "H4": h4, "H5": h5, "H6": h6}
    verdict = ("HYBRID_LADDER_SUPPORTED" if all(H[k] for k in ("H1", "H2", "H3", "H4"))
               else ("PARTIAL" if all(H[k] for k in ("H1", "H2", "H4")) else "NOT_SUPPORTED"))
    stats = {"schema": "cain42.rsi_bound7.stats.v1", "study_id": "RSI-BOUND-7-HYBRID",
             "pooled": {
                 "DECL": {a: {"solve": rate(DECL_NONEMPTY, a, "correct"),
                              "false": rate(DECL_NONEMPTY, a, "false_commit"),
                              "labels": lab(DECL_NONEMPTY, a)} for a in POLS},
                 "LARGE": {a: {"solve": rate(LARGE, a, "correct"),
                               "false": rate(LARGE, a, "false_commit"),
                               "labels": lab(LARGE, a)} for a in POLS},
                 "AXIS_CELLS": {n: {a: {"solve": rate([n], a, "correct"),
                                         "labels": lab([n], a)} for a in POLS} for n in AXNAMES},
                 "UNION": {a: {"solve": rate(["UNION20_38"], a, "correct"),
                               "false": rate(["UNION20_38"], a, "false_commit")} for a in POLS},
                 "HEAD": {a: {"solve": rate(["HEAD_ONLY"], a, "correct"),
                              "false": rate(["HEAD_ONLY"], a, "false_commit")} for a in POLS},
                 "COIN": {a: {"false": rate(["COINCIDENT"], a, "false_commit")} for a in POLS}},
             "flags": H}
    res = {"schema": "cain42.rsi_bound7.results.v1", "organization": "FIRME AI CORPORATION",
           "status_line": STATUS, "study_id": "RSI-BOUND-7-HYBRID",
           "prereg_sha256": psha, "test_seeds": seeds, "n_tasks": len(rows), "n_arms": len(POLS),
           "stats": stats, "flags": H, "verdict": verdict,
           "charged_ops_all_arms": sum(r["arms"][a]["ops"] for r in rows for a in POLS),
           "external_replications": 0, "model_calls": 0, "rows": rows}
    (OUT / "BOUND7_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    (OUT / "BOUND7_STATS.json").write_text(json.dumps(stats, indent=1) + "\n")
    print(json.dumps(stats, indent=1)); print("verdict", verdict, H)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
