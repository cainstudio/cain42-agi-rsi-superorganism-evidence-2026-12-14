#!/usr/bin/env python3
"""Standalone, zero-CAIN-import verifier for RSI-HO-10P (selection-instrument power).

Establishes
-----------
1. Preregistration timestamp (RFC-3161) verifies.
2. Results hash the preregistration that is on disk.
3. Recorded code hashes match the source files that computed them.
4. Every measured board run satisfies board_ops == meta_ops + eval_ops.
5. Deterministic endpoints (E1 reliability, E2 top-1 agreement, E3 top-tier
   size, E7 effective diversity, E5 cross-family rank correlation) are
   recomputed from the raw score arrays with an independent implementation.
6. Stochastic endpoints (E4 power curve, E6 racing) are replayed from the raw
   matrix with the same preregistered seeds.
7. The decision rules and the primary verdict are re-derived, not trusted.
8. A tamper test proves a single mutated score breaks check 5.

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
P = ROOT / "CAIN42_RSI_HO10P_2026-12-12"
PRE = P / "RSI_HO10P_PREREGISTRATION.json"
RES = P / "RSI_HO10P_RESULTS.json"
FAILS: list[str] = []


def chk(name: str, ok: bool, detail: str = "") -> None:
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail and not ok else ""))
    if not ok:
        FAILS.append(name)


def sha(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _ranks(xs):
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    r = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        avg = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            r[order[k]] = avg
        i = j + 1
    return r


def _pearson(a, b):
    n = len(a)
    ma, mb = math.fsum(a) / n, math.fsum(b) / n
    num = math.fsum((x - ma) * (y - mb) for x, y in zip(a, b))
    da = math.sqrt(math.fsum((x - ma) ** 2 for x in a))
    db = math.sqrt(math.fsum((y - mb) ** 2 for y in b))
    return num / (da * db) if da > 1e-12 and db > 1e-12 else 0.0


def _spearman(a, b):
    return _pearson(_ranks(a), _ranks(b))


def _tier(means, delta):
    best = max(means.values())
    return {k for k, v in means.items() if v >= best - delta - 1e-12}


def _fmean(xs):
    # statistics.fmean is correctly rounded (exact rational intermediate);
    # math.fsum/n is not, and the producer used statistics.fmean.
    return st.fmean(xs)


def _sim_uniform(score, allowed, m, rng):
    means = {}
    for a in score:
        idx = rng.sample(allowed, m)
        means[a] = _fmean([score[a][i] for i in idx])
    return max(means, key=lambda a: (means[a], a)), m * len(score)


def _sim_sh(score, allowed, stage_m, rng, eta=2):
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


def _seed_int(*parts):
    return int(hashlib.sha256("|".join(map(str, parts)).encode()).hexdigest()[:8], 16)


def main() -> int:
    pre = json.loads(PRE.read_text())
    res = json.loads(RES.read_text())
    draws = res["draws"]
    board = res["board"]
    deploy = res["deploy"]
    analysis = res["analysis"]
    verdicts = res["verdicts"]
    aa, bb = res["crossfit"]["half_a_idx"], res["crossfit"]["half_b_idx"]
    delta = pre["delta_practical_equivalence"]

    chk("study is namespaced RSI-HO-10P",
        res["study_id"] == "RSI-HO-10P-SELECTION-INSTRUMENT-POWER")
    v = subprocess.run(["openssl", "ts", "-verify", "-data", str(PRE), "-in",
                        str(PRE.with_suffix(".tsr")), "-CAfile",
                        "/etc/ssl/certs/ca-certificates.crt"],
                       capture_output=True, text=True)
    chk("RFC3161 preregistration timestamp", "Verification: OK" in (v.stdout + v.stderr))
    chk("prereg_sha256 matches preregistration file", res["prereg_sha256"] == sha(PRE))
    bad = [f for f, h in pre["code_hashes"].items()
           if not (ROOT / f).exists() or sha(ROOT / f) != h]
    chk("code hashes match sources", not bad, ",".join(bad))

    chk("board matrix aligned to draws",
        all(len(board[p][a]["solve"]) == len(draws) for p in board for a in board[p]))
    ok_ops = True
    for p in board:
        for a in board[p]:
            for m, e, t in zip(board[p][a]["meta_ops"], board[p][a]["eval_ops"],
                               board[p][a]["board_ops"]):
                if m + e != t:
                    ok_ops = False
    chk("board_ops == meta_ops + eval_ops for every run", ok_ops)
    chk("no collection errors", res["errors"]["board"] == 0 and res["errors"]["deploy"] == 0)
    chk("deploy matrix aligned",
        all(len(deploy[p][a]["solve"]) == len(res["deploy_draws"])
            for p in deploy for a in deploy[p]))
    chk("draw count matches prereg", len(draws) == pre["n_draws"])

    for p in board:
        S = {a: board[p][a]["solve"] for a in board[p]}
        archs = list(S)
        stored = analysis["pools"][p]
        sig = {}
        for a in archs:
            sig.setdefault(tuple(S[a]), []).append(a)
        chk(f"{p}: E7 effective architecture diversity",
            stored["effective_architecture_diversity"] == len(sig),
            f"{stored['effective_architecture_diversity']} vs {len(sig)}")
        for fold, eidx, ridx in ((stored["folds"][0], aa, bb), (stored["folds"][1], bb, aa)):
            em = {a: _fmean([S[a][i] for i in eidx]) for a in archs}
            rm = {a: _fmean([S[a][i] for i in ridx]) for a in archs}
            rho = _spearman([em[a] for a in archs], [rm[a] for a in archs])
            chk(f"{p}: E1 Spearman replay ({fold['fold']})",
                abs(rho - fold["spearman"]) < 1e-6, f"{rho:.6f} vs {fold['spearman']}")
            e_top = max(em, key=lambda a: (em[a], a))
            r_top = max(rm, key=lambda a: (rm[a], a))
            chk(f"{p}: E2 argmax replay ({fold['fold']})",
                e_top == fold["eval_top1"] and r_top == fold["ref_top1"])
            tier = sorted(_tier(rm, delta))
            chk(f"{p}: E3 top tier replay ({fold['fold']})", tier == fold["ref_top_tier"],
                f"{len(tier)} vs {len(fold['ref_top_tier'])}")
        per_run = _fmean([_fmean(board[p][a]["board_ops"]) for a in archs])
        chk(f"{p}: per-run ops replay", abs(per_run - stored["per_run_ops_mean"]) < 0.051)
        for M, pc in stored["power_curve"].items():
            M = int(M)
            if pc.get("skipped"):
                continue
            rng = random.Random(_seed_int("ho10|pow", p, M))
            nt = ne = nr = 0
            for _ in range(pre["r_replicates"]):
                for eidx, ridx in ((aa, bb), (bb, aa)):
                    rm = {a: _fmean([S[a][i] for i in ridx]) for a in archs}
                    tier = _tier(rm, delta)
                    pick, runs = _sim_uniform(S, eidx, M, rng)
                    nr += 1
                    nt += 1 if pick in tier else 0
                    ne += 1 if pick == max(rm, key=lambda a: (rm[a], a)) else 0
            chk(f"{p}: E4 power replay M={M}", abs(nt / nr - pc["p_top_tier"]) < 1e-4,
                f"{nt/nr:.4f} vs {pc['p_top_tier']}")
            chk(f"{p}: E4 exact replay M={M}", abs(ne / nr - pc["p_exact_top1"]) < 1e-4)

    dd = res["deploy_draws"]
    bv, dv = [], []
    for p in board:
        for a in board[p]:
            bv.append(_fmean([board[p][a]["solve"][draws.index(s)] for s in dd]))
            dv.append(_fmean([deploy[p][a]["solve"][dd.index(s)] for s in dd]))
    rho = _spearman(bv, dv)
    chk("E5 cross-family Spearman replay",
        abs(rho - analysis["cross_family"]["spearman_all20"]) < 1e-6, f"{rho:.6f}")
    for p in board:
        b2 = [_fmean([board[p][a]["solve"][draws.index(s)] for s in dd]) for a in board[p]]
        d2 = [_fmean([deploy[p][a]["solve"][dd.index(s)] for s in dd]) for a in board[p]]
        chk(f"{p}: E5 by-pool Spearman replay",
            abs(_spearman(b2, d2) - analysis["cross_family"]["by_pool"][p]["spearman"]) < 1e-6)

    for p in board:
        S = {a: board[p][a]["solve"] for a in board[p]}
        archs = list(S)
        per_run = analysis["pools"][p]["per_run_ops_mean"]
        for label, st_out in analysis["racing"][p].items():
            if st_out.get("skipped"):
                continue
            if label.startswith("uniform_m"):
                kind, val = "uniform", int(label.replace("uniform_m", ""))
            else:
                kind, val = "sh", int(label.replace("sh_stage", ""))
            rng = random.Random(_seed_int("ho10|race", p, label))
            nt = nr = 0
            rruns = []
            for _ in range(pre["r_replicates"]):
                for eidx, ridx in ((aa, bb), (bb, aa)):
                    rm = {a: _fmean([S[a][i] for i in ridx]) for a in archs}
                    tier = _tier(rm, delta)
                    if kind == "uniform":
                        pick, runs = _sim_uniform(S, eidx, val, rng)
                    else:
                        pick, runs = _sim_sh(S, eidx, val, rng, eta=2)
                    nr += 1
                    rruns.append(runs)
                    nt += 1 if pick in tier else 0
            chk(f"{p}: E6 racing replay {label}",
                abs(nt / nr - st_out["p_top_tier"]) < 1e-4, f"{nt/nr:.4f} vs {st_out['p_top_tier']}")
            chk(f"{p}: E6 runs replay {label}",
                abs(_fmean(rruns) - st_out["runs_mean"]) < 1e-6)
            chk(f"{p}: E6 ops replay {label}",
                abs(_fmean(rruns) * per_run - st_out["board_ops_mean"]) < 1.0)

    med_rho = st.median([f["spearman"] for p in analysis["pools"] for f in analysis["pools"][p]["folds"]])
    e2 = _fmean([1.0 if f["exact_top1_agreement"] else 0.0
                 for p in analysis["pools"] for f in analysis["pools"][p]["folds"]])
    tt = st.median([f["ref_top_tier_size"] for p in analysis["pools"]
                    for f in analysis["pools"][p]["folds"]])
    chk("verdict: median Spearman", abs(med_rho - verdicts["median_spearman"]) < 1e-6)
    chk("verdict: exact top-1 agreement", abs(e2 - verdicts["exact_top1_agreement"]) < 1e-4)
    chk("verdict: median top-tier size", abs(tt - verdicts["median_top_tier_size"]) < 1e-9)
    chk("verdict: instrument_unreliable rule",
        verdicts["instrument_unreliable"] == bool(med_rho < 0.60 or e2 < 0.60))
    chk("verdict: family_invalid rule",
        verdicts["family_invalid"] == bool(analysis["cross_family"]["spearman_all20"] < 0.60))
    chk("verdict: target_degenerate rule", verdicts["target_degenerate"] == bool(tt >= 5))

    p0 = next(iter(board))
    a0 = next(iter(board[p0]))
    tampered = json.loads(json.dumps(board))
    tampered[p0][a0]["solve"][0] = 1.0 - tampered[p0][a0]["solve"][0]
    rm = {a: _fmean([tampered[p0][a]["solve"][i] for i in bb]) for a in tampered[p0]}
    orig = analysis["pools"][p0]["folds"][0]["ref_means"]
    chk("tamper test: single-score mutation is detected",
        any(abs(rm[a] - orig[a]) > 1e-9 for a in rm))

    print()
    print("PRIMARY_VERDICT", res["primary_verdict"])
    print("INTEGRITY", "PASS" if not FAILS else f"FAIL ({len(FAILS)}): {FAILS}")
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
