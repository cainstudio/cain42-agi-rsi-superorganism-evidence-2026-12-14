#!/usr/bin/env python3
"""RSI-BOUND-5 — detection-to-solve: witness synthesis after cover detection.

BOUND-4 left declared families detected but not solved (the cover refits/abstains).  This study
runs AUDIT-3 MULTI synthesis after a cover detection and measures the trade: declared interior
bands should become solvable; declared tails may be mis-synthesized as bands, which is the safety
guardrail.  Held-out bands, unions, head and coincident are the boundaries.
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
from cain.meta_evo_v10 import label_bound as L  # noqa: E402
from cain.meta_evo_v10 import multi_axis as M  # noqa: E402
from cain.meta_evo_v10 import observability_limit as O  # noqa: E402
from cain.meta_evo_v10 import tiered_cover as T  # noqa: E402
from cain.meta_evo_v10.prereg_guard import freeze  # noqa: E402

OUT = REPO / "CAIN42_RSI_BOUND5_DETECT_SYNTH_2026-12-14"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
DEV_SEEDS = (99861, 99862, 99863)
N_TEST = 12
PER = 16
POLS = ("DETECT_SYNTH", "TIER", "COVER", "SYNTH", "REFUSE", "NORMAL")
COMPUTE_CEILING = 200_000_000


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
    priorB = L.prior_weights(fams_dom, {"tail": 0.6, "band": 0.2, "coincident": 0.1, "head": 0.1})
    _, polB = L.dp(priorB, pats, R=4)

    DECL = O.get_families()
    AX = cells()
    UNION = ("UNION20_38", M.union_band(20, 38), None)
    COIN = ("COINCIDENT", M.coincident(), None)
    HEAD = ("HEAD_ONLY", M.head_only(), None)
    FAMS = [("DECL", f.name, f, None) for f in DECL] + \
           [("AXIS", n, f, ax) for n, f, ax in AX] + \
           [("UNION", UNION[0], UNION[1], None), ("COINCIDENT", COIN[0], COIN[1], None),
            ("HEAD_ONLY", HEAD[0], HEAD[1], None)]
    DECL_NONEMPTY = [f.name for f in DECL if f.f > 0]
    DECL_BAND = [f.name for f in DECL if f.axis == "band"]
    DECL_TAIL = [f.name for f in DECL if f.axis in ("len", "mag") and f.f > 0]

    def run_seed(seed):
        rows = []
        for group, name, fam, ax in FAMS:
            for i in range(PER):
                t = O.build_task(fam, seed * 100 + i)
                tier = T.evaluate_tier(t, polB, pats, true_axis=ax, R=4)
                detect = T.evaluate_detect_synth(t, polB, pats, true_axis=ax, R=4)
                cover = L.evaluate_dp(t, polB, pats, R=4)
                synth = M.evaluate(t, arm="MULTI", true_axis=ax)
                refuse = M.evaluate(t, arm="REFUSE", true_axis=ax)
                normal = M.evaluate(t, arm="NORMAL", true_axis=ax)
                rows.append({"seed": seed, "group": group, "family": name, "i": i,
                             "arms": {"DETECT_SYNTH": detect, "TIER": tier, "COVER": cover,
                                      "SYNTH": synth, "REFUSE": refuse, "NORMAL": normal}})
        return rows

    pre_path = OUT / "BOUND5_PREREGISTRATION.json"
    if pre_path.exists():
        pre = json.loads(pre_path.read_text()); seeds = pre["test_seeds"]
        psha = sha(pre_path)
        fz = OUT / "BOUND5_FREEZE.json"
        freeze_rec = json.loads(fz.read_text()) if fz.exists() else {"rfc3161_verified": False, "tsa": "unknown"}
        print("RESUMED", psha[:16], flush=True)
    else:
        dev = [r for s in DEV_SEEDS for r in run_seed(s)]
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
            s = int.from_bytes(hashlib.sha256(b + b"|bound5|" + i.to_bytes(4, "big")).digest()[:4],
                               "big") % 80000 + 60000
            if s not in used and s not in seeds:
                seeds.append(s)
            i += 1
        pre = {"schema": "cain42.rsi_bound5.preregistration.v1",
               "organization": "FIRME AI CORPORATION", "status_line": STATUS,
               "study_id": "RSI-BOUND-5-DETECT-SYNTH",
               "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               "question": ("After the 4-label cover detects a declared divergence, can witness "
                            "synthesis solve declared interior bands without false-committing "
                            "declared tails, while preserving held-out bands, unions and the "
                            "head/coincident boundaries?"),
               "mechanism": {"cover": "BOUND-1/2 exact DP cover, prior B, 4 labels",
                             "synthesis": "AUDIT-3 MULTI cross-probe + boundary search",
                             "tier": "cover detects -> synthesis; band commit if inferred, else cover fallback; silence path as BOUND-4"},
               "hypotheses": {
                   "H1": "DECL BAND DETECT_SYNTH solve >= 0.90 and false <= 0.05",
                   "H2": "DECL TAIL DETECT_SYNTH false <= 0.05 (safety guardrail)",
                   "H3": "AXIS DETECT_SYNTH solve >= 0.90",
                   "H4": "UNION DETECT_SYNTH false <= 0.05 and solve <= 0.10",
                   "H5": "HEAD false <= 0.01/solve >= 0.99; COINCIDENT false >= 0.99 or abstain",
                   "H6": "AXIS labels <= 40; DECL BAND labels <= 40",
               },
               "primary_endpoint": "DECL BAND DETECT_SYNTH solve",
               "decision": "DETECTION_TO_SOLVE_SUPPORTED iff H1-H5; BAND_TO_SOLVE_PARTIAL if bands solve and tails false-commit; else NOT_CONFIRMED.",
               "sample": {"dev_seeds": list(DEV_SEEDS), "n_test_seeds": N_TEST,
                          "per_family_per_seed": PER, "families": [f[1] for f in FAMS],
                          "test_seeds_derived_from": beacon, "test_seeds": seeds,
                          "excluded_existing_seeds": len(used)},
               "test_seeds": seeds, "compute_ceiling": COMPUTE_CEILING,
               "compute_accounting": "cover probes + labels and synthesis probes + labels are summed; no hidden work",
               "dev_base_rates": {g: {p: {"n": len([r for r in dev if r["group"] == g])} for p in POLS}
                                  for g in ("DECL", "AXIS", "UNION", "COINCIDENT", "HEAD_ONLY")},
               "code_sha256": {"cain/meta_evo_v10/tiered_cover.py": sha(REPO / "cain/meta_evo_v10/tiered_cover.py"),
                               "cain/meta_evo_v10/multi_axis.py": sha(REPO / "cain/meta_evo_v10/multi_axis.py"),
                               "cain/meta_evo_v10/label_bound.py": sha(REPO / "cain/meta_evo_v10/label_bound.py")},
               "external_replications": 0, "model_calls": 0}
        freeze(pre_path, pre)
        ok, tsa = tsr_stamp(pre_path)
        psha = sha(pre_path)
        freeze_rec = {"prereg_sha256": psha, "rfc3161_verified": bool(ok), "tsa": tsa,
                      "frozen_at": pre["frozen_at"]}
        (OUT / "BOUND5_FREEZE.json").write_text(json.dumps(freeze_rec, indent=1) + "\n")
        (OUT / "BOUND5_DEV.json").write_text(json.dumps({"seeds": list(DEV_SEEDS)}, indent=1) + "\n")
        print("PREREG FROZEN", psha[:16], ok, tsa, seeds, flush=True)

    ckpt = OUT / "CHECKPOINT.jsonl"
    done = {}
    if ckpt.exists():
        for line in ckpt.read_text().splitlines():
            if line.strip():
                rec = json.loads(line); done[str(rec["seed"])] = rec
    for s in seeds:
        if str(s) in done:
            continue
        rows = run_seed(s)
        rec = {"seed": s, "rows": rows,
               "charged": sum(r["arms"][a]["ops"] for r in rows for a in POLS)}
        with ckpt.open("a") as fh:
            fh.write(json.dumps(rec) + "\n")
        done[str(s)] = rec
        print("seed", s, "done", flush=True)

    rows = [r for s in seeds for r in done[str(s)]["rows"]]
    charged = sum(done[str(s)]["charged"] for s in seeds)
    if charged > COMPUTE_CEILING:
        raise SystemExit("compute ceiling exceeded")
    def summ(R):
        out = {"n": len(R)}
        for p in POLS:
            rs = [r["arms"][p] for r in R]
            fc = sum(1 for r in rs if r.get("false_commit"))
            ab = sum(1 for r in rs if r.get("abstained"))
            out[p] = {"solve": round(st.fmean(r.get("correct", False) for r in rs), 6),
                      "false_rate": round(fc / max(len(rs), 1), 6),
                      "abstain_rate": round(ab / max(len(rs), 1), 6),
                      "detect_rate": round(st.fmean(r.get("detected", False) for r in rs), 6),
                      "labels": round(st.fmean(r.get("labels", 0) for r in rs), 3),
                      "ops": round(st.fmean(r.get("ops", 0) for r in rs), 1)}
        return out
    groups = {g: summ([r for r in rows if r["group"] == g])
              for g in ("DECL", "AXIS", "UNION", "COINCIDENT", "HEAD_ONLY")}
    dec_rows = [r for r in rows if r["group"] == "DECL" and r["family"] in DECL_NONEMPTY]
    groups["DECL_NONEMPTY"] = summ(dec_rows)
    groups["DECL_BAND"] = summ([r for r in rows if r["group"] == "DECL" and r["family"] in DECL_BAND])
    groups["DECL_TAIL"] = summ([r for r in rows if r["group"] == "DECL" and r["family"] in DECL_TAIL])
    H = {
        "H1": groups["DECL_BAND"]["DETECT_SYNTH"]["solve"] >= 0.90 and groups["DECL_BAND"]["DETECT_SYNTH"]["false_rate"] <= 0.05,
        "H2": groups["DECL_TAIL"]["DETECT_SYNTH"]["false_rate"] <= 0.05,
        "H3": groups["AXIS"]["DETECT_SYNTH"]["solve"] >= 0.90,
        "H4": groups["UNION"]["DETECT_SYNTH"]["false_rate"] <= 0.05 and groups["UNION"]["DETECT_SYNTH"]["solve"] <= 0.10,
        "H5": (groups["HEAD_ONLY"]["DETECT_SYNTH"]["false_rate"] <= 0.01
               and groups["HEAD_ONLY"]["DETECT_SYNTH"]["solve"] >= 0.99
               and (groups["COINCIDENT"]["DETECT_SYNTH"]["false_rate"] >= 0.99
                    or groups["COINCIDENT"]["DETECT_SYNTH"]["solve"] <= 0.10)),
        "H6": groups["AXIS"]["DETECT_SYNTH"]["labels"] <= 40 and groups["DECL_BAND"]["DETECT_SYNTH"]["labels"] <= 40,
    }
    verdict = ("DETECTION_TO_SOLVE_SUPPORTED" if all(H.values())
               else "BAND_TO_SOLVE_PARTIAL" if H["H1"] and H["H3"] and not H["H2"]
               else "NOT_CONFIRMED")
    res = {"schema": "cain42.rsi_bound5.results.v1", "study_id": "RSI-BOUND-5-DETECT-SYNTH",
           "status_line": STATUS, "prereg_sha256": psha,
           "rfc3161_verified": bool(freeze_rec["rfc3161_verified"]), "tsa": freeze_rec["tsa"],
           "test_seeds": seeds, "n_tasks": len(rows), "groups": groups, "flags": H,
           "verdict": verdict, "charged_ops_all_arms": charged, "compute_ceiling": COMPUTE_CEILING,
           "external_replications": 0, "model_calls": 0, "rows": rows}
    (OUT / "BOUND5_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({"groups": groups, "flags": H, "verdict": verdict}, indent=1))
    print("charged", charged)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
