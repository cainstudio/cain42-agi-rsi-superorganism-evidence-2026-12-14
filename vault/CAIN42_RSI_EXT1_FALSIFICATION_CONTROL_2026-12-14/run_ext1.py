#!/usr/bin/env python3
"""RSI-EXT-1 — falsification seeding or minimality?  A preregistered control of guarded synthesis.

The unsealed RSI-VALID-1 pilot reported 85/85 solve conditional on the gate firing and
attributed it to falsification-seeded synthesis.  This study tests the confound on fresh seeds:

  * does the falsifier add anything over blind synthesis with the same minimal-theta prior?
  * is the pilot's 85/85 a conditional-selection artifact (gate-negative tasks excluded)?
  * is the minimality prior the causal ingredient (random-prior ablation)?
  * does the same grammar transfer to held-out thresholds, and where is its boundary?

Primary family: the pilot's `GAP` (sum if max|x| <= M else 0), M in {3,5}.
Held-out: M in {6,8}.  Boundary: `LEN` (sum if len <= M else 0).  Hard boundary: COINCIDENT.
"""
from __future__ import annotations

import hashlib
import json
import math
import pathlib
import statistics as st
import sys
import time
from math import comb

REPO = pathlib.Path("/root/cain-studio-platform")
sys.path.insert(0, str(REPO))

from cain.meta_evo_v3.phase4_rsi_so2 import get_drand_beacon, tsr_stamp  # noqa: E402
from cain.meta_evo_v10 import guarded_synthesis as G  # noqa: E402
from cain.meta_evo_v10.prereg_guard import freeze, required_n, cp_upper  # noqa: E402

OUT = REPO / "CAIN42_RSI_EXT1_FALSIFICATION_CONTROL_2026-12-14"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
DEV_SEEDS = (99701, 99702, 99703, 99704, 99705, 99706)
N_TEST = 28
FAMILIES = ("GAP3", "GAP5", "GAP6", "GAP8", "LEN3", "LEN5", "COINCIDENT")
PER_SEED = 32
ARMS = G.ARMS
GAP_KINDS = ("GAP3", "GAP5")
HELD_KINDS = ("GAP6", "GAP8")
LEN_KINDS = ("LEN3", "LEN5")
COINCIDENT = ("COINCIDENT",)
COMPUTE_CEILING = 120_000_000


def sha(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def build(kind, seed, i):
    s = seed * 100 + i
    if kind.startswith("GAP"):
        return G.build_gap(s, int(kind[3:]))
    if kind.startswith("LEN"):
        return G.build_len_gap(s, int(kind[3:]))
    return G.build_coincident(s)


def run_seed(seed):
    rows = []
    for kind in FAMILIES:
        for i in range(PER_SEED):
            t = build(kind, seed, i)
            rows.append({"seed": seed, "kind": kind, "i": i, "name": t["name"],
                         "arms": {a: G.evaluate(t, a, seed=seed) for a in ARMS}})
    return rows


def summarise(rows, arms, kinds=None):
    R = [r for r in rows if kinds is None or r["kind"] in kinds]
    out = {"n": len(R)}
    for a in arms:
        f = sum(1 for r in R if r["arms"][a]["false_commit"])
        ident = sum(1 for r in R if r["arms"][a]["identified"])
        cond = [r for r in R if r["arms"][a]["falsified"]]
        out[a] = {"solve": round(st.fmean(r["arms"][a]["correct"] for r in R), 6),
                  "ident": round(ident / max(len(R), 1), 6),
                  "false_commits": f, "false_rate": round(f / max(len(R), 1), 6),
                  "labels": round(st.fmean(r["arms"][a]["labels"] for r in R), 4),
                  "ops": round(st.fmean(r["arms"][a]["ops"] for r in R), 2),
                  "synth_ops": round(st.fmean(r["arms"][a]["synth_ops"] for r in R), 2),
                  "candidate_evals": round(st.fmean(r["arms"][a]["candidate_evals"] for r in R), 1),
                  "falsified_rate": round(len(cond) / max(len(R), 1), 4),
                  "solve_given_falsified": (round(st.fmean(r["arms"][a]["correct"] for r in cond), 6)
                                            if cond else None)}
    return out


def false_set(rows, arm):
    return sorted({f"{r['seed']}:{r['i']}@{r['kind']}" for r in rows
                   if r["arms"][arm]["false_commit"]})


def binom_one_sided(k, n):
    if n == 0:
        return 1.0
    return sum(comb(n, i) for i in range(k, n + 1)) / (2 ** n)


def collect_used_seeds():
    used = set(DEV_SEEDS) | {92734, 66944, 125632, 61807, 81890, 123904, 122367, 127698,
                             99301, 99302, 99303, 99304, 99305, 99306,
                             99601, 99602, 99603, 99701, 99702, 99703, 99704, 99705, 99706}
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


def derive_seeds(beacon, used, n=N_TEST):
    b = bytes.fromhex(beacon["randomness"])
    seeds, i = [], 0
    while len(seeds) < n:
        s = int.from_bytes(hashlib.sha256(b + b"|ext1|" + i.to_bytes(4, "big")).digest()[:4],
                           "big") % 80000 + 60000
        if s not in used and s not in seeds:
            seeds.append(s)
        i += 1
    return seeds


def main():
    OUT.mkdir(exist_ok=True)
    pre_path = OUT / "EXT1_PREREGISTRATION.json"

    if pre_path.exists():
        pre = json.loads(pre_path.read_text())
        seeds = pre["test_seeds"]
        psha = sha(pre_path)
        fz = OUT / "EXT1_FREEZE.json"
        freeze_rec = json.loads(fz.read_text()) if fz.exists() else {"rfc3161_verified": False,
                                                                    "tsa": "unknown"}
        print("RESUMED", psha[:16], len(seeds), "seeds", flush=True)
    else:
        # ---- dev calibration, disclosed ----
        dev_rows = []
        for s in DEV_SEEDS:
            dev_rows.extend(run_seed(s))
        dev = {k: summarise(dev_rows, ARMS, (k,)) for k in FAMILIES}
        dev["GAP"] = summarise(dev_rows, ARMS, GAP_KINDS)
        dev["HELD"] = summarise(dev_rows, ARMS, HELD_KINDS)
        dev["LEN"] = summarise(dev_rows, ARMS, LEN_KINDS)
        (OUT / "EXT1_DEV.json").write_text(json.dumps(
            {"seeds": list(DEV_SEEDS), "aggregate": dev, "rows": dev_rows}, indent=1) + "\n")

        beacon = get_drand_beacon()
        used = collect_used_seeds()
        seeds = derive_seeds(beacon, used)
        n_gap = N_TEST * PER_SEED * len(GAP_KINDS)
        pre = {
            "schema": "cain42.rsi_ext1.preregistration.v1",
            "organization": "FIRME AI CORPORATION", "status_line": STATUS,
            "study_id": "RSI-EXT-1-FALSIFICATION-SEEDING-CONTROL",
            "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "question": ("Does falsification-seeded guarded synthesis add capability over blind "
                         "synthesis with the same minimal-theta prior, or is the unsealed pilot's "
                         "85/85 a conditional-selection artifact of the gate-negative tasks?"),
            "provenance": ("RSI-VALID-1's pilot (commit e4f8df95d, unsealed, dev seeds 99601-99603) "
                           "reported 85/85 solve conditional on a falsifying example and attributed "
                           "it to falsification seeding.  Dev analysis here found blind minimality "
                           "at 1.000 and FSS at 0.885-0.958 on the same family; this study tests "
                           "the confound on fresh seeds."),
            "mechanism": {
                "grammar": "guard(base(x), max|x|<=theta, const); base in 4 declared reducers; "
                           "theta 0..64; const in {0,1,-1}",
                "selection": "first consistent in (theta, base index, const index) order",
                "arms": {
                    "FSS": "pilot: gate; if falsified synthesize visible+falsifier; else commit base",
                    "FSS_UNCOND": "same, but synthesize from visible when the gate does not fire",
                    "BLIND_MIN": "no gate; synthesize from visible with the same prior",
                    "WITHHELD": "gate fires; falsifier withheld from synthesis",
                    "RANDOM_CONSISTENT": "visible only, random candidate order",
                    "RANDOM_MIN": "visible + 3 random pool labels, minimal prior",
                    "BASE": "frozen CERT predecessor",
                },
            },
            "hypotheses": {
                "H1a": ("equivalence of the capability: BLIND_MIN and FSS_UNCOND both >= 0.99 on "
                        "GAP, and their solve difference <= 0.01 (the falsifier adds nothing)"),
                "H1b": ("selection artifact: BLIND_MIN - FSS >= 0.05, one-sided McNemar p < 0.01, "
                        "and FSS solve conditional on a falsifying example >= 0.95"),
                "H2": "random-prior ablation: RANDOM_CONSISTENT solve <= 0.10 on GAP",
                "H3": ("falsifier content unused: |WITHHELD - FSS| <= 0.02 and WITHHELD <= "
                       "BLIND_MIN - 0.05 on GAP"),
                "H4": "extra labels do not create the capability: |RANDOM_MIN - BLIND_MIN| <= 0.02",
                "H5": ("held-out thresholds M in {6,8}: BLIND_MIN >= 0.99 and FSS <= BLIND_MIN - 0.03"),
                "H6": ("grammar boundary LEN: BLIND_MIN false >= 0.90 (commits wrong) and FSS "
                       "false <= 0.02 (abstains); the grammar, not the trigger, bounds capability"),
                "H7": ("hard boundary COINCIDENT: every arm solve <= 0.10 and false >= 0.90 "
                       "(any solve is a leakage alarm)"),
            },
            "primary_endpoint": "GAP (M=3,5) solve, BLIND_MIN vs FSS",
            "decision": ("PILOT_FALSIFICATION_SEEDING_NOT_SUPPORTED iff H1a and H1b and H2 and H3 "
                         "and H5. H4/H6/H7 are descriptive boundaries and never rescue the verdict."),
            "sample": {
                "dev_seeds": list(DEV_SEEDS), "n_test_seeds": N_TEST,
                "per_family_per_seed": PER_SEED, "families": list(FAMILIES),
                "n_gap": n_gap,
                "power": {"required_n_for_0_003_at_95": required_n(0.003),
                          "cp_upper_0_of_n_gap": round(cp_upper(0, n_gap), 6)},
                "test_seeds_derived_from": beacon,
                "test_seeds": seeds, "excluded_existing_seeds": len(used),
            },
            "test_seeds": seeds,
            "statistics": {
                "paired": "exact one-sided McNemar/binomial on BLIND_MIN-only vs FSS-only",
                "rates": "Clopper-Pearson 95%",
                "multiplicity": "H1-H5 are the frozen conjunction; H6/H7 descriptive",
            },
            "compute_accounting": ("base controller, gate program evaluation and label, every "
                                   "(candidate, example) synthesis check, and the 3 random labels "
                                   "are charged; the one-time extremal bank is reported separately"),
            "bank_cost": len(G.UNION) * len(G.DOMAIN),
            "compute_ceiling": COMPUTE_CEILING,
            "dev_base_rates": dev,
            "disclosures": [
                "the pilot grammar is tailored to the max|x| axis; this study tests its scope, "
                "not a universal synthesis claim",
                "development seeds 99701-99706 were used to expose the confound; the confirmatory "
                "seeds are fresh and frozen before execution",
                "the pilot is unsealed and was never evidence; this study is the formal test",
                "constructed families, one host, one team, 0 external replications",
            ],
            "code_sha256": {
                "cain/meta_evo_v10/guarded_synthesis.py":
                    sha(REPO / "cain/meta_evo_v10/guarded_synthesis.py"),
                "cain/meta_evo_v10/separating_certificate.py":
                    sha(REPO / "cain/meta_evo_v10/separating_certificate.py"),
                "cain/meta_evo_v10/query_or_invent.py":
                    sha(REPO / "cain/meta_evo_v10/query_or_invent.py"),
            },
            "external_replications": 0, "model_calls": 0,
        }
        freeze(pre_path, pre)
        ok, tsa = tsr_stamp(pre_path)
        psha = sha(pre_path)
        freeze_rec = {"prereg_sha256": psha, "rfc3161_verified": bool(ok), "tsa": tsa,
                      "frozen_at": pre["frozen_at"]}
        (OUT / "EXT1_FREEZE.json").write_text(json.dumps(freeze_rec, indent=1) + "\n")
        print("PREREG FROZEN", psha[:16], "tsa", ok, tsa, flush=True)
        print("test seeds", seeds, flush=True)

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
        rec = {"seed": s, "rows": rows,
               "charged": sum(r["arms"][a]["ops"] for r in rows for a in ARMS)}
        with ckpt.open("a") as fh:
            fh.write(json.dumps(rec) + "\n")
        done[str(s)] = rec
        print("seed", s, "done", flush=True)

    rows = [r for s in seeds for r in done[str(s)]["rows"]]
    charged = sum(done[str(s)]["charged"] for s in seeds)
    if charged > COMPUTE_CEILING:
        raise SystemExit(f"compute ceiling exceeded: {charged} > {COMPUTE_CEILING}")

    agg = {k: summarise(rows, ARMS, (k,)) for k in FAMILIES}
    agg["GAP"] = summarise(rows, ARMS, GAP_KINDS)
    agg["HELD"] = summarise(rows, ARMS, HELD_KINDS)
    agg["LEN"] = summarise(rows, ARMS, LEN_KINDS)
    agg["COINCIDENT"] = summarise(rows, ARMS, COINCIDENT)
    per_seed = {str(s): {k: summarise(done[str(s)]["rows"], ARMS, (k,)) for k in FAMILIES}
                for s in seeds}

    gap, held = agg["GAP"], agg["HELD"]
    only_blind = sum(1 for r in rows if r["kind"] in GAP_KINDS
                     and r["arms"]["BLIND_MIN"]["correct"] and not r["arms"]["FSS"]["correct"])
    only_fss = sum(1 for r in rows if r["kind"] in GAP_KINDS
                   and r["arms"]["FSS"]["correct"] and not r["arms"]["BLIND_MIN"]["correct"])
    mcn = binom_one_sided(only_blind, only_blind + only_fss)
    fss_fals = [r for r in rows if r["kind"] in GAP_KINDS and r["arms"]["FSS"]["falsified"]]
    cond = (st.fmean(r["arms"]["FSS"]["correct"] for r in fss_fals) if fss_fals else 0.0)

    H = {
        "H1a": (gap["BLIND_MIN"]["solve"] >= 0.99 and gap["FSS_UNCOND"]["solve"] >= 0.99
                and abs(gap["BLIND_MIN"]["solve"] - gap["FSS_UNCOND"]["solve"]) <= 0.01),
        "H1b": (gap["BLIND_MIN"]["solve"] - gap["FSS"]["solve"] >= 0.05 and mcn < 0.01
                and cond >= 0.95),
        "H2": agg["GAP"]["RANDOM_CONSISTENT"]["solve"] <= 0.10,
        "H3": (abs(gap["WITHHELD"]["solve"] - gap["FSS"]["solve"]) <= 0.02
               and gap["WITHHELD"]["solve"] <= gap["BLIND_MIN"]["solve"] - 0.05),
        "H4": abs(gap["RANDOM_MIN"]["solve"] - gap["BLIND_MIN"]["solve"]) <= 0.02,
        "H5": (held["BLIND_MIN"]["solve"] >= 0.99
               and held["FSS"]["solve"] <= held["BLIND_MIN"]["solve"] - 0.03),
        "H6": (agg["LEN"]["BLIND_MIN"]["false_rate"] >= 0.90
               and agg["LEN"]["FSS"]["false_rate"] <= 0.02),
        "H7": (max(agg["COINCIDENT"][a]["solve"] for a in ARMS) <= 0.10
               and min(agg["COINCIDENT"][a]["false_rate"] for a in ARMS) >= 0.90),
    }
    verdict = ("PILOT_FALSIFICATION_SEEDING_NOT_SUPPORTED"
               if H["H1a"] and H["H1b"] and H["H2"] and H["H3"] and H["H5"] else "NOT_CONFIRMED")

    res = {
        "schema": "cain42.rsi_ext1.results.v1",
        "organization": "FIRME AI CORPORATION", "status_line": STATUS,
        "study_id": "RSI-EXT-1-FALSIFICATION-SEEDING-CONTROL",
        "prereg_sha256": psha, "rfc3161_verified": bool(freeze_rec["rfc3161_verified"]),
        "tsa": freeze_rec["tsa"], "test_seeds": seeds, "n_tasks": len(rows),
        "aggregate": agg, "per_seed": per_seed,
        "primary": {
            "endpoint": "GAP solve",
            "BLIND_MIN": gap["BLIND_MIN"]["solve"], "FSS": gap["FSS"]["solve"],
            "FSS_UNCOND": gap["FSS_UNCOND"]["solve"], "WITHHELD": gap["WITHHELD"]["solve"],
            "RANDOM_CONSISTENT": gap["RANDOM_CONSISTENT"]["solve"],
            "RANDOM_MIN": gap["RANDOM_MIN"]["solve"],
            "BLIND_only": only_blind, "FSS_only": only_fss,
            "mcnemar_one_sided_p": mcn,
            "FSS_solve_given_falsified": round(cond, 6),
            "fss_falsified_rate": gap["FSS"]["falsified_rate"],
        },
        "flags": H, "verdict": verdict,
        "charged_ops_all_arms": charged,
        "bank_cost": len(G.UNION) * len(G.DOMAIN),
        "compute_ceiling": COMPUTE_CEILING,
        "external_replications": 0, "model_calls": 0,
        "rows": rows,
    }
    (OUT / "EXT1_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({"GAP": gap, "HELD": held, "LEN": agg["LEN"],
                      "COINCIDENT": agg["COINCIDENT"]}, indent=1))
    print("primary", json.dumps(res["primary"], indent=1))
    print("flags", H, "verdict", verdict, "charged", charged)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
