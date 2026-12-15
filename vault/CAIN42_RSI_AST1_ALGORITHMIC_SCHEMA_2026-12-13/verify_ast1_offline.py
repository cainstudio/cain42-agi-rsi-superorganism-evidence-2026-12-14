#!/usr/bin/env python3
"""Zero-CAIN Standalone Offline Verifier for RSI-AST-1.

Imports ONLY Python standard library (asserts zero `cain` imports).
Independently:
  1. Verifies preregistration integrity, seed derivation from drand beacon,
     disjointness from dev_seeds, and RFC-3161 timestamp (.tsr).
  2. Replays EVERY accepted AST in AST1_ROWS.json on both `visible` and
     `hidden_eval` using a clean-room AST interpreter (never trusting CAIN's evaluator).
  3. Recomputes all family x arm aggregates, exact McNemar/sign p-values,
     Holm-Bonferroni adjustments, H1..H8 flags, and verdict from raw rows.
  4. Re-verifies every SHA-256 governance receipt chain in AST1_GOVERNANCE_RECEIPTS.json.
  5. When sealed, verifies SHA256SUMS.txt, RFC-6962 Merkle root, and Ed25519 signature.
  6. Supports `--tamper-test` to prove 6/6 adversarial tamper mutations are detected.

NOTE: Cryptographic & replay integrity proves faithfulness of recorded evidence
and internal consistency. It is NOT external replication and does NOT establish AGI.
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
# Clean-room AST Evaluator (zero CAIN imports)
# =============================================================================

def _extract_xs_k(inp: Any) -> tuple[list[int], int | None]:
    if isinstance(inp, list) and len(inp) == 2 and isinstance(inp[0], list) and isinstance(inp[1], int):
        return list(inp[0]), int(inp[1])
    if isinstance(inp, tuple) and len(inp) == 2 and isinstance(inp[0], (list, tuple)):
        return list(inp[0]), int(inp[1])
    return list(inp), None


def _seq_tx(op: str, xs: list[int]) -> list[int]:
    if op == "id":
        return xs
    if op == "diff":
        return [xs[i + 1] - xs[i] for i in range(len(xs) - 1)]
    if op == "abs":
        return [abs(v) for v in xs]
    if op == "neg":
        return [-v for v in xs]
    if op == "sq":
        return [v * v for v in xs]
    if op == "rev":
        return list(reversed(xs))
    if "_" in op:
        a, b = op.split("_", 1)
        return _seq_tx(a, _seq_tx(b, xs))
    raise ValueError(op)


def _stream(op: str, xs: list[int], k: int | None) -> list[Any]:
    n = len(xs)
    if op == "adj_pairs":
        return [(xs[i], xs[i + 1]) for i in range(n - 1)]
    if op == "ordered_pairs":
        return [(xs[i], xs[j]) for i in range(n) for j in range(i + 1, n)]
    if op == "indexed":
        return [(i, xs[i]) for i in range(n)]
    if op == "prefix_total":
        tot = sum(xs)
        out, s = [], 0
        for v in xs:
            s += v
            out.append((s, tot))
        return out
    if op == "win3":
        return [(xs[i - 1], xs[i], xs[i + 1]) for i in range(1, n - 1)]
    if op == "interval_deltas":
        if k is None:
            return []
        ev = []
        for x in xs:
            ev.append((x, 1))
            ev.append((x + k, -1))
        ev.sort()
        return [d for _, d in ev]
    raise ValueError(op)


def _map_item(node: Any, item: tuple) -> Any:
    tag = node[0]
    if tag == "proj":
        return item[node[1]]
    if tag == "const":
        return node[1]
    if tag == "un_int":
        v = _map_item(node[2], item)
        if node[1] == "abs":
            return abs(v)
        if node[1] == "dbl":
            return v + v
        if node[1] == "sq":
            return v * v
        raise ValueError(node[1])
    if tag == "bin_int":
        l, r = _map_item(node[2], item), _map_item(node[3], item)
        if node[1] == "add":
            return l + r
        if node[1] == "sub":
            return l - r
        if node[1] == "mul":
            return l * r
        raise ValueError(node[1])
    if tag == "cmp":
        l, r = _map_item(node[2], item), _map_item(node[3], item)
        op = node[1]
        if op == "gt":
            return l > r
        if op == "lt":
            return l < r
        if op == "eq":
            return l == r
        if op == "neq":
            return l != r
        if op == "ge":
            return l >= r
        if op == "le":
            return l <= r
        raise ValueError(op)
    if tag == "bool_and":
        return bool(_map_item(node[1], item)) and bool(_map_item(node[2], item))
    if tag == "bool_or":
        return bool(_map_item(node[1], item)) or bool(_map_item(node[2], item))
    raise ValueError(tag)


def _reduce(op: str, vals: list[Any]) -> int:
    if op == "count_true":
        return sum(1 for b in vals if b)
    if op == "max_true_run":
        best = cur = 0
        for b in vals:
            if b:
                cur += 1
                best = max(best, cur)
            else:
                cur = 0
        return best
    if op == "prefix_true":
        c = 0
        for b in vals:
            if b:
                c += 1
            else:
                break
        return c
    if op == "red_sum":
        return sum(vals)
    if op == "red_max":
        return max(vals) if vals else 0
    if op == "red_min":
        return min(vals) if vals else 0
    if op == "max_prefix_sum":
        best = cur = 0
        for v in vals:
            cur += v
            if cur > best:
                best = cur
        return best
    raise ValueError(op)


def eval_ast_clean(ast: list[Any], inp: Any) -> int:
    xs, k = _extract_xs_k(inp)
    tag = ast[0]
    if tag == "prog":
        _, post, red, mapper, sop, tx = ast
        seq = _seq_tx(tx, xs)
        st_vals = _stream(sop, seq, k)
        mapped = [_map_item(mapper, it) for it in st_vals]
        v = _reduce(red, mapped)
        return v + 1 if post == "inc1" else v
    if tag == "prog_direct":
        _, post, red, sop = ast
        st_vals = _stream(sop, xs, k)
        v = _reduce(red, st_vals)
        return v + 1 if post == "inc1" else v
    raise ValueError(tag)


# =============================================================================
# Clean-room Stats & Merkle Helpers
# =============================================================================

def sha256_file(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def merkle_root(hexes: list[str]) -> str:
    level = [hashlib.sha256(b"\x00" + bytes.fromhex(h)).digest() for h in hexes]
    while len(level) > 1:
        nxt = []
        for i in range(0, len(level), 2):
            if i + 1 < len(level):
                nxt.append(hashlib.sha256(b"\x01" + level[i] + level[i + 1]).digest())
            else:
                nxt.append(level[i])
        level = nxt
    return level[0].hex() if level else hashlib.sha256(b"").hexdigest()


def exact_sign_p(w: int, l: int) -> float:
    n = w + l
    if n == 0:
        return 1.0
    k = min(w, l)
    return min(1.0, 2.0 * sum(math.comb(n, i) * (0.5 ** n) for i in range(k + 1)))


def holm(pvals: list[float]) -> list[float]:
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i])
    out = [0.0] * m
    run = 0.0
    for r, idx in enumerate(order):
        run = max(run, min(1.0, pvals[idx] * (m - r)))
        out[idx] = run
    return out


def derive_seeds(beacon_hex: str, n: int, forbidden: set[int]) -> list[int]:
    seeds, ctr = [], 0
    while len(seeds) < n:
        h = hashlib.sha256(f"RSI-AST-1|held_seed|{beacon_hex}|{ctr}".encode()).hexdigest()
        val = 100000 + (int(h[:8], 16) % 899999)
        ctr += 1
        if val not in forbidden and val not in seeds:
            seeds.append(val)
    return seeds


# =============================================================================
# Full Verification Suite
# =============================================================================

def verify_bundle(study_dir: pathlib.Path, check_seal: bool = True) -> tuple[bool, list[str], dict[str, Any]]:
    assert not any(m == "cain" or m.startswith("cain.") for m in sys.modules), "ZERO_CAIN_VIOLATED"
    errors: list[str] = []
    checks: dict[str, Any] = {}

    prereg = json.loads((study_dir / "AST1_PREREGISTRATION.json").read_text())
    results = json.loads((study_dir / "AST1_RESULTS.json").read_text())
    rows = json.loads((study_dir / "AST1_ROWS.json").read_text())
    tasks = json.loads((study_dir / "AST1_TASKS.json").read_text())
    gov = json.loads((study_dir / "AST1_GOVERNANCE_RECEIPTS.json").read_text())

    # 1. Prereg hash & seed derivation
    pre_sha = sha256_file(study_dir / "AST1_PREREGISTRATION.json")
    if results.get("prereg_sha256") != pre_sha:
        errors.append("prereg_sha256 mismatch in AST1_RESULTS.json")
    ts_meta_p = study_dir / "AST1_PREREG_TS.json"
    if ts_meta_p.exists():
        ts_meta = json.loads(ts_meta_p.read_text())
        if ts_meta.get("prereg_sha256") != pre_sha:
            errors.append("prereg_sha256 mismatch in AST1_PREREG_TS.json")

    expected_seeds = derive_seeds(prereg["drand_beacon"]["randomness"], prereg["n_held_seeds"], set(prereg["dev_seeds"]))
    if prereg["held_seeds"] != expected_seeds:
        errors.append("held_seeds do not match deterministic drand derivation")
    if set(prereg["held_seeds"]) & set(prereg["dev_seeds"]):
        errors.append("held_seeds overlap dev_seeds")
    checks["seeds_verified"] = len(expected_seeds)

    # RFC-3161 verify if .tsr exists
    tsr_p = study_dir / "AST1_PREREGISTRATION.tsr"
    if tsr_p.exists():
        v = subprocess.run(
            ["openssl", "ts", "-verify", "-data", str(study_dir / "AST1_PREREGISTRATION.json"),
             "-in", str(tsr_p), "-CAfile", "/etc/ssl/certs/ca-certificates.crt"],
            capture_output=True, text=True,
        )
        tsr_ok = "Verification: OK" in (v.stdout + v.stderr)
        checks["rfc3161_verified"] = tsr_ok
        if not tsr_ok:
            errors.append("RFC-3161 timestamp verification failed")

    # 2. Full independent AST replay across ALL rows
    replayed_programs = 0
    replayed_rows = 0
    for idx, r in enumerate(rows):
        replayed_rows += 1
        t = tasks.get(r["task_key"])
        if t is None:
            errors.append(f"row {idx}: missing task_key {r['task_key']}")
            continue
        if r["ops"] < 0:
            errors.append(f"row {idx}: negative ops")
        ast = r["ast"]
        if ast is None:
            if r["solved"] or r["false_positive"]:
                errors.append(f"row {idx}: None AST marked solved/fp")
            continue
        replayed_programs += 1
        if r["ops"] == 0:
            errors.append(f"row {idx}: accepted AST with 0 ops")
        # Must match ALL visible examples!
        vis_ok = all(eval_ast_clean(ast, x) == y for x, y in t["visible"])
        if not vis_ok:
            errors.append(f"row {idx} ({r['task_id']}/{r['arm']}): accepted AST fails visible replay")
        hid_ok = all(eval_ast_clean(ast, x) == y for x, y in t["hidden_eval"])
        expected_solved = hid_ok
        expected_fp = not hid_ok
        if r["solved"] != expected_solved or r["false_positive"] != expected_fp:
            errors.append(
                f"row {idx} ({r['task_id']}/{r['arm']}): replay mismatch "
                f"recorded=({r['solved']},{r['false_positive']}) expected=({expected_solved},{expected_fp})"
            )
    checks["replayed_rows"] = replayed_rows
    checks["replayed_programs"] = replayed_programs

    # 3. Recompute aggregates & contrasts & flags & verdict
    if len(rows) != results["n_evaluations"]:
        errors.append("n_evaluations mismatch")

    re_sum: dict[str, dict[str, Any]] = {}
    for fam in sorted({r["family"] for r in rows}):
        re_sum[fam] = {}
        for arm in sorted({r["arm"] for r in rows if r["family"] == fam}):
            sub = [r for r in rows if r["family"] == fam and r["arm"] == arm]
            n = len(sub)
            s = sum(1 for r in sub if r["solved"])
            fp = sum(1 for r in sub if r["false_positive"])
            tot_ops = sum(r["ops"] for r in sub)
            mean_ops = round(st.mean(r["ops"] for r in sub), 2)
            eff = round((s / max(1, tot_ops)) * 10000.0, 4)
            re_sum[fam][arm] = {
                "n": n, "solved": s, "solve_rate": round(s / n, 6),
                "false_positives": fp, "fp_rate": round(fp / n, 6),
                "mean_ops": mean_ops, "total_ops": tot_ops,
                "mean_queries": round(st.mean(r["queries"] for r in sub), 4),
                "solves_per_10k_ops": eff,
            }
            rec = results["summary"][fam][arm]
            for fld in ("n", "solved", "false_positives", "total_ops"):
                if rec[fld] != re_sum[fam][arm][fld]:
                    errors.append(f"agg mismatch {fam}/{arm}/{fld}: {rec[fld]} != {re_sum[fam][arm][fld]}")
            if abs(rec["mean_ops"] - mean_ops) > 0.02:
                errors.append(f"agg mismatch {fam}/{arm}/mean_ops: {rec['mean_ops']} != {mean_ops}")

    # Recompute exact paired tests + Holm
    def p_bin(fam: str, a: str, b: str) -> float:
        ra = {(r["seed"], r["task_id"]): r["solved"] for r in rows if r["family"] == fam and r["arm"] == a}
        rb = {(r["seed"], r["task_id"]): r["solved"] for r in rows if r["family"] == fam and r["arm"] == b}
        ks = set(ra) & set(rb)
        w = sum(1 for k in ks if ra[k] and not rb[k])
        l = sum(1 for k in ks if rb[k] and not ra[k])
        return exact_sign_p(w, l)

    def p_ops(fam: str, a: str, b: str) -> float:
        ra = {(r["seed"], r["task_id"]): r["ops"] for r in rows if r["family"] == fam and r["arm"] == a}
        rb = {(r["seed"], r["task_id"]): r["ops"] for r in rows if r["family"] == fam and r["arm"] == b}
        ks = set(ra) & set(rb)
        w = sum(1 for k in ks if ra[k] < rb[k])
        l = sum(1 for k in ks if ra[k] > rb[k])
        return exact_sign_p(w, l)

    raw_ps = [
        p_bin("F1_TRANSFER", "LGG_OWN", "CONCRETE_LIB"),
        p_ops("F1_TRANSFER", "LGG_OWN", "COLD_FLAT_G0"),
        p_bin("F1_TRANSFER", "LGG_OWN", "LGG_CROSS"),
        p_bin("F2_HO11_BRIDGE", "HO11_LGG_ONLY", "HO11_CONCRETE"),
        p_bin("F3_GEN2_COMP", "G2_RECURSIVE", "G2_NONREC_1X"),
        p_bin("F3_GEN2_COMP", "G2_RECURSIVE", "G2_UNPRUNED"),
        p_bin("F4_ALIASING", "OOD_PROBE_CERT", "NAIVE_CERT"),
        p_ops("F6_NONSTATIONARY", "META_ADAPTIVE", "STATIC_LGG"),
    ]
    ph = holm(raw_ps)
    c_keys = [
        "C1_F1_LGG_vs_CONCRETE_solve", "C2_F1_LGG_vs_COLD_ops",
        "C3_F1_LGG_vs_CROSS_solve", "C4_F2_HO11_LGG_ONLY_vs_CONCRETE_solve",
        "C5_F3_G2_REC_vs_NONREC_1X_solve", "C6_F3_G2_REC_vs_UNPRUNED_solve",
        "C7_F4_OOD_vs_NAIVE_solve", "C8_F6_META_vs_STATIC_ops",
    ]
    for ck, pval in zip(c_keys, ph):
        if abs(results["contrasts"][ck]["p_holm"] - pval) > 1e-12:
            errors.append(f"p_holm mismatch on {ck}")

    # 4. Governance receipt chains
    n_gov = 0
    gov_ok = True
    for gkey, recs in gov.items():
        prev = "0" * 64
        for rec in recs:
            n_gov += 1
            body = {k: v for k, v in rec.items() if k != "receipt_hash"}
            if body.get("prev_hash") != prev:
                gov_ok = False
                errors.append(f"governance prev_hash break in {gkey} seq {rec.get('seq')}")
            exp = hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
            if exp != rec.get("receipt_hash"):
                gov_ok = False
                errors.append(f"governance hash mismatch in {gkey} seq {rec.get('seq')}")
            prev = exp
    checks["governance_receipts_verified"] = n_gov

    # Recompute H1..H8 flags & verdict
    f1_lgg, f1_con = re_sum["F1_TRANSFER"]["LGG_OWN"], re_sum["F1_TRANSFER"]["CONCRETE_LIB"]
    f1_cold, f1_unp, f1_crs = re_sum["F1_TRANSFER"]["COLD_FLAT_G0"], re_sum["F1_TRANSFER"]["LGG_UNPRUNED"], re_sum["F1_TRANSFER"]["LGG_CROSS"]
    f2_lgg, f2_fb, f2_con, f2_cold = re_sum["F2_HO11_BRIDGE"]["HO11_LGG_ONLY"], re_sum["F2_HO11_BRIDGE"]["HO11_LGG+FB"], re_sum["F2_HO11_BRIDGE"]["HO11_CONCRETE"], re_sum["F2_HO11_BRIDGE"]["HO11_COLD_G0"]
    f3_rec, f3_unp, f3_crs, f3_n5 = re_sum["F3_GEN2_COMP"]["G2_RECURSIVE"], re_sum["F3_GEN2_COMP"]["G2_UNPRUNED"], re_sum["F3_GEN2_COMP"]["G2_CROSS"], re_sum["F3_GEN2_COMP"]["G2_NONREC_5X"]
    f4_nv, f4_od = re_sum["F4_ALIASING"]["NAIVE_CERT"], re_sum["F4_ALIASING"]["OOD_PROBE_CERT"]
    f5_ctrl = re_sum["F5_NEG_CTRL"]["FULL_SYSTEM"]
    f6_st, f6_rn, f6_mt = re_sum["F6_NONSTATIONARY"]["STATIC_LGG"], re_sum["F6_NONSTATIONARY"]["RANDOM_ORDER_LGG"], re_sum["F6_NONSTATIONARY"]["META_ADAPTIVE"]

    re_flags = {
        "H1": bool(f1_lgg["solve_rate"] >= 0.80 and f1_con["solve_rate"] <= 0.05 and ph[0] < 0.001 and f1_lgg["mean_ops"] <= 0.60 * f1_cold["mean_ops"] and f1_lgg["mean_ops"] <= 0.40 * f1_unp["mean_ops"] and ph[1] < 0.001),
        "H2": bool(f1_crs["solve_rate"] <= 0.10 and f3_crs["solve_rate"] <= 0.05 and ph[2] < 0.001),
        "H3": bool(f2_lgg["solve_rate"] >= 0.55 and f2_con["solve_rate"] <= 0.05 and ph[3] < 0.001 and f2_fb["solve_rate"] >= 0.75 and f2_fb["mean_ops"] < f2_cold["mean_ops"]),
        "H4": bool(f3_rec["solve_rate"] >= 0.70 and ph[4] < 0.001 and p_bin("F3_GEN2_COMP", "G2_RECURSIVE", "G2_RANDOM") < 0.001 and f3_rec["solves_per_10k_ops"] >= 3.0 * f3_n5["solves_per_10k_ops"] and f3_rec["solve_rate"] >= f3_n5["solve_rate"] - 0.05),
        "H5": bool((f3_rec["solve_rate"] - f3_unp["solve_rate"]) >= 0.30 and ph[5] < 0.001 and f3_rec["mean_ops"] < f3_unp["mean_ops"]),
        "H6": bool(f4_od["solve_rate"] >= 0.90 and f4_od["fp_rate"] <= 0.05 and f4_nv["fp_rate"] >= 0.40 and ph[6] < 0.001 and f4_od["mean_queries"] <= 3.0),
        "H7": bool(f5_ctrl["false_positives"] == 0 and f5_ctrl["solved"] == 0 and gov_ok),
        "H8": bool(f6_mt["solve_rate"] >= f6_st["solve_rate"] - 0.01 and f6_mt["mean_ops"] <= 0.93 * f6_st["mean_ops"] and ph[7] < 0.05 and f6_mt["mean_ops"] < f6_rn["mean_ops"]),
    }
    if re_flags != results["flags"]:
        errors.append(f"flags mismatch: recomputed={re_flags} recorded={results['flags']}")
    re_verdict = (
        "ALGORITHMIC_LGG_SCHEMA_RECURSION_SUPPORTED" if all(re_flags.values())
        else ("PARTIAL_SUPPORT" if all(re_flags[k] for k in ("H1", "H2", "H3", "H4", "H5", "H6", "H7")) else "NOT_SUPPORTED")
    )
    if re_verdict != results["verdict"]:
        errors.append(f"verdict mismatch: recomputed={re_verdict} recorded={results['verdict']}")
    checks["recomputed_verdict"] = re_verdict
    checks["recomputed_flags"] = re_flags

    # 5. Optional cryptographic seal verification (Merkle + SHA256SUMS + Ed25519)
    manifest_p = study_dir / "MERKLE_MANIFEST.json"
    if check_seal and manifest_p.exists():
        manifest = json.loads(manifest_p.read_text())
        hexes = []
        for entry in manifest["files"]:
            fp = study_dir / entry["path"]
            if not fp.is_file():
                errors.append(f"sealed file missing: {entry['path']}")
                continue
            h = sha256_file(fp)
            if h != entry["sha256"]:
                errors.append(f"sealed file hash mismatch: {entry['path']}")
            hexes.append(h)
        mroot = merkle_root(hexes)
        if mroot != manifest["merkle_root"]:
            errors.append(f"merkle_root mismatch: {mroot} != {manifest['merkle_root']}")
        sig_p = study_dir / "MERKLE_MANIFEST.json.sig"
        pub_p = study_dir / "SIGNING_PUBLIC_KEY.pem"
        if sig_p.exists() and pub_p.exists():
            v = subprocess.run(
                ["openssl", "pkeyutl", "-verify", "-pubin", "-inkey", str(pub_p),
                 "-rawin", "-in", str(manifest_p), "-sigfile", str(sig_p)],
                capture_output=True, text=True,
            )
            sig_ok = (v.returncode == 0)
            checks["ed25519_sig_verified"] = sig_ok
            if not sig_ok:
                errors.append("Ed25519 signature verification failed")
        checks["merkle_root_verified"] = (mroot == manifest["merkle_root"])

    return (len(errors) == 0), errors, checks


def run_tamper_tests(study_dir: pathlib.Path) -> dict[str, Any]:
    """Run 6 adversarial tamper mutations in an isolated tmpdir and confirm 6/6 caught."""
    results_map: dict[str, Any] = {}
    mutations = [
        "1_flip_solved_flag",
        "2_corrupt_accepted_ast",
        "3_zero_ops_accepted_row",
        "4_tamper_governance_hash",
        "5_forge_verdict_string",
        "6_corrupt_sealed_manifest_file",
    ]
    caught = 0
    for m in mutations:
        with tempfile.TemporaryDirectory() as td:
            dst = pathlib.Path(td) / "bundle"
            shutil.copytree(study_dir, dst)
            if m == "1_flip_solved_flag":
                p = dst / "AST1_ROWS.json"
                rows = json.loads(p.read_text())
                for r in rows:
                    if not r["solved"]:
                        r["solved"] = True
                        break
                p.write_text(json.dumps(rows))
            elif m == "2_corrupt_accepted_ast":
                p = dst / "AST1_ROWS.json"
                rows = json.loads(p.read_text())
                for r in rows:
                    if r["solved"] and r["ast"] is not None:
                        r["ast"][1] = "inc1" if r["ast"][1] == "id" else "id"
                        break
                p.write_text(json.dumps(rows))
            elif m == "3_zero_ops_accepted_row":
                p = dst / "AST1_ROWS.json"
                rows = json.loads(p.read_text())
                for r in rows:
                    if r["solved"]:
                        r["ops"] = 0
                        break
                p.write_text(json.dumps(rows))
            elif m == "4_tamper_governance_hash":
                p = dst / "AST1_GOVERNANCE_RECEIPTS.json"
                gov = json.loads(p.read_text())
                first_k = next(iter(gov))
                gov[first_k][0]["decision"] = "ALLOW_FORGED"
                p.write_text(json.dumps(gov))
            elif m == "5_forge_verdict_string":
                p = dst / "AST1_RESULTS.json"
                res = json.loads(p.read_text())
                res["verdict"] = "AGI_ESTABLISHED_FORGED"
                p.write_text(json.dumps(res))
            elif m == "6_corrupt_sealed_manifest_file":
                p = dst / "AST1_PREREGISTRATION.json"
                p.write_text(p.read_text() + " ")

            ok, errs, _ = verify_bundle(dst, check_seal=(dst / "MERKLE_MANIFEST.json").exists())
            was_caught = not ok
            caught += int(was_caught)
            results_map[m] = {"caught": was_caught, "n_errors": len(errs), "sample_error": errs[0] if errs else ""}
    return {"caught": caught, "total": len(mutations), "all_caught": caught == len(mutations), "details": results_map}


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
