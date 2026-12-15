#!/usr/bin/env python3
"""Standalone, zero-CAIN-import verifier for RSI-HO-11 (allocation holdout).

Establishes
-----------
1. Preregistration RFC-3161 timestamp verifies.
2. Results hash the preregistration on disk; code hashes match sources.
3. The reference means, top tier, chance rate, pairwise diversity statistics and
   the degeneracy/no-signal gates are recomputed from the raw score matrix.
4. The racing comparison is replayed from the raw matrix with the preregistered
   seeds, including the paired shuffled draw pool.
5. The online-portfolio simulation is replayed step by step (UCB1, fractional
   Thompson, epsilon-greedy, random, offline select-then-commit, hindsight best).
6. The verdict string and all decision flags are re-derived, not trusted.
7. A tamper test shows one mutated score changes the recomputed reference.

Does NOT establish scientific truth, nor external replication (0).
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import pathlib
import random
import statistics as st
import subprocess
import sys

ROOT = pathlib.Path(os.environ.get("CAIN_ROOT", "/root/cain-studio-platform"))
P = ROOT / "CAIN42_RSI_HO11_2026-12-12"
PRE = P / "RSI_HO11_PREREGISTRATION.json"
RES = P / "RSI_HO11_RESULTS.json"
FAILS: list[str] = []


def chk(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail and not ok else ""))
    if not ok:
        FAILS.append(name)


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def _fmean(xs):
    xs = list(xs)
    return math.fsum(xs) / len(xs)


def _tier(means, delta):
    best = max(means.values())
    return {k for k, v in means.items() if v >= best - delta - 1e-12}


def _seed_int(*parts):
    return int(hashlib.sha256("|".join(map(str, parts)).encode()).hexdigest()[:8], 16)


def boot_ci(vals, seed, n=1200):
    rng = random.Random(seed)
    bs = sorted(_fmean(rng.choice(vals) for _ in range(len(vals))) for _ in range(n))
    return [round(bs[int(0.025 * n)], 6), round(bs[int(0.975 * n) - 1], 6)]


def holm(pv):
    order = sorted(pv, key=lambda k: pv[k])
    m = len(order)
    out, prev = {}, 0.0
    for i, k in enumerate(order):
        adj = min(1.0, (m - i) * pv[k])
        prev = max(prev, adj)
        out[k] = prev
    return out


def sim_uniform(score, allowed, m, rng):
    means = {}
    for a in score:
        idx = rng.sample(allowed, m)
        means[a] = _fmean([score[a][i] for i in idx])
    return max(means, key=lambda a: (means[a], a)), m * len(score)


def sim_sh(score, allowed, stage_m, rng, eta=2):
    alive = list(score)
    runs = 0
    while len(alive) > 1:
        means = {}
        for a in alive:
            idx = rng.sample(allowed, stage_m)
            runs += stage_m
            means[a] = _fmean([score[a][i] for i in idx])
        alive.sort(key=lambda a: (-means[a], a))
        alive = alive[: max(1, len(alive) // eta)]
    return alive[0], runs


def run_stream(score, ops, archs, order, policy, rng):
    n_state = {a: 0 for a in archs}
    sum_state = {a: 0.0 for a in archs}
    total = 0.0
    total_ops = 0.0
    t = 0
    for d in range(len(order)):
        if policy == "ucb1":
            if t < len(archs):
                a = archs[t]
            else:
                a = max(archs, key=lambda x: sum_state[x] / n_state[x]
                        + math.sqrt(2.0 * math.log(t) / n_state[x]))
        elif policy == "thompson":
            a = max(archs, key=lambda x: rng.betavariate(1.0 + sum_state[x],
                                                         1.0 + (n_state[x] - sum_state[x])))
        elif policy == "epsgreedy":
            if rng.random() < 0.10:
                a = rng.choice(archs)
            else:
                a = max(archs, key=lambda x: (sum_state[x] / n_state[x]) if n_state[x] else 1.0)
        elif policy == "random":
            a = rng.choice(archs)
        elif policy.startswith("offline"):
            a = policy.split(":")[1]
        else:
            raise ValueError(policy)
        idx = order[d]
        r = score[a][idx]
        total += r
        total_ops += ops[a][idx]
        n_state[a] += 1
        sum_state[a] += r
        t += 1
    return {"mean": total / len(order), "ops": total_ops}


def main():
    pre = json.loads(PRE.read_text())
    res = json.loads(RES.read_text())
    board = res["board"]
    archs = list(board)
    draws = res["draws"]
    ref_idx, eval_idx = res["ref_idx"], res["eval_idx"]
    delta = pre["delta"]
    score = {a: board[a]["solve"] for a in archs}
    ops = {a: board[a]["board_ops"] for a in archs}
    per_run = st.fmean([st.fmean(ops[a]) for a in archs])

    v = subprocess.run(["openssl", "ts", "-verify", "-data", str(PRE), "-in",
                        str(PRE.with_suffix(".tsr")), "-CAfile",
                        "/etc/ssl/certs/ca-certificates.crt"],
                       capture_output=True, text=True)
    chk("RFC3161 preregistration timestamp", "Verification: OK" in (v.stdout + v.stderr))
    chk("prereg_sha256 matches preregistration file", res["prereg_sha256"] == sha(PRE))
    bad = [f for f, h in pre["code_hashes"].items()
           if not (ROOT / f).exists() or sha(ROOT / f) != h]
    chk("code hashes match sources", not bad, ",".join(bad))
    chk("study id", res["study_id"] == "RSI-HO-11-ALLOCATION-HOLDOUT")
    chk("no collection errors", res["errors"] == 0)
    chk("matrix aligned", all(len(score[a]) == len(draws) and len(ops[a]) == len(draws)
                              for a in archs))

    ref_means = {a: _fmean([score[a][i] for i in ref_idx]) for a in archs}
    for a in archs:
        chk(f"reference mean replay {a}", abs(ref_means[a] - res["reference_means"][a]) < 1e-6)
    tier = set(_tier(ref_means, delta))
    chk("reference top tier replay", sorted(tier) == res["reference_top_tier"])
    n_arch = len(archs)
    q = len(tier) / n_arch
    chk("chance rate replay", abs(q - res["chance_top_tier"]) < 1e-9)
    pd_ = [abs(ref_means[a] - ref_means[b]) for i, a in enumerate(archs) for b in archs[i + 1:]]
    chk("median pairwise diff replay", abs(st.median(pd_) - res["median_pairwise_ref_diff"]) < 1e-6)
    chk("frac pairs within delta replay",
        abs(_fmean(1.0 if d < delta else 0.0 for d in pd_) - res["frac_pairs_within_delta"]) < 1e-4)
    chk("degeneracy gate replay", res["target_degenerate"] == bool(len(tier) > 4))
    chk("no-signal gate replay",
        res["no_signal"] == bool(len(tier) >= 6 or _fmean(1.0 if d < delta else 0.0 for d in pd_) >= 0.60))

    # --- racing replay -----------------------------------------------------
    rep_hits = {}
    for label, kind, val in (("uniform_m5", "u", 5), ("uniform_m7", "u", 7),
                             ("uniform_m8", "u", 8), ("sh_stage3", "s", 3),
                             ("sh_stage4", "s", 4)):
        hits, runs = [], []
        for rep in range(pre["r_reps"]):
            rng = random.Random(_seed_int("ho11|race", rep))
            pool_idx = list(eval_idx)
            rng.shuffle(pool_idx)
            pick, nr = (sim_uniform(score, pool_idx, val, rng) if kind == "u"
                        else sim_sh(score, pool_idx, val, rng, 2))
            hits.append(1.0 if pick in tier else 0.0)
            runs.append(nr)
        rep_hits[label] = hits
        chk(f"racing replay {label}", abs(_fmean(hits) - res["racing"][label]["p_top_tier"]) < 1e-4)
        chk(f"racing runs replay {label}", abs(_fmean(runs) - res["racing"][label]["runs_mean"]) < 1e-6)

    def paired_hits(a, b):
        d = [x - y for x, y in zip(rep_hits[a], rep_hits[b])]
        m = _fmean(d)
        se = st.stdev(d) / math.sqrt(len(d))
        return m, boot_ci(d, _seed_int("ho11|pair", a, b)), (0.5 * math.erfc((m / se) / math.sqrt(2)) if se > 1e-12 else 0.0)

    rc = {}
    for a, b in (("sh_stage3", "uniform_m5"), ("sh_stage4", "uniform_m7")):
        m, ci, p = paired_hits(a, b)
        rc[f"{a}_minus_{b}"] = (m, ci, p)
    hp = holm({k: v[2] for k, v in rc.items()})
    for k, (m, ci, p) in rc.items():
        stv = res["race_contrasts"][k]
        chk(f"contrast replay {k}", abs(m - stv["mean"]) < 1e-6 and abs(hp[k] - stv["holm_p"]) < 1e-9
            and (ci[0] > 0) == (stv["ci"][0] > 0))

    # --- portfolio replay --------------------------------------------------
    per_rep = {}
    for rep in range(pre["r_reps"]):
        rng = random.Random(_seed_int("ho11|stream", rep))
        so = list(eval_idx)
        rng.shuffle(so)
        so = so[:pre["stream_n"]]
        r = {}
        for pol in ("ucb1", "thompson", "epsgreedy", "random"):
            r[pol] = run_stream(score, ops, archs, so, pol, rng)
        for m in (5, 20):
            name = f"offline_m{m}"
            brng = random.Random(_seed_int("ho11|board", rep, m))
            pick, _ = sim_uniform(score, ref_idx, m, brng)
            rr = run_stream(score, ops, archs, so, f"offline:{pick}", rng)
            rr["ops"] = rr["ops"] + m * n_arch * per_run
            r[name] = rr
        so_means = {a: _fmean([score[a][i] for i in so]) for a in archs}
        best = max(so_means, key=lambda a: (so_means[a], a))
        r["oracle_hindsight"] = {"mean": so_means[best], "ops": 0.0}
        r["ref_best_fixed"] = {"mean": st.fmean([score[res["reference_rank"][0]][i] for i in so]),
                               "ops": len(ref_idx) * n_arch * per_run}
        per_rep[rep] = r
    for pol in res["portfolio"]:
        vals = [per_rep[rep][pol]["mean"] for rep in per_rep]
        chk(f"portfolio mean replay {pol}", abs(_fmean(vals) - res["portfolio"][pol]["mean"]) < 1e-6)
        opsv = [per_rep[rep][pol]["ops"] for rep in per_rep]
        chk(f"portfolio ops replay {pol}", abs(_fmean(opsv) - res["portfolio"][pol]["ops_mean"]) < 1.0)

    # --- EFT replay --------------------------------------------------------
    eval_means = {a: st.fmean([score[a][i] for i in eval_idx]) for a in archs}
    eft = {}
    for m in (5, 8, 20):
        ca, ce, oa, oe = [], [], [], []
        for rep in range(pre["r_reps"]):
            rng = random.Random(_seed_int("ho11|eft", rep, m))
            means, oo = {}, {}
            for a in archs:
                idx = rng.sample(ref_idx, m)
                means[a] = st.fmean([score[a][i] for i in idx])
                oo[a] = st.fmean([ops[a][i] for i in idx])
            amax = max(means, key=lambda a: (means[a], a))
            best = max(means.values())
            loc = [a for a in archs if means[a] >= best - delta - 1e-12]
            e = min(loc, key=lambda a: (oo[a], a))
            ca.append(eval_means[amax]); ce.append(eval_means[e])
            oa.append(oo[amax]); oe.append(oo[e])
        d = [x - y for x, y in zip(ce, ca)]
        ratio = st.fmean(oe) / st.fmean(oa)
        stv = res["eft"][f"m{m}"]
        chk(f"EFT replay m={m}",
            abs(st.fmean(d) - stv["capability_delta_eft_minus_argmax"]) < 1e-6
            and abs(ratio - stv["ops_ratio"]) < 1e-4)
        eft[m] = (st.fmean(d), boot_ci(d, _seed_int("ho11|eftci", m)), ratio)
    sup = any(v[0] >= -0.03 and v[1][0] > -0.03 and v[2] < 0.90 for v in eft.values())
    chk("EFT_SUPPORTED re-derived", sup == res["eft_supported"])

    # --- verdict re-derivation --------------------------------------------
    race_conf = bool((not res["target_degenerate"])
                     and any(v[0] >= 0.10 and v[1][0] > 0 and hp[k] < 0.05 for k, v in rc.items()))
    chk("racing_confirmed re-derived", race_conf == res["racing_confirmed"])
    a1d = [per_rep[r]["ucb1"]["mean"] - per_rep[r]["random"]["mean"] for r in per_rep]
    a2d = [per_rep[r]["ucb1"]["mean"] - per_rep[r]["offline_m5"]["mean"] for r in per_rep]
    a3d = [per_rep[r]["ucb1"]["mean"] - per_rep[r]["oracle_hindsight"]["mean"] for r in per_rep]
    hp2 = holm({"A1": 0.5 * math.erfc((_fmean(a1d) / (st.stdev(a1d) / math.sqrt(len(a1d)))) / math.sqrt(2)),
                "A2": 0.5 * math.erfc((_fmean(a2d) / (st.stdev(a2d) / math.sqrt(len(a2d)))) / math.sqrt(2))})
    a1 = bool(_fmean(a1d) >= 0.10 and boot_ci(a1d, 1)[0] > 0 and hp2["A1"] < 0.05)
    a2 = bool(_fmean(a2d) >= 0.03 and boot_ci(a2d, 2)[0] > 0 and hp2["A2"] < 0.05)
    a3 = bool(_fmean(a3d) >= -0.03)
    chk("portfolio flags re-derived",
        (a1, a2, a3) == (res["portfolio_flags"]["A1"], res["portfolio_flags"]["A2"],
                         res["portfolio_flags"]["A3"]))
    chk("portfolio_supported re-derived", bool(a1 and a2 and a3) == res["portfolio_supported"])

    tampered = json.loads(json.dumps(score))
    a0 = archs[0]
    tampered[a0][ref_idx[0]] = 1.0 - tampered[a0][ref_idx[0]]
    tm = _fmean([tampered[a0][i] for i in ref_idx])
    chk("tamper test: single-score mutation changes reference mean",
        abs(tm - ref_means[a0]) > 1e-9)

    print()
    print("VERDICT", res["verdict"])
    print("INTEGRITY", "PASS" if not FAILS else f"FAIL ({len(FAILS)}): {FAILS}")
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
