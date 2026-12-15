#!/usr/bin/env python3
"""RSI-COMPOSE-1 — compositional unions and intersections vs the BOUND-7 tier."""
from __future__ import annotations
import hashlib, json, pathlib, statistics as st, sys, time
REPO = pathlib.Path("/root/cain-studio-platform"); sys.path.insert(0, str(REPO))
from cain.meta_evo_v3.phase4_rsi_so2 import get_drand_beacon, tsr_stamp  # noqa: E402
from cain.meta_evo_v10 import compositional_synth as C  # noqa: E402
from cain.meta_evo_v10 import label_bound as L  # noqa: E402
from cain.meta_evo_v10 import multi_axis as M  # noqa: E402
from cain.meta_evo_v10 import multi_axis_v2 as M2  # noqa: E402
from cain.meta_evo_v10 import observability_limit as O  # noqa: E402
from cain.meta_evo_v10 import tiered_cover_v2 as T2  # noqa: E402

OUT = REPO / "CAIN42_RSI_COMPOSE1_2026-12-14"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
DEV_SEEDS = (99891, 99892, 99893); N_TEST = 12; PER = 16
HYBRID = (1, 3, 9, 27, 65, 81, 243, 729, 2187)
POLS = ("BOUND7", "COMPOSE", "REFUSE", "COVER")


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
    DECL = O.get_families(); AX = cells(); COMP = C.families()
    UNION_NAMES = [f.name for f in COMP if f.axis == "union"]
    INTER_NAMES = [f.name for f in COMP if f.axis == "inter"]
    FAMS = [("DECL", f.name, f, None) for f in DECL] + \
        [("AXIS", n, f, ax) for n, f, ax in AX] + \
        [("COMP", f.name, f, None) for f in COMP]

    def run_seed(seed):
        rows = []
        for group, name, fam, ax in FAMS:
            for i in range(PER):
                t = O.build_task(fam, seed * 100 + i)
                arms = {
                    "BOUND7": T2.evaluate_detect_synth(t, polB, pats, true_axis=ax,
                                                       ladder_v=HYBRID, bracket=True,
                                                       edge_test=True, R=4),
                    "COMPOSE": C.evaluate_compose(t, polB, pats, true_axis=ax, R=4),
                    "REFUSE": M2.evaluate(t, arm="REFUSE", ladder_v=HYBRID),
                    "COVER": L.evaluate_dp(t, polB, pats, R=4),
                }
                rows.append({"seed": seed, "group": group, "family": name, "axis": fam.axis,
                             "i": i, "arms": arms})
        return rows

    pre_path = OUT / "COMPOSE1_PREREGISTRATION.json"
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
            s = int.from_bytes(hashlib.sha256(b + b"|compose1|" + i.to_bytes(4, "big")).digest()[:4],
                               "big") % 80000 + 60000
            if s not in used and s not in seeds:
                seeds.append(s)
            i += 1
        pre = {"schema": "cain42.rsi_compose1.preregistration.v1",
               "organization": "FIRME AI CORPORATION", "status_line": STATUS,
               "study_id": "RSI-COMPOSE-1-UNION-INTERSECTION",
               "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               "question": ("Can a two-axis audit diagnose union vs intersection and synthesize "
                            "the composed predicate, where BOUND-7 refuses unions and "
                            "false-commits intersections?"),
               "mechanism": {"BOUND7": "hybrid-ladder detect-synth tier (refuses unions; misses intersections)",
                             "COMPOSE": "two-axis ladder + joint grid + composition-type diagnosis + union/intersection inference"},
               "hypotheses": {
                   "H1": "UNION COMPOSE solve >=0.90 and false <=0.01; BOUND7 solve <=0.10.",
                   "H2": "INTER COMPOSE solve >=0.50 and false <=0.01; BOUND7 solve <=0.05.",
                   "H3": "DECL COMPOSE solve >=0.95 and false <=0.01 (no regression).",
                   "H4": "AXIS COMPOSE solve >=0.90; HEAD solve >=0.99/false <=0.01; COIN false >=0.99.",
                   "H5": "Composition diagnosis accuracy >=0.95 on UNION/INTER.",
                   "H6": "COMPOSE labels: UNION <=60, INTER <=80."},
               "decision": "COMPOSITION_SYNTH_SUPPORTED iff H1-H5; PARTIAL if H1,H3,H4; else NOT_SUPPORTED.",
               "primary_endpoint": "UNION and INTER COMPOSE solve",
               "sample": {"dev_seeds": list(DEV_SEEDS), "n_test_seeds": N_TEST,
                          "per_family_per_seed": PER, "families": [f[1] for f in FAMS],
                          "test_seeds": seeds, "test_seeds_derived_from": beacon,
                          "excluded_existing_seeds": len(used)},
               "test_seeds": seeds,
               "preflight": {"test_dev_seed_disjoint": not (set(seeds) & set(DEV_SEEDS)),
                             "code_hashes_present": True},
               "code_sha256": {"cain/meta_evo_v10/compositional_synth.py": sha(REPO / "cain/meta_evo_v10/compositional_synth.py"),
                               "cain/meta_evo_v10/multi_axis_v2.py": sha(REPO / "cain/meta_evo_v10/multi_axis_v2.py"),
                               "cain/meta_evo_v10/tiered_cover_v2.py": sha(REPO / "cain/meta_evo_v10/tiered_cover_v2.py"),
                               "cain/meta_evo_v10/label_bound.py": sha(REPO / "cain/meta_evo_v10/label_bound.py")},
               "external_replications": 0, "model_calls": 0}
        pre_path.write_text(json.dumps(pre, indent=1) + "\n")
        ok, tsa = tsr_stamp(pre_path); psha = sha(pre_path)
        (OUT / "COMPOSE1_FREEZE.json").write_text(json.dumps(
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
    AXNAMES = [n for n, _f, _ax in AX]

    def rate(names, arm, field):
        R = [r for r in rows if r["family"] in names]
        return sum(1 for r in R if r["arms"][arm][field]) / max(len(R), 1)

    def lab(names, arm):
        R = [r for r in rows if r["family"] in names]
        return st.fmean(r["arms"][arm]["labels"] for r in R) if R else 0

    def diagnosis():
        R = [r for r in rows if r["family"] in UNION_NAMES + INTER_NAMES]
        ok = 0
        for r in R:
            comp = r["arms"]["COMPOSE"].get("composition")
            want = "union" if r["family"] in UNION_NAMES else "intersection"
            ok += comp == want
        return ok / max(len(R), 1)

    h1 = (rate(UNION_NAMES, "COMPOSE", "correct") >= 0.90
          and rate(UNION_NAMES, "COMPOSE", "false_commit") <= 0.01
          and rate(UNION_NAMES, "BOUND7", "correct") <= 0.10)
    h2 = (rate(INTER_NAMES, "COMPOSE", "correct") >= 0.50
          and rate(INTER_NAMES, "COMPOSE", "false_commit") <= 0.01
          and rate(INTER_NAMES, "BOUND7", "correct") <= 0.05)
    h3 = (rate(DECL_NONEMPTY, "COMPOSE", "correct") >= 0.95
          and rate(DECL_NONEMPTY, "COMPOSE", "false_commit") <= 0.01)
    h4 = (rate(AXNAMES, "COMPOSE", "correct") >= 0.90
          and rate(["HEAD_ONLY"], "COMPOSE", "correct") >= 0.99
          and rate(["HEAD_ONLY"], "COMPOSE", "false_commit") <= 0.01
          and rate(["COINCIDENT"], "COMPOSE", "false_commit") >= 0.99)
    h5 = diagnosis() >= 0.95
    h6 = lab(UNION_NAMES, "COMPOSE") <= 60 and lab(INTER_NAMES, "COMPOSE") <= 80
    H = {"H1": h1, "H2": h2, "H3": h3, "H4": h4, "H5": h5, "H6": h6}
    verdict = ("COMPOSITION_SYNTH_SUPPORTED" if all(H[k] for k in ("H1", "H2", "H3", "H4", "H5"))
               else ("PARTIAL" if all(H[k] for k in ("H1", "H3", "H4")) else "NOT_SUPPORTED"))
    stats = {"schema": "cain42.rsi_compose1.stats.v1", "study_id": "RSI-COMPOSE-1-UNION-INTERSECTION",
             "groups": {
                 "UNION": {a: {"solve": rate(UNION_NAMES, a, "correct"),
                               "false": rate(UNION_NAMES, a, "false_commit"),
                               "labels": lab(UNION_NAMES, a)} for a in POLS},
                 "INTER": {a: {"solve": rate(INTER_NAMES, a, "correct"),
                               "false": rate(INTER_NAMES, a, "false_commit"),
                               "labels": lab(INTER_NAMES, a)} for a in POLS},
                 "DECL": {a: {"solve": rate(DECL_NONEMPTY, a, "correct"),
                              "false": rate(DECL_NONEMPTY, a, "false_commit"),
                              "labels": lab(DECL_NONEMPTY, a)} for a in POLS},
                 "AXIS": {a: {"solve": rate(AXNAMES, a, "correct")} for a in POLS},
                 "HEAD": {a: {"solve": rate(["HEAD_ONLY"], a, "correct"),
                              "false": rate(["HEAD_ONLY"], a, "false_commit")} for a in POLS},
                 "COIN": {a: {"false": rate(["COINCIDENT"], a, "false_commit")} for a in POLS}},
             "diagnosis_accuracy": round(diagnosis(), 6), "flags": H}
    res = {"schema": "cain42.rsi_compose1.results.v1", "organization": "FIRME AI CORPORATION",
           "status_line": STATUS, "study_id": "RSI-COMPOSE-1-UNION-INTERSECTION",
           "prereg_sha256": psha, "test_seeds": seeds, "n_tasks": len(rows), "n_arms": len(POLS),
           "stats": stats, "flags": H, "verdict": verdict,
           "charged_ops_all_arms": sum(r["arms"][a]["ops"] for r in rows for a in POLS),
           "external_replications": 0, "model_calls": 0, "rows": rows}
    (OUT / "COMPOSE1_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    (OUT / "COMPOSE1_STATS.json").write_text(json.dumps(stats, indent=1) + "\n")
    print(json.dumps(stats, indent=1)); print("verdict", verdict, H)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
