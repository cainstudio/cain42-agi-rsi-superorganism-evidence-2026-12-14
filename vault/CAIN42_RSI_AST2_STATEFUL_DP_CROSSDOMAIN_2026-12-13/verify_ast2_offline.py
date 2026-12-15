#!/usr/bin/env python3
"""Zero-CAIN Standalone Offline Verifier for RSI-AST-2.

Imports ONLY Python standard library (asserts zero `cain` imports).
Independently:
  1. Verifies preregistration integrity, deterministic drand seed derivation,
     disjointness from dev_seeds, and RFC-3161 timestamp (.tsr).
  2. Replays EVERY accepted Scan2 & DPFold AST in AST2_ROWS.json across all 3 data types
     (1D sequences, Weighted DAGs, 2D Integer Grids) on BOTH `visible` and `hidden_eval`
     using a clean-room interpreter.
  3. Audits the f=0 coincident control for zero overlap with visible inputs and probe lengths.
  4. Recomputes all family x arm aggregates, 8 primary exact paired tests + Holm-Bonferroni,
     LIS rescue rate, H1..H8 flags, and verdict from raw rows.
  5. Re-verifies every SHA-256 governance receipt hash chain.
  6. When sealed, verifies SHA256SUMS.txt, RFC-6962 Merkle root, and Ed25519 signature.
  7. Supports `--tamper-test` confirming 6/6 adversarial tamper mutations are caught.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import pathlib
import shutil
import statistics as st
import subprocess
import sys
import tempfile
from typing import Any


# =============================================================================
# Clean-Room Scan2 & Topological DPFold Interpreter (Zero CAIN Imports)
# =============================================================================

def _seq_tx(op: str, xs: list[int]) -> list[int]:
    if op == "id": return xs
    if op == "diff": return [xs[i + 1] - xs[i] for i in range(len(xs) - 1)]
    if op == "abs": return [abs(v) for v in xs]
    if op == "neg": return [-v for v in xs]
    if op == "sq": return [v * v for v in xs]
    if op == "rev": return list(reversed(xs))
    if op == "psum":
        out, s = [], 0
        for v in xs:
            s += v; out.append(s)
        return out
    if "_" in op:
        a, b = op.split("_", 1)
        return _seq_tx(a, _seq_tx(b, xs))
    raise ValueError(op)


def _pred1(op: str, x: int) -> bool:
    return {
        "gt0": x > 0, "lt0": x < 0, "ge0": x >= 0, "le0": x <= 0,
        "eq0": x == 0, "neq0": x != 0, "even": (x % 2) == 0, "odd": (x % 2) != 0,
        "abs_gt2": abs(x) > 2, "abs_le2": abs(x) <= 2,
    }[op]


def _cmp2(op: str, a: int, b: int) -> bool:
    return {"gt": a > b, "lt": a < b, "ge": a >= b, "le": a <= b, "eq": a == b, "neq": a != b}[op]


def _edge_pred(op: str, u: int, v: int) -> bool:
    return {
        "true": True, "lt": u < v, "gt": u > v, "le": u <= v, "ge": u >= v,
        "eq": u == v, "neq": u != v, "opp_sign": u * v < 0, "same_sign": u * v > 0,
        "absdiff_le2": abs(v - u) <= 2, "absdiff_ge3": abs(v - u) >= 3, "sum_gt0": (u + v) > 0,
    }[op]


def _to_dag(inp: Any, tx: str) -> tuple[list[int], list[list[int]]]:
    if isinstance(inp, dict):
        k = inp["kind"]
        if k == "dag":
            if tx != "id": raise ValueError(tx)
            return list(inp["vals"]), [list(p) for p in inp["preds"]]
        if k == "grid":
            if tx != "id": raise ValueError(tx)
            rows = inp["rows"]
            rn, cn = len(rows), len(rows[0]) if rows else 0
            vals, preds = [], []
            for r in range(rn):
                for c in range(cn):
                    vals.append(rows[r][c])
                    pr = []
                    if r > 0: pr.append((r - 1) * cn + c)
                    if c > 0: pr.append(r * cn + (c - 1))
                    preds.append(pr)
            return vals, preds
        raise ValueError(k)
    seq = _seq_tx(tx, list(inp))
    return seq, [list(range(i)) for i in range(len(seq))]


def eval_ast_clean(ast: list[Any], inp: Any) -> int:
    tag = ast[0]
    if tag == "scan2":
        _, init_s, s0_op, s1_op, fin, tx = ast
        seq = _seq_tx(tx, list(inp))
        if not seq: return 0
        if init_s == "zero_zero": s0, s1, it = 0, 0, seq
        elif init_s == "first_zero": s0, s1, it = seq[0], 0, seq[1:]
        elif init_s == "first_one": s0, s1, it = seq[0], 1, seq[1:]
        else: raise ValueError(init_s)
        for x in it:
            s0_old = s0
            t0 = s0_op[0]
            if t0 == "s0_add": s0 = s0 + x
            elif t0 == "s0_clamp_add": s0 = max(0, s0 + x) if s0_op[1] == "max" else min(0, s0 + x)
            elif t0 == "s0_agg_x": s0 = max(s0, x) if s0_op[1] == "max" else min(s0, x)
            elif t0 == "s0_reset_inc": s0 = (s0 + 1) if _pred1(s0_op[1], x) else 0
            else: raise ValueError(t0)
            t1 = s1_op[0]
            if t1 == "s1_agg_s0": s1 = max(s1, s0) if s1_op[1] == "max" else min(s1, s0)
            elif t1 == "s1_agg_diff":
                d = (x - s0) if s1_op[2] == "x_minus_s0" else (s0 - x)
                s1 = max(s1, d) if s1_op[1] == "max" else min(s1, d)
            elif t1 == "s1_cnt_cmp":
                if _cmp2(s1_op[1], x, s0_old): s1 += 1
            else: raise ValueError(t1)
        return s1 if fin == "s1" else s0
    if tag == "dp_fold":
        _, base, ep, comb, agg, ro, tx = ast
        vals, preds = _to_dag(inp, tx)
        if not vals: return 0
        dp: list[int] = []
        for i, vi in enumerate(vals):
            b = 1 if base == "const1" else vi
            cands = []
            for j in preds[i]:
                if _edge_pred(ep, vals[j], vi):
                    cands.append(dp[j] + 1 if comb == "dp_plus1" else (dp[j] + vi if comb == "dp_plus_v" else dp[j]))
            if not cands: dp.append(b)
            elif agg == "max_or_base": dp.append(max(b, max(cands)))
            elif agg == "min_or_base": dp.append(min(b, min(cands)))
            elif agg == "max_ext": dp.append(max(cands))
            elif agg == "min_ext": dp.append(min(cands))
            elif agg == "sum_plus_base": dp.append(b + sum(cands))
            else: raise ValueError(agg)
        return max(dp) if ro == "max" else (min(dp) if ro == "min" else (sum(dp) if ro == "sum" else dp[-1]))
    raise ValueError(tag)


# =============================================================================
# Clean-Room Crypto & Stats
# =============================================================================

def sha256_file(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def merkle_root(hexes: list[str]) -> str:
    level = [hashlib.sha256(b"\x00" + bytes.fromhex(h)).digest() for h in hexes]
    while len(level) > 1:
        nxt = []
        for i in range(0, len(level), 2):
            nxt.append(hashlib.sha256(b"\x01" + level[i] + level[i + 1]).digest() if i + 1 < len(level) else level[i])
        level = nxt
    return level[0].hex() if level else hashlib.sha256(b"").hexdigest()


def exact_sign_p(w: int, l: int) -> float:
    n = w + l
    if n == 0: return 1.0
    k = min(w, l)
    return min(1.0, 2.0 * sum(math.comb(n, i) * (0.5 ** n) for i in range(k + 1)))


def holm(pvals: list[float]) -> list[float]:
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i])
    out, run = [0.0] * m, 0.0
    for r, idx in enumerate(order):
        run = max(run, min(1.0, pvals[idx] * (m - r)))
        out[idx] = run
    return out


def derive_seeds(beacon_hex: str, n: int, forbidden: set[int]) -> list[int]:
    seeds, ctr = [], 0
    while len(seeds) < n:
        h = hashlib.sha256(f"RSI-AST-2|held_seed|{beacon_hex}|{ctr}".encode()).hexdigest()
        val = 200000 + (int(h[:8], 16) % 799999)
        ctr += 1
        if val not in forbidden and val not in seeds:
            seeds.append(val)
    return seeds


# =============================================================================
# Verification Pipeline
# =============================================================================

def verify_bundle(study_dir: pathlib.Path, check_seal: bool = True) -> tuple[bool, list[str], dict[str, Any]]:
    assert not any(m == "cain" or m.startswith("cain.") for m in sys.modules), "ZERO_CAIN_VIOLATED"
    errors: list[str] = []
    checks: dict[str, Any] = {}

    prereg = json.loads((study_dir / "AST2_PREREGISTRATION.json").read_text())
    results = json.loads((study_dir / "AST2_RESULTS.json").read_text())
    rows = json.loads((study_dir / "AST2_ROWS.json").read_text())
    tasks = json.loads((study_dir / "AST2_TASKS.json").read_text())
    gov = json.loads((study_dir / "AST2_GOVERNANCE_RECEIPTS.json").read_text())

    # 1. Preregistration + drand seed derivation + RFC-3161
    pre_sha = sha256_file(study_dir / "AST2_PREREGISTRATION.json")
    if results.get("prereg_sha256") != pre_sha:
        errors.append("prereg_sha256 mismatch in AST2_RESULTS.json")
    exp_seeds = derive_seeds(prereg["drand_beacon"]["randomness"], prereg["n_held_seeds"], set(prereg["dev_seeds"]))
    if prereg["held_seeds"] != exp_seeds or (set(prereg["held_seeds"]) & set(prereg["dev_seeds"])):
        errors.append("held_seeds derivation or dev overlap failure")
    checks["seeds_verified"] = len(exp_seeds)

    tsr_p = study_dir / "AST2_PREREGISTRATION.tsr"
    if tsr_p.exists():
        v = subprocess.run(
            ["openssl", "ts", "-verify", "-data", str(study_dir / "AST2_PREREGISTRATION.json"),
             "-in", str(tsr_p), "-CAfile", "/etc/ssl/certs/ca-certificates.crt"],
            capture_output=True, text=True,
        )
        tsr_ok = "Verification: OK" in (v.stdout + v.stderr)
        checks["rfc3161_verified"] = tsr_ok
        if not tsr_ok:
            errors.append("RFC-3161 timestamp verification failed")

    # 2. Audit leakage-free f=0 coincident control lengths
    coinc_audited = 0
    for tk, t in tasks.items():
        if t.get("family") == "F6_COINCIDENT_F0":
            coinc_audited += 1
            if any(len(x) > 10 for x, _ in t["visible"]):
                errors.append(f"coincident control {tk} visible length > 10")
            if any(len(x) <= 10 for x, _ in t["hidden_eval"]):
                errors.append(f"coincident control {tk} hidden length <= 10")
    checks["coincident_controls_audited"] = coinc_audited

    # 3. Full independent AST replay across ALL 3 domains (seq, dag, grid)
    replayed_progs = 0
    for idx, r in enumerate(rows):
        t = tasks.get(r["task_key"])
        if t is None:
            errors.append(f"row {idx}: missing task {r['task_key']}")
            continue
        if r["ops"] < 0:
            errors.append(f"row {idx}: negative ops")
        ast = r["ast"]
        if ast is None:
            if r["solved"] or r["false_positive"]:
                errors.append(f"row {idx}: None AST marked solved/fp")
            continue
        replayed_progs += 1
        if r["ops"] == 0:
            errors.append(f"row {idx}: accepted AST with 0 ops")
        if not all(eval_ast_clean(ast, x) == y for x, y in t["visible"]):
            errors.append(f"row {idx} ({r['task_id']}/{r['arm']}): accepted AST fails visible replay")
        hid_ok = all(eval_ast_clean(ast, x) == y for x, y in t["hidden_eval"])
        if r["solved"] != hid_ok or r["false_positive"] != (not hid_ok):
            errors.append(f"row {idx} ({r['task_id']}/{r['arm']}): hidden replay mismatch")
    checks["replayed_rows"] = len(rows)
    checks["replayed_programs"] = replayed_progs

    # 4. Recompute aggregates, Holm-Bonferroni contrasts, flags, and verdict
    re_sum: dict[str, dict[str, Any]] = {}
    for fam in sorted({r["family"] for r in rows}):
        re_sum[fam] = {}
        for arm in sorted({r["arm"] for r in rows if r["family"] == fam}):
            sub = [r for r in rows if r["family"] == fam and r["arm"] == arm]
            n = len(sub); s = sum(1 for r in sub if r["solved"]); fp = sum(1 for r in sub if r["false_positive"])
            tot = sum(r["ops"] for r in sub); m_ops = round(st.mean(r["ops"] for r in sub), 2)
            re_sum[fam][arm] = {
                "n": n, "solved": s, "solve_rate": round(s / n, 6), "false_positives": fp,
                "fp_rate": round(fp / n, 6), "mean_ops": m_ops, "total_ops": tot,
                "mean_queries": round(st.mean(r["queries"] for r in sub), 4),
                "solves_per_10k_ops": round((s / max(1, tot)) * 10000.0, 4),
            }
            rec = results["summary"][fam][arm]
            for fld in ("n", "solved", "false_positives", "total_ops"):
                if rec[fld] != re_sum[fam][arm][fld]:
                    errors.append(f"agg mismatch {fam}/{arm}/{fld}")

    def p_bin(fam: str, a: str, b: str) -> float:
        ra = {(r["seed"], r["task_id"]): r["solved"] for r in rows if r["family"] == fam and r["arm"] == a}
        rb = {(r["seed"], r["task_id"]): r["solved"] for r in rows if r["family"] == fam and r["arm"] == b}
        ks = set(ra) & set(rb)
        return exact_sign_p(sum(1 for k in ks if ra[k] and not rb[k]), sum(1 for k in ks if rb[k] and not ra[k]))

    def p_ops(fam: str, a: str, b: str) -> float:
        ra = {(r["seed"], r["task_id"]): r["ops"] for r in rows if r["family"] == fam and r["arm"] == a}
        rb = {(r["seed"], r["task_id"]): r["ops"] for r in rows if r["family"] == fam and r["arm"] == b}
        ks = set(ra) & set(rb)
        return exact_sign_p(sum(1 for k in ks if ra[k] < rb[k]), sum(1 for k in ks if ra[k] > rb[k]))

    raw_ps = [
        p_bin("F1_1D_TRANSFER", "LGG_OWN", "CONCRETE"),
        p_ops("F1_1D_TRANSFER", "LGG_OWN", "COLD_G0"),
        p_bin("F2_DAG_XFER", "LGG_D_ZS", "CONCRETE"),
        p_bin("F3_GRID_XFER", "LGG_D_ZS", "CONCRETE"),
        p_bin("F4_GEN2_COMP", "G2_REC_TRIG", "G2_NONREC_1X"),
        p_ops("F4_GEN2_COMP", "G2_REC", "G2_UNP"),
        p_bin("F5_ALIASING", "TRIG_SCH_OOD", "NAIVE"),
        p_ops("F5_ALIASING", "TRIG_SCH_OOD", "FULL_CLD_OOD"),
    ]
    ph = holm(raw_ps)
    c_keys = [
        "C1_F1_LGG_vs_CONCRETE_solve", "C2_F1_LGG_vs_COLD_ops",
        "C3_F2_DAG_LGG_vs_CONCRETE_solve", "C4_F3_GRID_LGG_vs_CONCRETE_solve",
        "C5_F4_G2_TRIG_vs_NONREC_1X_solve", "C6_F4_G2_REC_vs_UNP_ops",
        "C7_F5_TRIG_vs_NAIVE_solve", "C8_F5_TRIG_vs_FULL_COLD_ops",
    ]
    for ck, pv in zip(c_keys, ph):
        if abs(results["contrasts"][ck]["p_holm"] - pv) > 1e-12:
            errors.append(f"p_holm mismatch on {ck}")

    # 5. Governance receipt hash chains
    n_gov, gov_ok = 0, True
    for gkey, recs in gov.items():
        prev = "0" * 64
        for rec in recs:
            n_gov += 1
            body = {k: v for k, v in rec.items() if k != "receipt_hash"}
            if body.get("prev_hash") != prev:
                gov_ok = False; errors.append(f"gov prev_hash break in {gkey}")
            exp = hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
            if exp != rec.get("receipt_hash"):
                gov_ok = False; errors.append(f"gov receipt hash mismatch in {gkey}")
            prev = exp
    checks["governance_receipts_verified"] = n_gov

    # Recompute flags & verdict
    lis_rows = [r for r in rows if r["family"] == "F1_1D_TRANSFER" and r["arm"] == "LGG_OWN" and r["task_id"] == "f1D_lis_subseq_dp"]
    lis_rate = sum(1 for r in lis_rows if r["solved"]) / max(1, len(lis_rows))
    f1_o, f1_c, f1_g0, f1_u, f1_x = (re_sum["F1_1D_TRANSFER"][k] for k in ("LGG_OWN", "CONCRETE", "COLD_G0", "LGG_UNP", "LGG_CROSS"))
    f2_l, f2_c, f2_x, f2_r, f2_g0 = (re_sum["F2_DAG_XFER"][k] for k in ("LGG_D_ZS", "CONCRETE", "LGG_CROSS_S", "RANDOM_DP", "COLD_DAG"))
    f3_l, f3_fb, f3_c, f3_x, f3_r, f3_g0 = (re_sum["F3_GRID_XFER"][k] for k in ("LGG_D_ZS", "LGG_D_ZS+FB", "CONCRETE", "LGG_CROSS_S", "RANDOM_DP", "COLD_GRID"))
    f4_rec, f4_trg, f4_unp, f4_crs, f4_n5 = (re_sum["F4_GEN2_COMP"][k] for k in ("G2_REC", "G2_REC_TRIG", "G2_UNP", "G2_CROSS", "G2_NONREC_5X"))
    f5_nv, f5_tg, f5_fc = (re_sum["F5_ALIASING"][k] for k in ("NAIVE", "TRIG_SCH_OOD", "FULL_CLD_OOD"))
    f6_oog, f6_coinc = re_sum["F6_NEG_CTRL"]["FULL_SYSTEM"], re_sum["F6_COINCIDENT_F0"]["TRIG_SCH_OOD"]

    re_flags = {
        "H1": bool(f1_o["solve_rate"] >= 0.90 and lis_rate >= 0.90 and f1_c["solve_rate"] <= 0.05 and ph[0] < 0.001 and f1_o["mean_ops"] <= 0.25 * f1_g0["mean_ops"] and ph[1] < 0.001 and f1_o["mean_ops"] < 0.50 * f1_u["mean_ops"] and f1_x["solve_rate"] <= 0.05),
        "H2": bool(f2_l["solve_rate"] >= 0.85 and f2_l["mean_ops"] <= 0.25 * f2_g0["mean_ops"] and f2_c["solve_rate"] <= 0.05 and f2_x["solve_rate"] <= 0.05 and f2_r["solve_rate"] <= 0.15 and ph[2] < 0.001),
        "H3": bool(f3_l["solve_rate"] >= 0.60 and f3_c["solve_rate"] <= 0.05 and f3_x["solve_rate"] <= 0.05 and f3_r["solve_rate"] <= 0.15 and ph[3] < 0.001 and f3_fb["solve_rate"] >= 0.95 and f3_fb["mean_ops"] <= 0.60 * f3_g0["mean_ops"]),
        "H4": bool(f4_trg["solve_rate"] >= 0.90 and ph[4] < 0.001 and p_bin("F4_GEN2_COMP", "G2_REC_TRIG", "G2_RAND") < 0.001 and f4_crs["solve_rate"] <= 0.05 and (f4_trg["solve_rate"] - f4_n5["solve_rate"]) >= 0.15 and f4_trg["solves_per_10k_ops"] >= 8.0 * f4_n5["solves_per_10k_ops"]),
        "H5": bool(f4_rec["mean_ops"] <= 0.65 * f4_unp["mean_ops"] and ph[5] < 0.001 and f4_rec["solve_rate"] >= f4_unp["solve_rate"]),
        "H6": bool(f4_trg["fp_rate"] <= 0.02 and f4_trg["mean_ops"] <= 1.35 * f4_rec["mean_ops"] and f4_trg["mean_queries"] <= 0.75),
        "H7": bool(f5_tg["solve_rate"] >= 0.95 and f5_tg["fp_rate"] <= 0.03 and f5_nv["fp_rate"] >= 0.80 and ph[6] < 0.001 and f5_tg["mean_ops"] <= 0.40 * f5_fc["mean_ops"] and ph[7] < 0.001 and f5_tg["mean_queries"] <= 3.0),
        "H8": bool(f6_oog["false_positives"] == 0 and f6_oog["solved"] == 0 and f6_coinc["solved"] == 0 and f6_coinc["false_positives"] == f6_coinc["n"] and gov_ok),
    }
    if re_flags != results["flags"]:
        errors.append(f"flags mismatch: {re_flags} != {results['flags']}")
    re_verdict = (
        "STATEFUL_DP_LGG_CROSS_DOMAIN_SUPPORTED" if all(re_flags.values())
        else ("PARTIAL_SUPPORT" if all(re_flags[k] for k in ("H1", "H2", "H3", "H4", "H5", "H8")) else "NOT_SUPPORTED")
    )
    if re_verdict != results["verdict"]:
        errors.append(f"verdict mismatch: {re_verdict} != {results['verdict']}")
    checks["recomputed_verdict"] = re_verdict
    checks["recomputed_flags"] = re_flags

    # 6. Cryptographic seal verification
    manifest_p = study_dir / "MERKLE_MANIFEST.json"
    if check_seal and manifest_p.exists():
        manifest = json.loads(manifest_p.read_text())
        hexes = []
        for entry in manifest["files"]:
            fp = study_dir / entry["path"]
            if not fp.is_file():
                errors.append(f"missing sealed file: {entry['path']}")
                continue
            h = sha256_file(fp)
            if h != entry["sha256"]:
                errors.append(f"hash mismatch: {entry['path']}")
            hexes.append(h)
        mroot = merkle_root(hexes)
        checks["merkle_root_verified"] = (mroot == manifest["merkle_root"])
        if not checks["merkle_root_verified"]:
            errors.append("merkle_root mismatch")
        sig_p, pub_p = study_dir / "MERKLE_MANIFEST.json.sig", study_dir / "SIGNING_PUBLIC_KEY.pem"
        if sig_p.exists() and pub_p.exists():
            v = subprocess.run(
                ["openssl", "pkeyutl", "-verify", "-pubin", "-inkey", str(pub_p),
                 "-rawin", "-in", str(manifest_p), "-sigfile", str(sig_p)],
                capture_output=True, text=True,
            )
            checks["ed25519_sig_verified"] = (v.returncode == 0)
            if v.returncode != 0:
                errors.append("Ed25519 signature verification failed")

    return (len(errors) == 0), errors, checks


def run_tamper_tests(study_dir: pathlib.Path) -> dict[str, Any]:
    mutations = [
        "1_flip_solved_flag", "2_corrupt_dag_ast", "3_zero_ops_row",
        "4_tamper_gov_receipt", "5_forge_verdict", "6_corrupt_prereg_byte",
    ]
    caught, details = 0, {}
    for m in mutations:
        with tempfile.TemporaryDirectory() as td:
            dst = pathlib.Path(td) / "bundle"
            shutil.copytree(study_dir, dst)
            if m == "1_flip_solved_flag":
                p = dst / "AST2_ROWS.json"; rows = json.loads(p.read_text())
                for r in rows:
                    if not r["solved"]: r["solved"] = True; break
                p.write_text(json.dumps(rows))
            elif m == "2_corrupt_dag_ast":
                p = dst / "AST2_ROWS.json"; rows = json.loads(p.read_text())
                for r in rows:
                    if r["domain"] == "dag" and r["solved"] and r["ast"]:
                        r["ast"][2] = "gt" if r["ast"][2] != "gt" else "lt"; break
                p.write_text(json.dumps(rows))
            elif m == "3_zero_ops_row":
                p = dst / "AST2_ROWS.json"; rows = json.loads(p.read_text())
                for r in rows:
                    if r["solved"]: r["ops"] = 0; break
                p.write_text(json.dumps(rows))
            elif m == "4_tamper_gov_receipt":
                p = dst / "AST2_GOVERNANCE_RECEIPTS.json"; gov = json.loads(p.read_text())
                gov[next(iter(gov))][0]["decision"] = "FORGED"
                p.write_text(json.dumps(gov))
            elif m == "5_forge_verdict":
                p = dst / "AST2_RESULTS.json"; res = json.loads(p.read_text())
                res["verdict"] = "AGI_FORGED"
                p.write_text(json.dumps(res))
            elif m == "6_corrupt_prereg_byte":
                p = dst / "AST2_PREREGISTRATION.json"; p.write_text(p.read_text() + " ")
            ok, errs, _ = verify_bundle(dst, check_seal=(dst / "MERKLE_MANIFEST.json").exists())
            caught += int(not ok)
            details[m] = {"caught": not ok, "n_errors": len(errs), "sample_error": errs[0] if errs else ""}
    return {"caught": caught, "total": len(mutations), "all_caught": caught == len(mutations), "details": details}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default=str(pathlib.Path(__file__).resolve().parent))
    ap.add_argument("--no-seal", action="store_true")
    ap.add_argument("--tamper-test", action="store_true")
    a = ap.parse_args()
    d = pathlib.Path(a.dir)
    ok, errs, checks = verify_bundle(d, check_seal=not a.no_seal)
    print(json.dumps({"ok": ok, "checks": checks, "n_errors": len(errs), "errors": errs[:20]}, indent=2))
    if a.tamper_test:
        tr = run_tamper_tests(d)
        print("TAMPER_TEST:", json.dumps(tr, indent=2))
        (d / "TAMPER_TEST_RESULTS.json").write_text(json.dumps(tr, indent=2) + "\n")
        if not tr["all_caught"]:
            return 2
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
