#!/usr/bin/env python3
"""RSI-ADEQ-1 driver — singleton criticism: coverage failure vs hidden-only divergence.

Preregisters the confirmatory test, then runs it on fresh drand-derived seeds and writes
ADEQ1_PREREGISTRATION.json (with dev calibration), ADEQ1_RESULTS.json, ADEQ1_STATS.json.

Frozen questions
----------------
Q1  RSI-CERT-1/2 called the remaining residual "class-adequacy" and "irreducible by in-class
    probing".  Is that true for the failing tasks, or is it a coverage failure at the singleton
    stage (the committed program disagrees with the truth somewhere on the declared domain)?
Q2  Does a richer-class consistency critic at a base singleton repair it, and at what label
    and compute cost, compared with (a) the published controller, (b) a label-retention fix,
    (c) extra declared-domain labels, and (d) unconditional richer-class search?
Q3  What is the genuinely irreducible residual?  A truth that agrees with the committed
    program on the entire observable space and differs only on hidden data must defeat every
    arm; this is a negative control on the mechanism's scope.
"""
from __future__ import annotations

import hashlib
import json
import math
import pathlib
import random
import statistics as st
import sys
import time

REPO = pathlib.Path("/root/cain-studio-platform")
sys.path.insert(0, str(REPO))

from cain.meta_evo_v3.phase4_rsi_so2 import get_drand_beacon, tsr_stamp  # noqa: E402
from cain.meta_evo_v10 import adequacy_criticism as A  # noqa: E402
from cain.meta_evo_v10 import query_or_invent as D  # noqa: E402
from cain.meta_evo_v10 import separating_certificate as S  # noqa: E402

OUT = REPO / "CAIN42_RSI_ADEQ1_SINGLETON_CRITICISM_2026-12-13"
ROWS = OUT / "ADEQ1_ROWS.partial.jsonl"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
DEV_SEEDS = (99401, 99402, 99403, 99404, 99405, 99406)
USED_SEEDS = set(DEV_SEEDS) | {881001, 881002, 881003, 881004, 881005, 881006} | \
    set(range(900001, 900041)) | {92734, 66944, 125632, 61807, 81890, 123904, 122367, 127698}
KINDS = A.ALL_KINDS
PRIMARY_KINDS = ("MASQUERADE", "MASQUERADE_ZERO")
IN_BASE_KINDS = ("AMBIGUOUS_IN_BASE", "IDENTIFIED_IN_BASE")
N_TEST = 16
PER_KIND = {k: (64 if k == "MASQUERADE" else 32) for k in KINDS}
ARMS = A.ARMS


def sha(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def run_one(task, arm, seed):
    return A.evaluate(task, arm, seed=seed)


def summarise(rows, kinds=None):
    R = [r for r in rows if kinds is None or r["kind"] in kinds]
    out = {"n": len(R)}
    for lab in ARMS:
        fc = sum(1 for r in R if r["arms"][lab]["false_commit"])
        sol = sum(1 for r in R if r["arms"][lab]["correct"])
        ab = sum(1 for r in R if r["arms"][lab]["abstained"])
        fired = sum(1 for r in R if r["arms"][lab]["critic_fired"])
        out[lab] = {
            "solve": round(sol / max(len(R), 1), 6),
            "correct": sol,
            "false_commits": fc,
            "false_rate": round(fc / max(len(R), 1), 6),
            "abstained": ab,
            "abstain_rate": round(ab / max(len(R), 1), 6),
            "critic_fired": fired,
            "labels": round(st.fmean(r["arms"][lab]["labels"] for r in R), 4),
            "ops": round(st.fmean(r["arms"][lab]["ops"] for r in R), 2),
            "probe_ops": round(st.fmean(r["arms"][lab]["probe_ops"] for r in R), 2),
            "search_ops": round(st.fmean(r["arms"][lab]["search_ops"] for r in R), 2),
            "critic_ops": round(st.fmean(r["arms"][lab]["critic_ops"] for r in R), 2),
        }
    return out


def false_set(rows, lab, kinds=None):
    return sorted(f"{r['seed']}:{r['kind']}:{r['i']}"
                  for r in rows if (kinds is None or r["kind"] in kinds)
                  and r["arms"][lab]["false_commit"])


# --- exact paired tests ---------------------------------------------------------

def mcnemar(b, c):
    """Two-sided exact McNemar p for b discordant one way and c the other."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / (2.0 ** n)
    return min(1.0, 2.0 * tail)


def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, centre - half), min(1.0, centre + half))


def paired(rows, lab_a, lab_b, kinds, field="correct"):
    R = [r for r in rows if r["kind"] in kinds]
    b = sum(1 for r in R if r["arms"][lab_a][field] and not r["arms"][lab_b][field])
    c = sum(1 for r in R if r["arms"][lab_b][field] and not r["arms"][lab_a][field])
    return {"n": len(R), "a_only": b, "b_only": c, "mcnemar_p": mcnemar(b, c)}


def mean_diff(rows, lab_a, lab_b, kinds, field):
    R = [r for r in rows if r["kind"] in kinds]
    d = [r["arms"][lab_a][field] - r["arms"][lab_b][field] for r in R]
    m = st.fmean(d) if d else 0.0
    sd = st.stdev(d) if len(d) > 1 else 0.0
    half = 1.959963984540054 * sd / math.sqrt(len(d)) if len(d) > 1 else 0.0
    return {"mean": round(m, 4), "ci95": [round(m - half, 4), round(m + half, 4)], "n": len(d)}


def sign_test(per_seed, lab_a, lab_b, kinds, field="correct"):
    wins = losses = 0
    for _s, agg in per_seed.items():
        a = sum(agg[k][lab_a][field] for k in kinds) if all(k in agg for k in kinds) else 0
        b = sum(agg[k][lab_b][field] for k in kinds) if all(k in agg for k in kinds) else 0
        wins += a > b
        losses += a < b
    n = wins + losses
    p = min(1.0, 2.0 * sum(math.comb(n, i) for i in range(min(wins, losses) + 1)) / (2.0 ** n)) if n else 1.0
    return {"wins": wins, "losses": losses, "p": p}


def coverage_witness(task, committed, domain):
    """True iff the committed program is separated from the truth by some declared input."""
    if committed is None:
        return None
    table = {n: f for n, f in S.UNION}
    f = table.get(committed)
    if f is None:
        return None
    return any(D.safe(f, x) != task["fn"](x) for x in domain)


def add_witnesses(rows, domain):
    """Annotate false commits with whether a declared-domain witness exists."""
    for r in rows:
        t = A.build_task(r["kind"], r["seed"] * 100 + r["i"])
        for lab in ARMS:
            a = r["arms"][lab]
            a["coverage_witness"] = (coverage_witness(t, a["committed"], domain)
                                     if a["false_commit"] else None)
    return rows


def main():
    OUT.mkdir(exist_ok=True)
    pre_path = OUT / "ADEQ1_PREREGISTRATION.json"
    domain = S.declared_domain()

    if pre_path.exists():
        pre = json.loads(pre_path.read_text())
        seeds = pre["test_seeds"]
        psha = sha(pre_path)
        print("RESUMED frozen prereg", psha[:16], "seeds", seeds, flush=True)
    else:
        # ---- dev calibration (never the confirmatory test) ----
        t0 = time.time()
        dev_rows = []
        for s in DEV_SEEDS:
            for k in KINDS:
                for i in range(PER_KIND[k]):
                    t = A.build_task(k, s * 100 + i)
                    dev_rows.append({"seed": s, "kind": k, "i": i, "name": t["name"],
                                     "arms": {a: run_one(t, a, s) for a in ARMS}})
        dev = {k: summarise(dev_rows, (k,)) for k in KINDS}
        dev["coverage"] = summarise(dev_rows, PRIMARY_KINDS)
        dev["in_base"] = summarise(dev_rows, IN_BASE_KINDS)
        dev["all"] = summarise(dev_rows)
        dev_secs = round(time.time() - t0, 1)
        print("DEV coverage", json.dumps(dev["coverage"], indent=1), flush=True)

        beacon = get_drand_beacon()
        bb = bytes.fromhex(beacon["randomness"])
        seeds, i = [], 0
        while len(seeds) < N_TEST:
            s = int.from_bytes(hashlib.sha256(bb + b"|adeq1|" + i.to_bytes(4, "big")).digest()[:4],
                               "big") % 70000 + 20000
            if s not in seeds and s not in USED_SEEDS:
                seeds.append(s)
            i += 1

        pre = {
            "schema": "cain42.rsi_adeq1.preregistration.v1",
            "organization": "FIRME AI CORPORATION", "status_line": STATUS,
            "study_id": "RSI-ADEQ-1-SINGLETON-CRITICISM",
            "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "question": ("Is the RSI-CERT-1/2 residual irreducible class-adequacy, or a coverage "
                         "failure at the singleton stage; and does a richer-class consistency "
                         "critic at a base singleton repair it efficiently?"),
            "prior_generation": ("RSI-DECIDE-1 (query_or_invent.py) and RSI-CERT-1/2 "
                                 "(separating_certificate.py). CERT stops at a singleton certified "
                                 "by 3 declared-domain probes and expands only when the base class "
                                 "is empty. CERT-1/2 called the residual class-adequacy."),
            "diagnostic_correction": ("The CERT-1 failing tasks are inspected directly.  The "
                                      "committed singleton does not agree with the truth on the "
                                      "whole declared domain, so the strong 'irreducible' claim is "
                                      "not true for them.  The study adds a genuinely coincident "
                                      "control where truth == committed on every observable input "
                                      "and differs only on hidden data."),
            "mechanism": ("At a base singleton, fit the declared richer class R = BASE + INV to the "
                          "same observations.  If R has >= 2 behaviour classes on R's separating "
                          "certificate, the singleton is not class-adequate: query a designed "
                          "discriminator over R (ADEQ_ONE/QUERY) or abstain (ADEQ_ABSTAIN).  If R is "
                          "a singleton, commit; if R is empty, the richer class is refuted and the "
                          "base singleton is corroborated."),
            "arms": {
                "CERT": "published S.evaluate(probe=CERT), exact previous generation",
                "CERT_RETAIN": "same controller, but refits on all observed labels after expansion "
                               "(strongest label-retention baseline; isolates the critic)",
                "EXTRA_LABELS": "CERT_RETAIN + up to 4 extra declared-domain labels at a singleton; "
                                "expands on contradiction. Strongest 'more in-domain data' control.",
                "ADEQ_ABSTAIN": "CERT_RETAIN + richer-class criticism; abstain if R is ambiguous",
                "ADEQ_ONE": "criticism + exactly one designed query over R",
                "ADEQ_QUERY": "criticism + up to `revision` designed queries over R",
                "EXT_ALWAYS": "fit R from the start; no criticism trigger (trigger ablation)",
            },
            "hypotheses": {
                "H1": ("PRIMARY. On the coverage family (MASQUERADE + MASQUERADE_ZERO), ADEQ_ONE "
                       "solve > CERT_RETAIN solve: paired McNemar p < 0.01 and delta >= 0.005."),
                "H2": ("On the coverage family, ADEQ_ONE false-commit rate <= 0.003 and lower than "
                       "CERT_RETAIN (McNemar p < 0.01)."),
                "H3": ("Label efficiency: on the coverage family, ADEQ_ONE solve >= EXTRA_LABELS "
                       "solve - 0.005 and ADEQ_ONE mean labels <= 0.6 x EXTRA_LABELS mean labels."),
                "H4": ("No in-base tax: on AMBIGUOUS_IN_BASE + IDENTIFIED_IN_BASE, ADEQ_ONE solve "
                       ">= 0.99 and >= CERT_RETAIN - 0.005, mean labels <= CERT_RETAIN + 0.05, mean "
                       "ops <= 1.5 x CERT_RETAIN."),
                "H5": ("Irreducible boundary: on MASQUERADE_COINCIDENT, ADEQ_ONE false-commit rate "
                       ">= 0.99 (no observable probe can detect hidden-only divergence)."),
                "H6": ("Outside-RICH residual: on MASQUERADE_DEEP and MASQUERADE_UNSOLVABLE, "
                       "ADEQ_ONE solve <= 0.05 and its false-commit rate is not lower than "
                       "CERT_RETAIN by more than 0.05 (one-tier criticism cannot invent a class "
                       "that is not declared)."),
                "H7a": ("Capability/cost ablation: on the coverage family, EXT_ALWAYS solve >= "
                        "ADEQ_ONE - 0.005 and EXT_ALWAYS mean ops <= ADEQ_ONE mean ops. If true, "
                        "unconditional rich-class search is at least as capable and cheaper; the "
                        "critic trigger is not necessary for coverage capability."),
                "H7b": ("Safety ablation: on MASQUERADE_DEEP + MASQUERADE_UNSOLVABLE, ADEQ_ONE "
                        "false-commit rate <= EXT_ALWAYS false-commit rate - 0.05. If true, the "
                        "critic's unique measured benefit is abstention outside RICH."),
                "H8": ("Diagnostic correction: among CERT_RETAIN coverage-family false commits, "
                       ">= 0.95 have a declared-domain witness separating committed from truth."),
            },
            "decision": ("SINGLETON_CRITICISM_SUPPORTED iff H1 and H2 and H3 and H4 and H5 and H8; "
                         "PARTIAL iff H2 and H4 and H8 but H1 or H3 fails; else NOT_SUPPORTED. "
                         "H6, H7a and H7b are reported separately and never rescue a failed primary."),
            "primary_endpoint": ("Coverage-family solve, ADEQ_ONE vs CERT_RETAIN (paired McNemar). "
                                 "Primary family = MASQUERADE (64/seed) + MASQUERADE_ZERO (32/seed)."),
            "secondary_endpoints": ["false commits", "labels", "ops", "in-base solve",
                                    "coincident false commits", "deep/unsolvable solve",
                                    "trigger ablation"],
            "statistics": {
                "paired_binary": "two-sided exact McNemar",
                "rate_ci": "Wilson 95%",
                "continuous": "task-level mean difference with normal 95% CI",
                "multiplicity": "Holm over H1-H5; H6-H8 descriptive",
                "seeds": "fresh drand beacon, namespace adeq1; dev seeds disjoint",
            },
            "sample": {"dev_seeds": list(DEV_SEEDS), "n_test_seeds": N_TEST,
                       "per_kind_per_seed": PER_KIND, "test_seeds_derived_from": beacon,
                       "dev_calibration_seconds": dev_secs},
            "test_seeds": seeds,
            "dev_base_rates": dev,
            "compute_policy": ("every primitive application is charged: model fits (BASE, INV, and "
                               "RICH), certificate behaviour checks, query-design evaluations, and "
                               "oracle labels.  RICH is BASE + INV, so the critic reuses the BASE fit "
                               "and fits only INV."),
            "external_replications": 0, "model_calls": 0,
            "code_sha256": {
                "cain/meta_evo_v10/adequacy_criticism.py":
                    sha(REPO / "cain/meta_evo_v10/adequacy_criticism.py"),
                "cain/meta_evo_v10/separating_certificate.py":
                    sha(REPO / "cain/meta_evo_v10/separating_certificate.py"),
                "cain/meta_evo_v10/query_or_invent.py":
                    sha(REPO / "cain/meta_evo_v10/query_or_invent.py"),
            },
        }
        pre_path.write_text(json.dumps(pre, indent=1) + "\n")
        ok, tsa = tsr_stamp(pre_path)
        psha = sha(pre_path)
        print("prereg", psha[:16], "rfc3161", ok, tsa, "seeds", seeds, flush=True)

    # ---- confirmatory run, checkpointed per seed ----
    done = set()
    rows = []
    if ROWS.exists():
        for line in ROWS.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                rows.append(r)
                done.add(r["seed"])
        print("resume rows", len(rows), "seeds", sorted(done), flush=True)
    for s in seeds:
        if s in done:
            continue
        buf = []
        for k in KINDS:
            for i in range(PER_KIND[k]):
                t = A.build_task(k, s * 100 + i)
                buf.append({"seed": s, "kind": k, "i": i, "name": t["name"],
                            "visible_n": len(t["visible"]),
                            "arms": {a: run_one(t, a, s) for a in ARMS}})
        with ROWS.open("a") as fh:
            for r in buf:
                fh.write(json.dumps(r) + "\n")
        rows.extend(buf)
        print("seed", s, "done", flush=True)

    rows = add_witnesses(rows, domain)
    per_seed = {}
    for s in seeds:
        rr = [r for r in rows if r["seed"] == s]
        per_seed[str(s)] = {k: summarise(rr, (k,)) for k in KINDS}
        per_seed[str(s)]["coverage"] = summarise(rr, PRIMARY_KINDS)
        per_seed[str(s)]["in_base"] = summarise(rr, IN_BASE_KINDS)

    agg = {k: summarise(rows, (k,)) for k in KINDS}
    agg["coverage"] = summarise(rows, PRIMARY_KINDS)
    agg["in_base"] = summarise(rows, IN_BASE_KINDS)
    agg["all"] = summarise(rows)

    cov = agg["coverage"]
    ib = agg["in_base"]
    deep = agg["MASQUERADE_DEEP"]
    uns = agg["MASQUERADE_UNSOLVABLE"]
    coin = agg["MASQUERADE_COINCIDENT"]

    p_solve = paired(rows, "ADEQ_ONE", "CERT_RETAIN", PRIMARY_KINDS, "correct")
    p_false = paired(rows, "ADEQ_ONE", "CERT_RETAIN", PRIMARY_KINDS, "false_commit")
    p_abs = paired(rows, "ADEQ_ONE", "ADEQ_ABSTAIN", PRIMARY_KINDS, "correct")
    labels_diff = mean_diff(rows, "ADEQ_ONE", "EXTRA_LABELS", PRIMARY_KINDS, "labels")
    ops_diff = mean_diff(rows, "ADEQ_ONE", "CERT_RETAIN", IN_BASE_KINDS, "ops")
    ib_labels_diff = mean_diff(rows, "ADEQ_ONE", "CERT_RETAIN", IN_BASE_KINDS, "labels")

    cert_false_cov = [r for r in rows if r["kind"] in PRIMARY_KINDS
                      and r["arms"]["CERT_RETAIN"]["false_commit"]]
    witness_n = sum(1 for r in cert_false_cov if r["arms"]["CERT_RETAIN"].get("coverage_witness"))
    witness_rate = witness_n / max(len(cert_false_cov), 1)

    H = {
        "H1": (p_solve["a_only"] > p_solve["b_only"] and p_solve["mcnemar_p"] < 0.01
               and cov["ADEQ_ONE"]["solve"] - cov["CERT_RETAIN"]["solve"] >= 0.005),
        "H2": (cov["ADEQ_ONE"]["false_rate"] <= 0.003
               and cov["ADEQ_ONE"]["false_rate"] < cov["CERT_RETAIN"]["false_rate"]
               and p_false["mcnemar_p"] < 0.01),
        "H3": (cov["ADEQ_ONE"]["solve"] >= cov["EXTRA_LABELS"]["solve"] - 0.005
               and cov["ADEQ_ONE"]["labels"] <= 0.6 * cov["EXTRA_LABELS"]["labels"]),
        "H4": (ib["ADEQ_ONE"]["solve"] >= 0.99
               and ib["ADEQ_ONE"]["solve"] >= ib["CERT_RETAIN"]["solve"] - 0.005
               and ib["ADEQ_ONE"]["labels"] <= ib["CERT_RETAIN"]["labels"] + 0.05
               and ib["ADEQ_ONE"]["ops"] <= 1.5 * ib["CERT_RETAIN"]["ops"]),
        "H5": coin["ADEQ_ONE"]["false_rate"] >= 0.99,
        "H6": (deep["ADEQ_ONE"]["solve"] <= 0.05 and uns["ADEQ_ONE"]["solve"] <= 0.05
               and deep["ADEQ_ONE"]["false_rate"] >= deep["CERT_RETAIN"]["false_rate"] - 0.05
               and uns["ADEQ_ONE"]["false_rate"] >= uns["CERT_RETAIN"]["false_rate"] - 0.05),
        "H7a": (cov["EXT_ALWAYS"]["solve"] >= cov["ADEQ_ONE"]["solve"] - 0.005
                and cov["EXT_ALWAYS"]["ops"] <= cov["ADEQ_ONE"]["ops"]),
        "H7b": ((deep["ADEQ_ONE"]["false_rate"] + uns["ADEQ_ONE"]["false_rate"]) / 2
                <= (deep["EXT_ALWAYS"]["false_rate"] + uns["EXT_ALWAYS"]["false_rate"]) / 2 - 0.05),
        "H8": witness_rate >= 0.95,
    }
    if H["H1"] and H["H2"] and H["H3"] and H["H4"] and H["H5"] and H["H8"]:
        verdict = "COVERAGE_RESIDUAL_REPAIRED"
    elif H["H2"] and H["H4"] and H["H8"]:
        verdict = "PARTIAL"
    else:
        verdict = "NOT_SUPPORTED"
    if H["H7a"] and H["H7b"]:
        implication = ("unconditional rich-class search matches coverage capability at <= ADEQ ops; "
                       "the critic's unique measured benefit is safety outside RICH")
    elif H["H7a"]:
        implication = ("unconditional rich-class search matches coverage capability at <= ADEQ ops; "
                       "the critic trigger is not necessary for coverage capability and its safety "
                       "benefit outside RICH did not reach the preregistered margin")
    elif H["H7b"]:
        implication = ("the critic buys safety outside RICH, but unconditional rich search was not "
                       "cheaper/equal on coverage")
    else:
        implication = ("neither ablation showed the preregistered advantage; report descriptively")

    stats = {
        "schema": "cain42.rsi_adeq1.stats.v1",
        "study_id": "RSI-ADEQ-1-SINGLETON-CRITICISM",
        "paired_solve_ADEQ_ONE_vs_CERT_RETAIN": p_solve,
        "paired_false_ADEQ_ONE_vs_CERT_RETAIN": p_false,
        "paired_solve_ADEQ_ONE_vs_ADEQ_ABSTAIN": p_abs,
        "labels_ADEQ_ONE_minus_EXTRA_LABELS": labels_diff,
        "ops_ADEQ_ONE_minus_CERT_RETAIN_in_base": ops_diff,
        "labels_ADEQ_ONE_minus_CERT_RETAIN_in_base": ib_labels_diff,
        "sign_test_ADEQ_ONE_vs_CERT_RETAIN_coverage": sign_test(per_seed, "ADEQ_ONE", "CERT_RETAIN",
                                                                PRIMARY_KINDS, "correct"),
        "wilson_coverage_solve": {a: wilson(cov[a]["correct"], cov["n"]) for a in ARMS},
        "wilson_coverage_false": {a: wilson(cov[a]["false_commits"], cov["n"]) for a in ARMS},
        "coverage_false_witness": {"n_false": len(cert_false_cov), "witness_n": witness_n,
                                   "witness_rate": round(witness_rate, 4)},
        "flags": H,
    }

    res = {
        "schema": "cain42.rsi_adeq1.results.v1",
        "organization": "FIRME AI CORPORATION", "status_line": STATUS,
        "study_id": "RSI-ADEQ-1-SINGLETON-CRITICISM",
        "prereg_sha256": psha, "test_seeds": seeds,
        "n_tasks": len(rows), "n_tasks_per_arm": len(rows),
        "aggregate": agg, "per_seed": per_seed,
        "false_commit_sets": {lab: false_set(rows, lab) for lab in ARMS},
        "coverage_false_sets": {lab: false_set(rows, lab, PRIMARY_KINDS) for lab in ARMS},
        "stats": stats, "flags": H, "verdict": verdict,
        "architecture_implication": implication,
        "charged_ops_all_arms": sum(r["arms"][lab]["ops"] for r in rows for lab in ARMS),
        "charged_ops_ADEQ_ONE": sum(r["arms"]["ADEQ_ONE"]["ops"] for r in rows),
        "external_replications": 0, "model_calls": 0,
        "rows": rows,
    }
    (OUT / "ADEQ1_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    (OUT / "ADEQ1_STATS.json").write_text(json.dumps(stats, indent=1) + "\n")
    print(json.dumps(stats, indent=1))
    print("coverage", json.dumps(cov, indent=1))
    print("verdict", verdict, "flags", H)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
