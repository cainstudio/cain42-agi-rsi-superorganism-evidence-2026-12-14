#!/usr/bin/env python3
"""RSI-BOUND-2 — stop-action belief-state cover: close the no-error certification label gap.

BOUND-1's exact 4-label cover hit a label miss (H6: 0.247 labels over the oracle on mixture B)
because it always spends the full horizon.  This study adds an explicit stop/abstain action to
the exact finite-horizon DP:

  stop on state S  -> reward P(empty|S): commit base if only no-error candidates remain,
                      otherwise abstain
  probe p         -> cost c; reward 1 if the true candidate is hit, else continue with S\\H_p

A calibrated threshold tau forbids stopping while P(empty|S) < tau, which prevents the premature
stop on a low-prior declared band observed at tau=0.

Arms: BASE, EXT8, EXT16, SEQ8T25, DP4A, DP4B, ORACLE_POLICY, STOP_A, STOP_B, STOP_B_NOTAU.
Primary: mixture B labels <= ORACLE_POLICY + 0.5 and divergent detection >= 0.98.
Boundaries: held-out band (undeclared type), coincident (f=0), head-only.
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
from cain.meta_evo_v10 import observability_limit as O  # noqa: E402
from cain.meta_evo_v10 import probe_policy as P  # noqa: E402
from cain.meta_evo_v10 import stop_cover as SC  # noqa: E402
from cain.meta_evo_v10.prereg_guard import freeze  # noqa: E402

OUT = REPO / "CAIN42_RSI_BOUND2_STOP_COVER_2026-12-14"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
DEV_SEEDS = (99831, 99832, 99833)
N_TEST = 12
PER_FAM = 16
COST, TAU = 0.01, 0.99
DECL = O.get_families()
HELD = O._band(20, 38)
FAMS = DECL + [HELD]
TAIL = [f.name for f in DECL if f.axis in ("len", "mag") and f.f > 0]
BAND = [f.name for f in DECL if f.axis == "band"]
GROUPS = {"tail": TAIL, "band": BAND, "coincident": ["COINCIDENT"], "head": ["HEAD_ONLY"]}
W_A = {"tail": 0.3, "band": 0.3, "coincident": 0.2, "head": 0.2}
W_B = {"tail": 0.6, "band": 0.2, "coincident": 0.1, "head": 0.1}
DIV_A = {"tail": 0.5, "band": 0.5}
DIV_B = {"tail": 0.75, "band": 0.25}
POLS = ("BASE", "EXT8", "EXT16", "SEQ8T25", "ORACLE_POLICY", "DP4A", "DP4B",
        "STOP_A", "STOP_B", "STOP_B_NOTAU")
COMPUTE_CEILING = 200_000_000


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def summarise(rows, fam):
    R = [r for r in rows if r["family"] == fam]
    out = {"n": len(R)}
    for pol in POLS:
        rs = [r["arms"][pol] for r in R]
        det = sum(1 for r in rs if r["detected"])
        fc = sum(1 for r in rs if r["false_commit"])
        cor = sum(1 for r in rs if r["correct"])
        out[pol] = {"detect_rate": round(det / max(len(rs), 1), 6),
                    "false_rate": round(fc / max(len(rs), 1), 6),
                    "solve": round(cor / max(len(rs), 1), 6),
                    "labels": round(st.fmean(r["labels"] for r in rs), 4),
                    "ops": round(st.fmean(r["ops"] for r in rs), 2),
                    "stop_rate": round(st.fmean(1 if r.get("stopped") else 0 for r in rs), 4)}
    return out


def combine(per_fam, div_w, cost_w):
    out = {}
    for pol in POLS:
        det = sum(w * st.fmean(per_fam[f][pol]["detect_rate"] for f in GROUPS[g])
                  for g, w in div_w.items())
        false = sum(w * st.fmean(per_fam[f][pol]["false_rate"] for f in GROUPS[g])
                    for g, w in div_w.items())
        labels = sum(w * st.fmean(per_fam[f][pol]["labels"] for f in GROUPS[g])
                     for g, w in cost_w.items())
        out[pol] = {"detection": round(det, 6), "false": round(false, 6),
                    "labels": round(labels, 4)}
    return out


def collect_used():
    used = set(DEV_SEEDS) | {99801, 99802, 99803}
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
    return used


def derive(beacon, used, n=N_TEST):
    b = bytes.fromhex(beacon["randomness"])
    seeds, i = [], 0
    while len(seeds) < n:
        s = int.from_bytes(hashlib.sha256(b + b"|bound2|" + i.to_bytes(4, "big")).digest()[:4],
                           "big") % 80000 + 60000
        if s not in used and s not in seeds:
            seeds.append(s)
        i += 1
    return seeds


def main():
    OUT.mkdir(exist_ok=True)
    fams_dom, dom, sets = L.candidate_sets()
    pats = L.unique_patterns(sets)
    priorA = L.prior_weights(fams_dom, W_A)
    priorB = L.prior_weights(fams_dom, W_B)
    _, polA = L.dp(priorA, pats, R=4)
    _, polB = L.dp(priorB, pats, R=4)
    _, stopA = SC.dp_stop_fh(priorA, pats, R=4, cost=COST, tau=TAU)
    _, stopB = SC.dp_stop_fh(priorB, pats, R=4, cost=COST, tau=TAU)
    _, stopB0 = SC.dp_stop_fh(priorB, pats, R=4, cost=COST, tau=0.0)

    def run_seed(seed):
        rows = []
        for fam in FAMS:
            for i in range(PER_FAM):
                t = P.build_task(fam, seed * 100 + i)
                base = O.identify(t)
                arms = {pol: P.evaluate(t, pol, seed, base)
                        for pol in ("BASE", "EXT8", "EXT16", "SEQ8T25", "ORACLE_POLICY")}
                arms["DP4A"] = L.evaluate_dp(t, polA, pats, R=4)
                arms["DP4B"] = L.evaluate_dp(t, polB, pats, R=4)
                arms["STOP_A"] = SC.evaluate_stop(t, stopA, pats, R=4)
                arms["STOP_B"] = SC.evaluate_stop(t, stopB, pats, R=4)
                arms["STOP_B_NOTAU"] = SC.evaluate_stop(t, stopB0, pats, R=4)
                rows.append({"seed": seed, "family": fam.name, "axis": fam.axis,
                             "f": fam.f, "i": i, "held_out": fam.name == HELD.name,
                             "arms": arms})
        return rows

    pre_path = OUT / "BOUND2_PREREGISTRATION.json"
    if pre_path.exists():
        pre = json.loads(pre_path.read_text()); seeds = pre["test_seeds"]
        psha = sha(pre_path)
        fz = OUT / "BOUND2_FREEZE.json"
        freeze_rec = json.loads(fz.read_text()) if fz.exists() else {"rfc3161_verified": False,
                                                                    "tsa": "unknown"}
        print("RESUMED", psha[:16], flush=True)
    else:
        dev_rows = [r for s in DEV_SEEDS for r in run_seed(s)]
        dev = {f.name: summarise(dev_rows, f.name) for f in FAMS}
        beacon = get_drand_beacon()
        used = collect_used()
        seeds = derive(beacon, used)
        pre = {
            "schema": "cain42.rsi_bound2.preregistration.v1",
            "organization": "FIRME AI CORPORATION", "status_line": STATUS,
            "study_id": "RSI-BOUND-2-STOP-COVER",
            "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "question": ("Can an explicit stop/abstain action close BOUND-1's no-error "
                         "certification label gap on mixture B without losing divergent detection?"),
            "mechanism": {"dp": "finite-horizon exact belief-state DP with stop",
                          "cost": COST, "tau": TAU,
                          "stop_reward": "P(empty|S); stop commits base only when S contains no divergent candidate, else abstains",
                          "boundaries": ["held-out band", "coincident", "head-only"]},
            "hypotheses": {
                "H1": "STOP_B mixture-B detection >= 0.98 and labels <= ORACLE_POLICY + 0.5",
                "H2": "STOP_A mixture-A detection >= 0.98 and labels <= ORACLE_POLICY + 0.5",
                "H3": "STOP_B head-only false <= 0.01 and solve >= 0.99",
                "H4": "held-out band STOP_B detection <= 0.10 (no claimed detection)",
                "H5": "COINCIDENT STOP_B false >= 0.99 or abstain",
                "H6": "STOP_B mixture-B labels <= DP4B labels",
                "H7": "stop rate on head+coincident >= 0.50",
            },
            "primary_endpoint": "mixture-B labels and divergent detection, STOP_B",
            "decision": "STOP_COVER_SUPPORTED iff H1,H2,H3,H6. H4,H5,H7 descriptive.",
            "sample": {"dev_seeds": list(DEV_SEEDS), "n_test_seeds": N_TEST,
                       "per_family_per_seed": PER_FAM, "families": [f.name for f in FAMS],
                       "test_seeds_derived_from": beacon, "test_seeds": seeds,
                       "excluded_existing_seeds": len(used)},
            "test_seeds": seeds,
            "compute_accounting": "every fit, probe, label, refit and DP evaluation is charged",
            "compute_ceiling": COMPUTE_CEILING,
            "dev_base_rates": dev,
            "disclosures": ["constructed OBS-1 families; one held-out band; one host; 0 external",
                            "the stop reward uses P(empty|S); tau=0.99 is fixed on dev",
                            "the oracle policy is the family-aware diagnostic upper bound"],
            "code_sha256": {"cain/meta_evo_v10/stop_cover.py": sha(REPO / "cain/meta_evo_v10/stop_cover.py"),
                            "cain/meta_evo_v10/label_bound.py": sha(REPO / "cain/meta_evo_v10/label_bound.py"),
                            "cain/meta_evo_v10/observability_limit.py": sha(REPO / "cain/meta_evo_v10/observability_limit.py")},
            "external_replications": 0, "model_calls": 0,
        }
        freeze(pre_path, pre)
        ok, tsa = tsr_stamp(pre_path)
        psha = sha(pre_path)
        freeze_rec = {"prereg_sha256": psha, "rfc3161_verified": bool(ok), "tsa": tsa,
                      "frozen_at": pre["frozen_at"]}
        (OUT / "BOUND2_FREEZE.json").write_text(json.dumps(freeze_rec, indent=1) + "\n")
        (OUT / "BOUND2_DEV.json").write_text(json.dumps({"seeds": list(DEV_SEEDS),
                                                        "aggregate": dev}, indent=1) + "\n")
        print("PREREG FROZEN", psha[:16], "tsa", ok, tsa, seeds, flush=True)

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
    per_fam = {f.name: summarise(rows, f.name) for f in FAMS}
    test_A = combine(per_fam, DIV_A, W_A)
    test_B = combine(per_fam, DIV_B, W_B)
    held = per_fam[HELD.name]
    head = per_fam["HEAD_ONLY"]; coin = per_fam["COINCIDENT"]
    H = {
        "H1": (test_B["STOP_B"]["detection"] >= 0.98
               and test_B["STOP_B"]["labels"] <= test_B["ORACLE_POLICY"]["labels"] + 0.5),
        "H2": (test_A["STOP_A"]["detection"] >= 0.98
               and test_A["STOP_A"]["labels"] <= test_A["ORACLE_POLICY"]["labels"] + 0.5),
        "H3": head["STOP_B"]["false_rate"] <= 0.01 and head["STOP_B"]["solve"] >= 0.99,
        "H4": held["STOP_B"]["detect_rate"] <= 0.10,
        "H5": coin["STOP_B"]["false_rate"] >= 0.99 or coin["STOP_B"]["solve"] <= 0.10,
        "H6": test_B["STOP_B"]["labels"] <= test_B["DP4B"]["labels"],
        "H7": (head["STOP_B"]["stop_rate"] + coin["STOP_B"]["stop_rate"]) / 2 >= 0.50,
    }
    verdict = ("STOP_COVER_SUPPORTED" if H["H1"] and H["H2"] and H["H3"] and H["H6"]
               else "NOT_CONFIRMED")
    res = {"schema": "cain42.rsi_bound2.results.v1", "study_id": "RSI-BOUND-2-STOP-COVER",
           "status_line": STATUS, "prereg_sha256": psha,
           "rfc3161_verified": bool(freeze_rec["rfc3161_verified"]), "tsa": freeze_rec["tsa"],
           "test_seeds": seeds, "n_tasks": len(rows), "per_family": per_fam,
           "mixture_A": test_A, "mixture_B": test_B, "flags": H, "verdict": verdict,
           "charged_ops_all_arms": charged, "compute_ceiling": COMPUTE_CEILING,
           "external_replications": 0, "model_calls": 0, "rows": rows}
    (OUT / "BOUND2_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({"mixture_A": test_A, "mixture_B": test_B,
                      "head": head, "coincident": coin, "held": held}, indent=1))
    print("flags", H, "verdict", verdict, "charged", charged)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
