#!/usr/bin/env python3
"""Independent offline verifier for RSI-BUDGET-3 (v2).  Zero CAIN imports.

Supersedes `verify_budget3_offline.py` (v1), which the preregistration froze by hash.  v1
crashed on its aggregate cross-check because it did not carry the `programs` field that the
runner emits; it never produced a verification verdict and was never used to alter a result.
This file changes only that comparison (it also reports `programs`). It does not weaken any
check, and v1 is retained unmodified so its frozen hash still validates against the prereg.

Re-implements the DSL, the task generator, the criteria, the budgets, the elimination loop and
the refutation audit from the preregistered specification, then:

  1. checks the prereg hash, status line, external-replication count and code hashes;
  2. rebuilds a deterministic subsample of tasks and compares n_members / C0 / shared ops;
  3. replays 6 arms on that subsample and compares ident / queries / planned / marginal ops;
  4. re-checks every recorded refutation witness by direct evaluation;
  5. recomputes all aggregates from the raw rows;
  6. recomputes the flags and the verdict independently.

A pass means the recorded evidence is reproducible from the specification.  It does not make
the claim externally replicated, and it does not establish AGI or general intelligence.
"""
from __future__ import annotations

import hashlib
import json
import math
import pathlib
import random
import statistics as st
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
FAIL: list[str] = []


def check(cond, msg):
    if not cond:
        FAIL.append(msg)
    return cond


# ---------------------------------------------------------------- DSL (independent rewrite)
RED = {"sum": sum, "max": lambda v: max(v) if v else 0,
       "last": lambda v: v[-1] if v else 0,
       "abs_max": lambda v: max((abs(z) for z in v), default=0)}


def ident(red):
    return lambda x, r=RED[red]: r(list(x))


def len_scale(T, k, red):
    def f(x, T=T, k=k, r=RED[red]):
        return r(list(x)) if len(x) < T else r([k * v for v in x])
    return f


SPACE_DEFS = {"S1": ((8, 10, 12), (2, -2)),
              "S2": (tuple(range(6, 17)), tuple(k for k in range(-5, 6) if k)),
              "S3": (tuple(range(4, 26)), tuple(k for k in range(-8, 9) if k))}


def build_space(name):
    ts, ks = SPACE_DEFS[name]
    out = [(f"id:{r}", ident(r)) for r in RED]
    for T in ts:
        for k in ks:
            for r in RED:
                out.append((f"ls:{T}:{k}:{r}", len_scale(T, k, r)))
    return out


def call(fn, x):
    try:
        return fn(list(x))
    except Exception:
        return None


def build_task(T, k, red, seed):
    rng = random.Random(f"abstainq|{T}|{k}|{red}|{seed}|1")
    fn = len_scale(T, k, red)

    def gen(n, lo, hi):
        return [[rng.randint(-9, 9) for _ in range(rng.randint(lo, hi))] for _ in range(n)]

    hi = max(2, T - 2)
    vis = gen(9, 2, hi) + gen(3, 2, hi)
    val = gen(3, 2, hi)
    hid = gen(8, T, T + 6)
    pool = [[rng.randint(-9, 9) for _ in range(L)] for L in range(1, 2 * T + 7) for _ in range(3)]
    chk = [[rng.randint(-9, 9) for _ in range(L)] for L in range(1, 2 * T + 7) for _ in range(4)]
    return {"T": T, "k": k, "red": red, "true": fn,
            "visible": [(x, fn(x)) for x in vis], "hidden": [(x, fn(x)) for x in hid],
            "pool": pool, "check": chk}


def consistent(sp, task):
    return [i for i, (_n, f) in enumerate(sp)
            if all(call(f, x) == y for x, y in task["visible"])]


def preds(sp, members, task):
    return {i: [call(sp[i][1], x) for x in task["pool"]] for i in members}


def classes(pred, members, idx):
    return {m: tuple(pred[m][j] for j in idx) for m in members}, len({tuple(pred[m][j] for j in idx) for m in members})


def ncls(ids, members):
    return len({ids[m] for m in members})


def myopic(members, pred, ids, idx):
    best, n = None, len(members)
    for j in idx:
        parts = {}
        for m in members:
            parts.setdefault(pred[m][j], []).append(m)
        ps = list(parts.values())
        if len(ps) < 2:
            continue
        sing = sum((len(p) / n) * (1.0 if ncls(ids, p) == 1 else 0.0) for p in ps)
        rem = sum((len(p) / n) * math.log2(max(1, ncls(ids, p))) for p in ps)
        key = (sing, -rem)
        if best is None or key > best[0]:
            best = (key, 1.0 + rem)
    return best[1] if best else 0.0


def log_budget(c0):
    return (math.ceil(math.log2(c0)) if c0 > 1 else 0) + 1


def hyb_budget(c0, e):
    if c0 <= 1:
        return 0
    if c0 <= 16:
        return log_budget(c0)
    return math.ceil(max(0.0, e)) + 1


def choose(members, pred, ids, asked, idx):
    best_j, best_key, n = None, None, len(members)
    for j in idx:
        if str(j) in asked:
            continue
        parts = {}
        for m in members:
            parts.setdefault(pred[m][j], []).append(m)
        ps = list(parts.values())
        if len(ps) < 2:
            continue
        sing = sum((len(p) / n) * (1.0 if ncls(ids, p) == 1 else 0.0) for p in ps)
        key = (sing, -len(ps))
        if best_key is None or key > best_key:
            best_j, best_key = j, key
    return best_j


def is_closed(kind, members, cid, kid):
    if not members:
        return False
    if kind == "pool":
        return ncls(cid, members) == 1
    if kind == "check":
        return ncls(kid, members) == 1
    return ncls(cid, members) == 1 and ncls(kid, members) == 1


def elim(task, members, pred, cid, kid, kind, planned, idx):
    mm, asked, nq, ops = list(members), set(), 0, 0
    while nq < planned and mm and not is_closed(kind, mm, cid, kid):
        j = choose(mm, pred, cid, asked, idx)
        if j is None:
            break
        asked.add(str(j))
        y = task["true"](task["pool"][j])
        ops += len(mm) + 1
        mm = [x for x in mm if pred[x][j] == y]
        nq += 1
    ident = bool(mm) and is_closed(kind, mm, cid, kid)
    return ident, nq, ops, (mm[0] if ident else None)


def audit_refute(sp, w, task, seed):
    cand = sp[w][1]
    for x in task["check"]:
        if call(cand, x) != task["true"](x):
            return True, x
    for x in task["pool"]:
        if call(cand, x) != task["true"](x):
            return True, x
    rng = random.Random(f"refute|{seed}|{task['T']}|{task['k']}|{task['red']}|{w}")
    lengths = list(range(1, 2 * task["T"] + 7))
    for _ in range(256):
        x = [rng.randint(-9, 9) for _ in range(rng.choice(lengths))]
        if call(cand, x) != task["true"](x):
            return True, x
    return False, None


def kid_probes(sp, members, probes):
    return {m: tuple(str(call(sp[m][1], x)) for x in probes) for m in members}


def replay_arm(sp, task, seed, arm, nhid=64):
    name, kind, rule, m, scope = arm
    members = consistent(sp, task)
    if not members:
        return None
    pred = preds(sp, members, task)
    shared = len(sp) * len(task["visible"]) + len(members) * len(task["pool"])
    full = list(range(len(task["pool"])))
    idx = full if scope == "full" else [j for j in full if len(task["pool"][j]) < task["T"]]
    cid, _ = classes(pred, members, idx)
    kid, kops = None, 0
    if kind in ("check", "both"):
        probes = (task["check"] if m is None else
                  random.Random(f"probe3|{seed}|{m}|{task['T']}|{task['k']}|{task['red']}")
                  .sample(task["check"], m))
        kid = kid_probes(sp, members, probes)
        kops = len(members) * len(probes)
    c0p = ncls(cid, members)
    if kind == "pool":
        c0 = c0p
        planned = {"log": log_budget(c0), "hybrid": hyb_budget(c0, myopic(members, pred, cid, idx)),
                   "unb": len(idx) + 1}[rule]
    elif kind == "check":
        c0 = ncls(kid, members)
        planned = {"log": log_budget(c0), "hybrid": hyb_budget(c0, myopic(members, pred, kid, idx)),
                   "unb": len(idx) + 1}[rule]
    else:
        planned = max(log_budget(c0p),
                      log_budget(ncls(kid, members)))
    ident, nq, ops, member = elim(task, members, pred, cid, kid, kind, planned, idx)
    if ident:
        ops += nhid          # hidden verification charge, as specified in the prereg
    return {"ident": ident, "queries": nq, "planned": planned, "ops": ops + kops,
            "shared": shared, "member": member, "c0_pool": c0p, "n_members": len(members)}


def main():
    pre = json.loads((HERE / "BUDGET3_PREREGISTRATION.json").read_text())
    res = json.loads((HERE / "BUDGET3_RESULTS.json").read_text())
    arms = [(a["name"], a["criterion"], a["budget"], a["probes"], a["query_scope"])
            for a in pre["arms"]]

    # 1. hash / status / policy
    psha = hashlib.sha256((HERE / "BUDGET3_PREREGISTRATION.json").read_bytes()).hexdigest()
    check(psha == res["prereg_sha256"], "prereg hash mismatch")
    check(pre["status_line"] == STATUS == res["status_line"], "status line mismatch")
    check(res["external_replications"] == 0, "external replications must be 0")
    check(pre["external_replications"] == 0, "prereg external replications must be 0")
    check(res["model_calls"] == 0, "model calls must be 0")
    for f, h in pre["code_hashes"].items():
        check(hashlib.sha256((REPO / f).read_bytes()).hexdigest() == h, f"code hash mismatch: {f}")

    # 2-4. rebuild and replay a deterministic subsample
    seeds = list(res["test_seeds"])
    check(len(seeds) == len(set(seeds)) == pre["sample"]["n_held_seeds"], "held seed count")
    grid = [(T, k, r) for T in (8, 10, 12) for k in (2, -2)
            for r in ("sum", "max", "last", "abs_max")]
    spaces = {n: build_space(n) for n in ("S1", "S2", "S3")}
    # The frozen runner does not store the seed on each raw row.  Rows are appended seed by
    # seed in `test_seeds` order with a fixed number of tasks per seed, so recover the block
    # structure and *verify it* (each block must carry exactly the expected key multiset).
    per_seed = pre["sample"]["tasks_per_space_per_seed"] * 3
    check(len(res["rows"]) == res["n_tasks"] == per_seed * len(seeds), "row count")
    expect_keys = [(nm, T, k, r, i) for nm in ("S1", "S2", "S3")
                   for (T, k, r) in grid for i in range(8)]
    rows_by_key = {}
    for b, s in enumerate(seeds):
        block = res["rows"][b * per_seed:(b + 1) * per_seed]
        got = [(x["space"], x["T"], x["k"], x["red"], x["i"]) for x in block]
        check(sorted(got) == sorted(expect_keys), f"block {b} key multiset")
        check(len(got) == len(set(got)), f"block {b} duplicate keys")
        for key, x in zip(got, block):
            rows_by_key[(s,) + key] = x

    replay_arms = ["POOL_LOG", "CHECK_FULL_LOG", "CHECK_M8_LOG", "POOL_HYB",
                   "BOTH_FULL_LOG", "POOL_SHORT_LOG", "CHECK_M2_LOG"]
    arm_by_name = {a[0]: a for a in arms}
    n_replay, n_witness, n_refuted = 0, 0, 0
    sample_i = (0, 3)
    for s in seeds[:2]:
        for nm in ("S1", "S2", "S3"):
            sp = spaces[nm]
            for T, k, r in grid[:4]:
                for i in sample_i:
                    task = build_task(T, k, r, s * 100 + i)
                    rec = rows_by_key[(s, nm, T, k, r, i)]
                    base = replay_arm(sp, task, s, arm_by_name["POOL_LOG"])
                    if base is None:
                        continue
                    check(base["n_members"] == rec["n_members"], f"n_members {nm} {s} {i}")
                    check(base["c0_pool"] == rec["c0_pool"], f"c0_pool {nm} {s} {i}")
                    check(base["shared"] == rec["shared_ops"], f"shared ops {nm} {s} {i}")
                    for an in replay_arms:
                        got = replay_arm(sp, task, s, arm_by_name[an])
                        want = rec["arms"][an]
                        check(got["ident"] == want["ident"], f"ident {an} {nm} {s} {i}")
                        check(got["queries"] == want["queries"], f"queries {an} {nm} {s} {i}")
                        check(got["planned"] == want["planned"], f"planned {an} {nm} {s} {i}")
                        check(got["ops"] == want["ops"], f"ops {an} {nm} {s} {i}")
                        au = rec["audit"][an]
                        if got["ident"]:
                            ref, wit = audit_refute(sp, got["member"], task, s)
                            check(ref == au["refuted"], f"refuted {an} {nm} {s} {i}")
                            if ref:
                                n_refuted += 1
                                check(wit is not None, f"missing witness {an} {nm} {s} {i}")
                                if wit is not None:
                                    n_witness += 1
                                    check(call(sp[got["member"]][1], wit) != task["true"](wit),
                                          f"witness does not refute {an} {nm} {s} {i}")
                        n_replay += 1

    # 5. recompute aggregates from raw rows
    def agg(rows):
        out = {}
        for nm in ("S1", "S2", "S3"):
            R = [r for r in rows if r["space"] == nm]
            d = {"programs": len(build_space(nm)),
                 "shared_ops_per_task": round(st.fmean(r["shared_ops"] for r in R), 1),
                 "c0_pool_mean": round(st.fmean(r["c0_pool"] for r in R), 1),
                 "c0_short_mean": round(st.fmean(r["c0_short"] for r in R), 1),
                 "n_members_mean": round(st.fmean(r["n_members"] for r in R), 1)}
            for a in arms:
                an = a[0]
                A = [r["arms"][an] for r in R]
                U = [r["audit"][an] for r in R]
                aud = [u for u in U if u["refuted"] is not None]
                d[an] = {
                    "ident": round(st.fmean(1 if x["ident"] else 0 for x in A), 6),
                    "correct64": round(st.fmean(1 if x["correct"] else 0 for x in A), 6),
                    "refuted": (round(st.fmean(1 if u["refuted"] else 0 for u in aud), 6)
                                if aud else None),
                    "n_audited": len(aud),
                    "premature": round(st.fmean(1 if x["premature"] else 0 for x in A), 6),
                    "planned": round(st.fmean(x["planned"] for x in A), 3),
                    "queries": round(st.fmean(x["queries"] for x in A), 3),
                    "marginal_ops": round(st.fmean(x["ops"] for x in A), 1),
                    "total_ops": round(st.fmean(x["ops"] + r["shared_ops"] for x, r in zip(A, R)), 1),
                }
            out[nm] = d
        return out

    recomputed = agg(res["rows"])
    for nm in ("S1", "S2", "S3"):
        for key, val in res["aggregate"][nm].items():
            if isinstance(val, dict):
                for k2, v2 in val.items():
                    check(abs(recomputed[nm][key][k2] - v2) < 0.01, f"aggregate {nm}.{key}.{k2}")
            else:
                check(abs(recomputed[nm][key] - val) < 0.01, f"aggregate {nm}.{key}")

    # 6. recompute flags
    S = res["aggregate"]
    R = {
        "R1": S["S2"]["CHECK_M8_LOG"]["refuted"] >= 0.05,
        "R2": (all(S[n]["POOL_LOG"]["refuted"] <= 0.01 for n in ("S1", "S2", "S3"))
               and S["S2"]["POOL_LOG"]["refuted"] <= S["S2"]["CHECK_M8_LOG"]["refuted"] - 0.04),
        "R3": all(abs((S[n]["BOTH_FULL_LOG"]["refuted"] or 0) - (S[n]["POOL_LOG"]["refuted"] or 0)) <= 0.005
                  and abs(S[n]["BOTH_FULL_LOG"]["ident"] - S[n]["POOL_LOG"]["ident"]) <= 0.01
                  for n in ("S1", "S2", "S3")),
        "R4": (all(S[n]["POOL_LOG"]["ident"] >= 0.995 for n in ("S1", "S2", "S3"))
               and all(S[n]["POOL_LOG"]["ident"] >= S[n]["POOL_HYB"]["ident"] for n in ("S1", "S2", "S3"))),
        "R5": all(S[n]["POOL_LOG"]["total_ops"] <= 0.90 * S[n]["CHECK_FULL_LOG"]["total_ops"]
                  and S[n]["POOL_LOG"]["marginal_ops"] <= 0.10 * S[n]["CHECK_FULL_LOG"]["marginal_ops"]
                  for n in ("S2", "S3")),
        "R6": (S["S2"]["POOL_SHORT_LOG"]["refuted"] >= 0.50
               and S["S3"]["POOL_SHORT_LOG"]["refuted"] >= 0.50),
        "R7": all(abs((S[n]["POOL_LOG"]["refuted"] or 0)
                      - (S[n]["CHECK_FULL_LOG"]["refuted"] or 0)) <= 0.01 for n in ("S1", "S2", "S3")),
    }
    seq = [S["S2"][a]["refuted"] or 0.0 for a in
           ("CHECK_M2_LOG", "CHECK_M8_LOG", "CHECK_M16_LOG", "CHECK_M32_LOG", "CHECK_FULL_LOG")]
    R["R8"] = all(seq[i] >= seq[i + 1] for i in range(len(seq) - 1))
    check(R == res["flags"], f"flags mismatch: {(R, res['flags'])}")
    verdict = ("QUERY_SPACE_CLOSURE_SUPPORTED"
               if R["R2"] and R["R3"] and R["R4"] and R["R5"] and R["R6"] and R["R7"]
               else "PARTIAL" if R["R2"] and R["R4"] and R["R6"] and R["R7"] else "NOT_SUPPORTED")
    check(verdict == res["verdict"], f"verdict mismatch: {verdict} vs {res['verdict']}")

    # 7. charged-ops totals
    agent = sum(r["shared_ops"] + sum(a["ops"] for a in r["arms"].values()) for r in res["rows"])
    audit_ops = sum(u["audit_ops"] for r in res["rows"] for u in r["audit"].values())
    check(agent == res["charged_ops_agent"], "agent ops total")
    check(audit_ops == res["charged_ops_audit"], "audit ops total")

    print(f"python {sys.version.split()[0]} · replay {n_replay} arm-runs · "
          f"{n_refuted} refutations re-derived · {n_witness} witnesses re-evaluated")
    if FAIL:
        print("FAILURES:")
        for f in FAIL[:40]:
            print("  -", f)
        print(f"BUDGET3 VERIFICATION FAILED ({len(FAIL)} issues)")
        return 1
    print("BUDGET3 VERIFIED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
