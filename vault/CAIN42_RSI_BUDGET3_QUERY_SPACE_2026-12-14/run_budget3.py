#!/usr/bin/env python3
"""RSI-BUDGET-3 driver — query-space closure vs probe-sample closure.

Preregistration is frozen (RFC-3161 + fresh drand seeds) before the held seeds are drawn.
Every primitive application is charged and reported: candidate fitting, the prediction
matrix, probe/check signatures, each query label, and each hidden verification input.
The refutation audit is evaluation cost and is reported separately from agent compute.

Usage:
  python3 run_budget3.py            # dev + freeze prereg + held run
  python3 run_budget3.py --dev      # dev only (no seal)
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
from cain.meta_evo_v10 import probe_starvation as PS  # noqa: E402

OUT = REPO / "CAIN42_RSI_BUDGET3_QUERY_SPACE_2026-12-14"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
DEV_SEEDS = (31011, 31012)
N_HELD = 6
PER = 8
NHID = 64
AUDIT_EXTRA = 256
GRID = [(T, k, r) for T in (8, 10, 12) for k in (2, -2)
        for r in ("sum", "max", "last", "abs_max")]
SPACES = ("S1", "S2", "S3")

# name, criterion, budget rule, probe count (None = full check), query scope
ARMS = [
    ("CHECK_FULL_HYB", "check", "hybrid", None, "full"),
    ("CHECK_FULL_LOG", "check", "log", None, "full"),
    ("CHECK_M2_LOG", "check", "log", 2, "full"),
    ("CHECK_M8_LOG", "check", "log", 8, "full"),
    ("CHECK_M16_LOG", "check", "log", 16, "full"),
    ("CHECK_M32_LOG", "check", "log", 32, "full"),
    ("CHECK_M8_UNB", "check", "unb", 8, "full"),
    ("POOL_LOG", "pool", "log", 0, "full"),
    ("POOL_HYB", "pool", "hybrid", 0, "full"),
    ("POOL_UNB", "pool", "unb", 0, "full"),
    ("BOTH_FULL_LOG", "both", "log", None, "full"),
    ("POOL_SHORT_LOG", "pool", "log", 0, "short"),
]
ARM_NAMES = [a[0] for a in ARMS]


def run_task(sp, task, seed):
    members, pred, shared = PS.prepare(sp, task)
    if not members:
        return None
    hid = PS.extended_hidden(task, NHID, seed)
    full = list(range(len(task["pool"])))
    short = [j for j in full if len(task["pool"][j]) < task["T"]]
    ids_cache = {}

    def ids_for(scope):
        if scope not in ids_cache:
            ids_cache[scope] = PS.cid_of(pred, members, full if scope == "full" else short)
        return ids_cache[scope]

    rows, audit = {}, {}
    for name, kind, rule, m, scope in ARMS:
        kid, kops = None, 0
        if kind in ("check", "both"):
            probes = task["check"] if m is None else random.Random(
                f"probe3|{seed}|{m}|{task['T']}|{task['k']}|{task['red']}").sample(task["check"], m)
            _sig, kid, kops = PS.kid_of(sp, members, probes)
        pidx = full if scope == "full" else short
        cid = ids_for(scope)
        if kind == "pool":
            planned = PS.budget_for(rule, members, pred, cid, pidx)[0]
        elif kind == "check":
            planned = PS.budget_for(rule, members, pred, kid, pidx)[0]
        else:
            planned = max(PS.budget_for("log", members, pred, cid, pidx)[0],
                          PS.budget_for("log", members, pred, kid, pidx)[0])
        r = PS.run_arm(sp, task, members, pred, cid, kid, kind, planned, hid, pidx)
        rows[name] = {"ident": r["ident"], "correct": r["correct"],
                      "premature": r["premature"], "queries": r["queries"],
                      "planned": planned, "n_consistent": r["n_consistent"],
                      "ops": r["ops"] + kops}
        if r["ident"]:
            ref, wit, aops = PS.refute(sp, r["member"], task, AUDIT_EXTRA, seed)
            audit[name] = {"refuted": ref, "witness": wit, "audit_ops": aops}
        else:
            audit[name] = {"refuted": None, "witness": None, "audit_ops": 0}
    return {"rows": rows, "audit": audit, "shared_ops": shared,
            "c0_pool": PS.n_classes(ids_for("full"), members),
            "c0_short": PS.n_classes(ids_for("short"), members),
            "n_members": len(members)}


def run_seed(seed):
    out = []
    for name in SPACES:
        sp = PS.SPACES[name]
        for T, k, r in GRID:
            for i in range(PER):
                t = run_task(sp, PS.build_q(T, k, r, seed * 100 + i, True), seed)
                if t is None:
                    continue
                out.append({"space": name, "T": T, "k": k, "red": r, "i": i,
                            "shared_ops": t["shared_ops"], "c0_pool": t["c0_pool"],
                            "c0_short": t["c0_short"], "n_members": t["n_members"],
                            "arms": t["rows"], "audit": t["audit"]})
    return out


def summarise(rows):
    out = {"n_tasks": len(rows)}
    for name in SPACES:
        R = [r for r in rows if r["space"] == name]
        d = {"programs": len(PS.SPACES[name]),
             "shared_ops_per_task": round(st.fmean(r["shared_ops"] for r in R), 1),
             "n_members_mean": round(st.fmean(r["n_members"] for r in R), 1),
             "c0_pool_mean": round(st.fmean(r["c0_pool"] for r in R), 1),
             "c0_short_mean": round(st.fmean(r["c0_short"] for r in R), 1)}
        for a in ARM_NAMES:
            A = [r["arms"][a] for r in R]
            U = [r["audit"][a] for r in R]
            auditable = [u for u in U if u["refuted"] is not None]
            d[a] = {
                "ident": round(st.fmean(1 if x["ident"] else 0 for x in A), 6),
                "correct64": round(st.fmean(1 if x["correct"] else 0 for x in A), 6),
                "refuted": (round(st.fmean(1 if u["refuted"] else 0 for u in auditable), 6)
                            if auditable else None),
                "n_audited": len(auditable),
                "premature": round(st.fmean(1 if x["premature"] else 0 for x in A), 6),
                "planned": round(st.fmean(x["planned"] for x in A), 3),
                "queries": round(st.fmean(x["queries"] for x in A), 3),
                "marginal_ops": round(st.fmean(x["ops"] for x in A), 1),
                "total_ops": round(st.fmean(x["ops"] + r["shared_ops"] for x, r in zip(A, R)), 1),
            }
        out[name] = d
    return out


def mcnemar_exact(b, c):
    """Two-sided exact McNemar p-value from discordant counts b, c."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / (2 ** n)
    return min(1.0, 2 * tail)


def paired(rows, arm_a, arm_b, field, space):
    R = [r for r in rows if r["space"] == space]
    if field == "refuted":
        pairs = [(r["audit"][arm_a]["refuted"], r["audit"][arm_b]["refuted"]) for r in R
                 if r["audit"][arm_a]["refuted"] is not None
                 and r["audit"][arm_b]["refuted"] is not None]
    else:
        pairs = [(r["arms"][arm_a][field], r["arms"][arm_b][field]) for r in R]
    b = sum(1 for x, y in pairs if x and not y)
    c = sum(1 for x, y in pairs if y and not x)
    return {"a": arm_a, "b": arm_b, "field": field, "space": space, "n_pairs": len(pairs),
            "a_rate": round(st.fmean(1 if x else 0 for x, _ in pairs), 6) if pairs else None,
            "b_rate": round(st.fmean(1 if y else 0 for _, y in pairs), 6) if pairs else None,
            "discordant_a_only": b, "discordant_b_only": c, "mcnemar_p": round(mcnemar_exact(b, c), 6)}


def holm(p):
    order = sorted(p, key=lambda k: p[k])
    m, out, prev = len(order), {}, 0.0
    for i, k in enumerate(order):
        adj = min(1.0, max(prev, (m - i) * p[k]))
        out[k] = round(adj, 6)
        prev = adj
    return out


def evaluate(rows, agg):
    S = lambda n: agg[n]
    contrasts = [
        paired(rows, "CHECK_M8_LOG", "CHECK_FULL_LOG", "refuted", "S2"),
        paired(rows, "POOL_LOG", "CHECK_M8_LOG", "refuted", "S2"),
        paired(rows, "POOL_LOG", "CHECK_FULL_LOG", "refuted", "S2"),
        paired(rows, "BOTH_FULL_LOG", "POOL_LOG", "refuted", "S2"),
        paired(rows, "POOL_SHORT_LOG", "POOL_LOG", "refuted", "S2"),
        paired(rows, "POOL_LOG", "POOL_HYB", "ident", "S2"),
    ]
    R = {}
    R["R1"] = bool(S("S2")["CHECK_M8_LOG"]["refuted"] is not None
                   and S("S2")["CHECK_M8_LOG"]["refuted"] >= 0.05)
    R["R2"] = bool(all(S(n)["POOL_LOG"]["refuted"] is not None
                       and S(n)["POOL_LOG"]["refuted"] <= 0.01 for n in SPACES)
                   and S("S2")["POOL_LOG"]["refuted"] <= S("S2")["CHECK_M8_LOG"]["refuted"] - 0.04)
    R["R3"] = bool(all(abs((S(n)["BOTH_FULL_LOG"]["refuted"] or 0) - (S(n)["POOL_LOG"]["refuted"] or 0)) <= 0.005
                       and abs(S(n)["BOTH_FULL_LOG"]["ident"] - S(n)["POOL_LOG"]["ident"]) <= 0.01
                       for n in SPACES))
    R["R4"] = bool(all(S(n)["POOL_LOG"]["ident"] >= 0.995 for n in SPACES)
                   and all(S(n)["POOL_LOG"]["ident"] >= S(n)["POOL_HYB"]["ident"] for n in SPACES))
    R["R5"] = bool(all(S(n)["POOL_LOG"]["total_ops"] <= 0.90 * S(n)["CHECK_FULL_LOG"]["total_ops"]
                       and S(n)["POOL_LOG"]["marginal_ops"] <= 0.10 * S(n)["CHECK_FULL_LOG"]["marginal_ops"]
                       for n in ("S2", "S3")))
    R["R6"] = bool(S("S2")["POOL_SHORT_LOG"]["refuted"] >= 0.50
                   and S("S3")["POOL_SHORT_LOG"]["refuted"] >= 0.50)
    R["R7"] = bool(all(abs((S(n)["POOL_LOG"]["refuted"] or 0)
                           - (S(n)["CHECK_FULL_LOG"]["refuted"] or 0)) <= 0.01 for n in SPACES))
    seq = [S("S2")[a]["refuted"] or 0.0 for a in
           ("CHECK_M2_LOG", "CHECK_M8_LOG", "CHECK_M16_LOG", "CHECK_M32_LOG", "CHECK_FULL_LOG")]
    R["R8"] = all(seq[i] >= seq[i + 1] for i in range(len(seq) - 1))
    p = {"R1": contrasts[0]["mcnemar_p"], "R2": contrasts[1]["mcnemar_p"],
         "R3": contrasts[3]["mcnemar_p"], "R6": contrasts[4]["mcnemar_p"],
         "R4": contrasts[5]["mcnemar_p"]}
    if R["R2"] and R["R3"] and R["R4"] and R["R5"] and R["R6"] and R["R7"]:
        verdict = "QUERY_SPACE_CLOSURE_SUPPORTED"
    elif R["R2"] and R["R4"] and R["R6"] and R["R7"]:
        verdict = "PARTIAL"
    else:
        verdict = "NOT_SUPPORTED"
    return {"flags": R, "primary_p_values": p, "holm": holm(p), "contrasts": contrasts,
            "probe_starvation_unsound": R["R1"], "verdict": verdict}


def main():
    dev_only = "--dev" in sys.argv
    resume = "--resume" in sys.argv
    OUT.mkdir(exist_ok=True)

    dev_rows = [r for s in DEV_SEEDS for r in run_seed(s)]
    dev = {"aggregate": summarise(dev_rows)}
    (OUT / "BUDGET3_DEV.json").write_text(json.dumps(dev, indent=1) + "\n")
    print("DEV aggregate written", flush=True)
    for n in SPACES:
        d = dev["aggregate"][n]
        print(f"  {n} POOL_LOG ident {d['POOL_LOG']['ident']} ref {d['POOL_LOG']['refuted']} "
              f"| CHECK_M8 ref {d['CHECK_M8_LOG']['refuted']} | SHORT ref "
              f"{d['POOL_SHORT_LOG']['refuted']}", flush=True)
    if dev_only:
        return 0

    code_hashes = {f: hashlib.sha256((REPO / f).read_bytes()).hexdigest()
                   for f in ("cain/meta_evo_v10/probe_starvation.py",
                             "CAIN42_RSI_BUDGET3_QUERY_SPACE_2026-12-14/run_budget3.py",
                             "CAIN42_RSI_BUDGET3_QUERY_SPACE_2026-12-14/verify_budget3_offline.py")}

    if resume:
        res0 = json.loads((OUT / "BUDGET3_RESULTS.json").read_text())
        seeds, ok, tsa = list(res0["test_seeds"]), bool(res0.get("rfc3161_verified")), res0.get("tsa")
        psha = hashlib.sha256((OUT / "BUDGET3_PREREGISTRATION.json").read_bytes()).hexdigest()
        print("RESUME prereg", psha[:16], "seeds", seeds, flush=True)
    else:
        beacon = get_drand_beacon()
        bb = bytes.fromhex(beacon["randomness"])
        seeds, i = [], 0
        while len(seeds) < N_HELD:
            s = int.from_bytes(hashlib.sha256(bb + b"|budget3|" + i.to_bytes(4, "big")).digest()[:4],
                               "big") % 80000 + 90000
            if s not in seeds:
                seeds.append(s)
            i += 1
        pre = {
            "schema": "cain42.rsi_budget3.preregistration.v1",
            "organization": "FIRME AI CORPORATION", "status_line": STATUS,
            "study_id": "RSI-BUDGET-3-QUERY-SPACE-CLOSURE",
            "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "question": ("BUDGET-2 identifies when candidates agree on a sampled probe set, and "
                         "derives its budget from that probe partition. Is probe equivalence a sound "
                         "identification criterion, and does query-space closure dominate it?"),
            "mechanisms": {
                "cid": "pool-relative behaviour class: each candidate's full prediction vector over the declared query pool",
                "kid": "check-signature class on a probe sample (BUDGET-2)",
                "pool_closure": "identify when all consistent candidates share one cid (no available query separates them)",
                "hybrid": "ceil(log2 C0)+1 if C0<=16 else ceil(e_myopic)+1",
                "log": "ceil(log2 C0)+1 (halving bound, guaranteed coverage)",
                "unbounded": "no query budget (criterion isolated from budget)",
                "short_pool": "query pool truncated to lengths < T (impoverished interface control)"},
            "arms": [{"name": a[0], "criterion": a[1], "budget": a[2],
                      "probes": a[3], "query_scope": a[4]} for a in ARMS],
            "endpoints": {
                "primary": "refutation rate = P(identified hypothesis differs from the true function on an input the agent could have queried)",
                "secondary": ["identification rate", "exact correctness on 64 hidden samples",
                              "premature identification (identified while query-distinguishable)",
                              "planned budget", "charged marginal ops", "charged total ops"]},
            "hypotheses": {
                "R1": "probe starvation is unsound: refuted(CHECK_M8_LOG) >= 0.05 in S2",
                "R2": "query-space closure is sound: refuted(POOL_LOG) <= 0.01 everywhere and >= 0.04 below CHECK_M8_LOG in S2",
                "R3": "the probe check set is redundant: BOTH_FULL_LOG matches POOL_LOG on refutation (<=0.005) and identification (<=0.01)",
                "R4": "closure coverage: ident(POOL_LOG) >= 0.995 everywhere and >= ident(POOL_HYB)",
                "R5": "cost: total_ops(POOL_LOG) <= 0.90x CHECK_FULL_LOG and marginal_ops <= 0.10x in S2,S3",
                "R6": "span is necessary: refuted(POOL_SHORT_LOG) >= 0.50 in S2,S3",
                "R7": "closure matches the full-probe gold standard: |refuted(POOL_LOG)-refuted(CHECK_FULL_LOG)| <= 0.01",
                "R8": "dose response (descriptive, not in the decision rule): refutation in S2 is non-increasing over probe counts 2,8,16,32,88"},
            "decision": ("QUERY_SPACE_CLOSURE_SUPPORTED iff R2,R3,R4,R5,R6,R7; PARTIAL iff R2,R4,R6,R7; "
                         "else NOT_SUPPORTED. R1 is reported separately as evidence about the prior criterion."),
            "statistics": {"refutation": "exact McNemar on paired tasks; Holm over the five principal p-values",
                           "alpha": 0.05},
            "sample": {"dev_seeds": list(DEV_SEEDS), "n_held_seeds": N_HELD,
                       "tasks_per_space_per_seed": len(GRID) * PER,
                       "hidden_verification_samples": NHID,
                       "audit_fresh_inputs": AUDIT_EXTRA,
                       "test_seeds": seeds, "test_seeds_derived_from": beacon},
            "dev_base_rates": dev["aggregate"],
            "compute_policy": ("every primitive application charged: fit (|space| x |visible|), prediction "
                               "matrix (|members| x |pool|), probe/check signatures (|members| x m), each "
                               "query label (|members|+1), each hidden verification (n_hidden). The "
                               "refutation audit is evaluation cost and reported separately."),
            "code_hashes": code_hashes,
            "external_replications": 0, "model_calls": 0,
        }
        (OUT / "BUDGET3_PREREGISTRATION.json").write_text(json.dumps(pre, indent=1) + "\n")
        ok, tsa = tsr_stamp(OUT / "BUDGET3_PREREGISTRATION.json")
        psha = hashlib.sha256((OUT / "BUDGET3_PREREGISTRATION.json").read_bytes()).hexdigest()
        (OUT / "CODE_MANIFEST.json").write_text(json.dumps({"code_hashes": code_hashes}, indent=1) + "\n")
        print("prereg", psha[:16], "rfc3161", ok, tsa, "seeds", seeds, flush=True)

    rows, per_seed = [], {}
    part = OUT / "BUDGET3_PARTIAL.json"
    if resume and part.exists():
        p = json.loads(part.read_text())
        rows, per_seed = p["rows"], p["per_seed"]
        print("resume: seeds already done", sorted(per_seed), flush=True)
    for s in seeds:
        if str(s) in per_seed:
            continue
        rr = run_seed(s)
        rows.extend(rr)
        per_seed[str(s)] = summarise(rr)
        part.write_text(json.dumps({"rows": rows, "per_seed": per_seed}) + "\n")
        print("seed", s, "done", len(rows), "tasks", flush=True)

    agg = summarise(rows)
    ev = evaluate(rows, agg)
    res = {
        "schema": "cain42.rsi_budget3.results.v1",
        "organization": "FIRME AI CORPORATION", "status_line": STATUS,
        "study_id": "RSI-BUDGET-3-QUERY-SPACE-CLOSURE",
        "prereg_sha256": psha, "rfc3161_verified": ok, "tsa": tsa,
        "test_seeds": seeds, "n_tasks": len(rows), "aggregate": agg, "per_seed": per_seed,
        "evaluation": ev, "flags": ev["flags"], "verdict": ev["verdict"],
        "charged_ops_agent": sum(r["shared_ops"] + sum(a["ops"] for a in r["arms"].values())
                                 for r in rows),
        "charged_ops_audit": sum(u["audit_ops"] for r in rows for u in r["audit"].values()),
        "external_replications": 0, "model_calls": 0, "rows": rows,
    }
    (OUT / "BUDGET3_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(ev, indent=1))
    print("VERDICT", ev["verdict"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
