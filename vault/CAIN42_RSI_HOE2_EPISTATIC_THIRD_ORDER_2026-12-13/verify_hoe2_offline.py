#!/usr/bin/env python3
"""Zero-CAIN independent offline verifier and 8-vector adversarial tamper suite for RSI-HOE-2.

Dependencies: Python 3 standard library ONLY (ZERO `cain.*` imports).
Independently re-implements all 4 domain extractors (SEQ, GRAPH, GRID, INTERVAL),
non-algebraic combinator AST parser & evaluator, exact visible+hidden replay of every
accepted program, compute-ledger sum & oracle cap (<=2) checks, exact paired McNemar,
Holm-Bonferroni, Clopper-Pearson bounds, Gate-L prediction correlation, verdict recomputation,
drand seed derivation, RFC-6962 Merkle root, Ed25519 signature check, and 8-vector tamper test.

Usage:
  python3 verify_hoe2_offline.py [--dir PATH] [--tamper-test] [--no-seal]

Status: AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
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
import tempfile
from typing import Any

STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
MAX_INT = 10**12


def _clamp(v: int) -> int:
    return MAX_INT if v > MAX_INT else (-MAX_INT if v < -MAX_INT else v)


def _ext_seq(x: list[int], name: str) -> tuple[int, ...]:
    n = len(x)
    if n == 0:
        return (0,)
    if name == "raw":
        return tuple(x)
    if name == "diff1":
        return tuple([0] + [x[i] - x[i - 1] for i in range(1, n)])
    if name == "run_max_gap":
        out, rm = [], x[0]
        for v in x:
            if v > rm:
                rm = v
            out.append(rm - v)
        return tuple(out)
    if name == "idx_wt":
        return tuple(i + 1 for i in range(n))
    raise KeyError(name)


def _ext_graph(x: dict[str, Any], name: str) -> tuple[int, ...]:
    n, edges = int(x["n"]), x["edges"]
    if n <= 0:
        return (0,)
    if name == "out_w":
        a = [0] * n
        for u, _v, w in edges:
            a[u] += w
        return tuple(a)
    if name == "in_w":
        a = [0] * n
        for _u, v, w in edges:
            a[v] += w
        return tuple(a)
    if name == "net_deg":
        a = [0] * n
        for u, v, _w in edges:
            a[u] += 1
            a[v] -= 1
        return tuple(a)
    if name == "nbr_max":
        a: list[int | None] = [None] * n
        for u, _v, w in edges:
            if a[u] is None or w > a[u]:
                a[u] = w
        return tuple(0 if v is None else v for v in a)
    raise KeyError(name)


def _ext_grid(x: list[list[int]], name: str) -> tuple[int, ...]:
    r, c = len(x), len(x[0]) if x else 0
    if r == 0 or c == 0:
        return (0,)
    if name == "cell":
        return tuple(x[i][j] for i in range(r) for j in range(c))
    if name == "nbr4_diff":
        out = []
        for i in range(r):
            for j in range(c):
                ns = []
                if i > 0:
                    ns.append(x[i - 1][j])
                if i + 1 < r:
                    ns.append(x[i + 1][j])
                if j > 0:
                    ns.append(x[i][j - 1])
                if j + 1 < c:
                    ns.append(x[i][j + 1])
                avg = sum(ns) // len(ns) if ns else 0
                out.append(x[i][j] - avg)
        return tuple(out)
    if name == "row_dev":
        out = []
        for i in range(r):
            mn = min(x[i])
            for j in range(c):
                out.append(x[i][j] - mn)
        return tuple(out)
    if name == "is_border":
        return tuple(
            1 if (i == 0 or i == r - 1 or j == 0 or j == c - 1) else -1
            for i in range(r)
            for j in range(c)
        )
    raise KeyError(name)


def _ext_interval(x: list[list[int]], name: str) -> tuple[int, ...]:
    m = len(x)
    if m == 0:
        return (0,)
    if name == "dur":
        return tuple(ev[1] - ev[0] for ev in x)
    if name == "wt":
        return tuple(ev[2] for ev in x)
    if name == "ov_deg":
        out = []
        for i in range(m):
            si, ei = x[i][0], x[i][1]
            out.append(sum(1 for j in range(m) if j != i and max(si, x[j][0]) < min(ei, x[j][1])))
        return tuple(out)
    if name == "slack":
        return tuple([0] + [x[i][0] - x[i - 1][1] for i in range(1, m)])
    raise KeyError(name)


EXT_MAP = {"SEQ": _ext_seq, "GRAPH": _ext_graph, "GRID": _ext_grid, "INTERVAL": _ext_interval}
U_SET = {"sq", "abs", "pos", "neg_clip", "gt1"}
B_SET = {"gate", "mul", "sub", "max2"}
R_SET = {"sum", "max", "count_pos", "span"}
S_SET = {"s_add", "s_sub", "s_mul"}


def parse_ast_str(s: str) -> tuple:
    s = s.strip()
    if "(" not in s:
        dom, name = s.split(".", 1)
        return ("ext", dom, name)
    idx = s.index("(")
    op = s[:idx]
    assert s.endswith(")")
    inner = s[idx + 1 : -1]
    args, depth, start = [], 0, 0
    for i, ch in enumerate(inner):
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        elif ch == "," and depth == 0:
            args.append(inner[start:i])
            start = i + 1
    args.append(inner[start:])
    parsed = [parse_ast_str(a) for a in args]
    if op in U_SET:
        return ("u", op, parsed[0])
    if op in R_SET:
        return ("r", op, parsed[0])
    if op in B_SET:
        return ("b", op, parsed[0], parsed[1])
    if op in S_SET:
        return ("s", op, parsed[0], parsed[1])
    raise ValueError(op)


def eval_ast(node: tuple, domain: str, x: Any) -> Any:
    tag = node[0]
    if tag == "ext":
        assert node[1] == domain
        return EXT_MAP[domain](x, node[2])
    if tag == "u":
        v, op = eval_ast(node[2], domain, x), node[1]
        if op == "sq":
            return tuple(_clamp(a * a) for a in v)
        if op == "abs":
            return tuple(abs(a) for a in v)
        if op == "pos":
            return tuple(a if a > 0 else 0 for a in v)
        if op == "neg_clip":
            return tuple(-a if a < 0 else 0 for a in v)
        if op == "gt1":
            return tuple(1 if a > 1 else 0 for a in v)
    if tag == "b":
        a, b, op = eval_ast(node[2], domain, x), eval_ast(node[3], domain, x), node[1]
        if op == "gate":
            return tuple(u if w > 0 else 0 for u, w in zip(a, b))
        if op == "mul":
            return tuple(_clamp(u * w) for u, w in zip(a, b))
        if op == "sub":
            return tuple(_clamp(u - w) for u, w in zip(a, b))
        if op == "max2":
            return tuple(u if u >= w else w for u, w in zip(a, b))
    if tag == "r":
        v, op = eval_ast(node[2], domain, x), node[1]
        if op == "sum":
            return _clamp(sum(v))
        if op == "max":
            return max(v)
        if op == "count_pos":
            return sum(1 for a in v if a > 0)
        if op == "span":
            return _clamp(max(v) - min(v))
    if tag == "s":
        a, b, op = eval_ast(node[2], domain, x), eval_ast(node[3], domain, x), node[1]
        if op == "s_add":
            return _clamp(a + b)
        if op == "s_sub":
            return _clamp(a - b)
        if op == "s_mul":
            return _clamp(a * b)
    raise ValueError(node)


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


def exact_binom_two_sided(k: int, n: int) -> float:
    if n == 0:
        return 1.0
    lo = min(k, n - k)
    tail = 0.0
    log2n = n * math.log(2.0)
    for i in range(lo + 1):
        lp = math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1) - log2n
        tail += math.exp(lp)
    return min(1.0, 2.0 * tail)


def cp_upper(k: int, n: int, alpha: float = 0.05) -> float:
    if n == 0 or k == n:
        return 1.0
    lo, hi = k / n, 1.0
    for _ in range(200):
        mid = (lo + hi) / 2
        cdf = 0.0
        for i in range(k + 1):
            cdf += math.exp(
                math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1)
                + i * math.log(mid) + (n - i) * math.log(1 - mid)
            )
        if cdf > alpha:
            lo = mid
        else:
            hi = mid
    return hi


def holm_adjust(pvals: dict[str, float]) -> dict[str, float]:
    items = sorted(pvals.items(), key=lambda kv: kv[1])
    m = len(items)
    out: dict[str, float] = {}
    rm = 0.0
    for idx, (k, p) in enumerate(items):
        adj = min(1.0, (m - idx) * p)
        rm = max(rm, adj)
        out[k] = rm
    return out


def pearson_r(xs: list[float], ys: list[float]) -> float:
    n = len(xs)
    if n < 3:
        return 0.0
    mx, my = sum(xs) / n, sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    dx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    dy = math.sqrt(sum((y - my) ** 2 for y in ys))
    return num / (dx * dy) if dx > 1e-12 and dy > 1e-12 else 0.0


def derive_int_seed(beacon_hex: str, label: str, idx: int) -> int:
    h = hashlib.sha256(f"RSI-HOE-2|{beacon_hex}|{label}|{idx}".encode()).digest()
    return int.from_bytes(h[:4], "big") % (2**31 - 1)


def verify_study(study_dir: pathlib.Path, check_seal: bool = True) -> dict[str, Any]:
    errors: list[str] = []
    pre_p = study_dir / "HOE2_PREREGISTRATION.json"
    ts_p = study_dir / "HOE2_PREREG_TS.json"
    bcn_p = study_dir / "HOE2_BEACON.json"
    res_p = study_dir / "HOE2_RESULTS.json"
    tsk_p = study_dir / "HOE2_TASKS.json"

    for p in (pre_p, ts_p, bcn_p, res_p, tsk_p):
        if not p.is_file():
            errors.append(f"Missing artifact: {p.name}")
    if errors:
        return {"verified": False, "errors": errors}

    pre = json.loads(pre_p.read_text())
    ts = json.loads(ts_p.read_text())
    bcn = json.loads(bcn_p.read_text())
    res = json.loads(res_p.read_text())
    tsk = json.loads(tsk_p.read_text())

    pre_sha = sha256_file(pre_p)
    if ts.get("prereg_sha256") != pre_sha:
        errors.append("HOE2_PREREG_TS prereg_sha256 mismatch")
    if res.get("prereg_sha256") != pre_sha:
        errors.append("HOE2_RESULTS prereg_sha256 mismatch")
    if tsk.get("prereg_sha256") != pre_sha:
        errors.append("HOE2_TASKS prereg_sha256 mismatch")
    if res.get("external_replications") != 0 or pre.get("external_replications") != 0:
        errors.append("external_replications must be 0")
    if res.get("status_line") != STATUS:
        errors.append("status_line mismatch")

    bh = bcn["beacon"]["randomness"]
    if pre.get("drand_randomness") != bh:
        errors.append("drand_randomness mismatch")
    for idx, sdict in enumerate(pre.get("lineage_seeds", [])):
        for lbl, sval in sdict.items():
            if sval != derive_int_seed(bh, lbl, idx):
                errors.append(f"Seed derivation mismatch L{idx}.{lbl}")
                break

    task_map: dict[str, dict[str, Any]] = {}
    for lid, splits in tsk["lineages"].items():
        for _sn, tlist in splits.items():
            for t in tlist:
                task_map[t["task_id"]] = t

    replayed_rows = 0
    replayed_accepted = 0
    replayed_hidden_ok = 0

    def _check_rows(rows: list[dict[str, Any]], ctx: str) -> None:
        nonlocal replayed_rows, replayed_accepted, replayed_hidden_ok
        for r in rows:
            replayed_rows += 1
            tid = r["task_id"]
            if tid not in task_map:
                errors.append(f"Unknown task_id {tid}")
                continue
            t = task_map[tid]
            dom = t["domain"]
            led = r.get("ledger", {})
            exp_ops = (
                int(led.get("eval_ops", 0)) + int(led.get("oe_ops", 0))
                + int(led.get("lgg_ops", 0)) + int(led.get("residual_ops", 0))
                + int(led.get("probe_select_ops", 0)) + 10 * int(led.get("oracle_queries", 0))
            )
            if int(r["ops"]) != exp_ops or int(led.get("task_ops", -1)) != exp_ops:
                errors.append(f"Ledger ops mismatch on {ctx}/{tid}")
            if int(r["queries"]) > 2 or int(led.get("oracle_queries", 0)) > 2:
                errors.append(f"Oracle query cap (>2) violated on {ctx}/{tid}")
            if int(r["ops"]) < 0:
                errors.append(f"Negative ops on {ctx}/{tid}")

            acc = bool(r["accepted"])
            ast_str = r.get("accepted_ast")
            if acc != (ast_str is not None):
                errors.append(f"accepted/AST mismatch on {ctx}/{tid}")
                continue
            if acc:
                replayed_accepted += 1
                try:
                    node = parse_ast_str(ast_str)
                    vis_ok = all(int(eval_ast(node, dom, x)) == int(y) for x, y in t["visible"])
                    hid_ok = all(int(eval_ast(node, dom, x)) == int(y) for x, y in t["hidden_eval"])
                except Exception as exc:
                    errors.append(f"AST replay error on {ctx}/{tid}: {exc}")
                    continue
                if not vis_ok:
                    errors.append(f"Accepted AST failed visible replay on {ctx}/{tid}")
                if hid_ok != bool(r["hidden_correct"]):
                    errors.append(f"hidden_correct mismatch on {ctx}/{tid}")
                if hid_ok:
                    replayed_hidden_ok += 1
                if bool(r["false_positive"]) != (not hid_ok):
                    errors.append(f"false_positive mismatch on {ctx}/{tid}")
            else:
                if bool(r["hidden_correct"]) or bool(r["false_positive"]):
                    errors.append(f"Non-accepted row marked correct/FP on {ctx}/{tid}")

    all_arms = pre["arms"]
    arm_bools: dict[str, list[bool]] = {a: [] for a in all_arms}
    arm_fp: dict[str, int] = {a: 0 for a in all_arms}
    arm_unsolv_fp: dict[str, int] = {a: 0 for a in all_arms}
    arm_n_all: dict[str, int] = {a: 0 for a in all_arms}
    arm_ops: dict[str, list[float]] = {a: [] for a in all_arms}
    arm_lggx: dict[str, int] = {a: 0 for a in all_arms}

    for ld in res["lineages"]:
        lid = ld["lineage_id"]
        for a in all_arms:
            ad = ld["arms"][a]
            for dkey in ("GRID", "INTERVAL", "INTERVAL_CLEAN"):
                rows = ad[dkey]["rows"]
                _check_rows(rows, f"{lid}.{a}.{dkey}")
                if dkey in ("GRID", "INTERVAL"):
                    arm_ops[a].append(st.mean(r["ops"] for r in rows))
                    if ad[dkey]["spec"].get("abstraction_mode") == "lgg_cross":
                        arm_lggx[a] += 1
                    for r in rows:
                        arm_n_all[a] += 1
                        if r["false_positive"]:
                            arm_fp[a] += 1
                            if not r["is_solvable"]:
                                arm_unsolv_fp[a] += 1
                        if r["is_solvable"]:
                            arm_bools[a].append(bool(r["hidden_correct"]))
        _check_rows(ld["arms"]["COPY_G2_SPEC"]["INTERVAL_CLEAN"]["rows"], f"{lid}.COPY_G2_SPEC")

    for a in all_arms:
        s = res["arm_summary"][a]
        if sum(arm_bools[a]) != s["protected_solvable_k"] or len(arm_bools[a]) != s["protected_solvable_n"]:
            errors.append(f"Arm {a} k/n mismatch")
        if arm_fp[a] != s["fp_total"] or arm_lggx[a] != s["lgg_cross_promoted_episodes"]:
            errors.append(f"Arm {a} fp/lggx mismatch")

    pairs = {
        "H1_epistatic_vs_additive_hoe1": ("THIRD_ORDER_EPISTATIC_FULL", "THIRD_ORDER_ADDITIVE_HOE1"),
        "H2_epistatic_vs_frozen_cal": ("THIRD_ORDER_EPISTATIC_FULL", "FROZEN_META_CAL"),
        "H3_epistatic_vs_random_cm": ("THIRD_ORDER_EPISTATIC_FULL", "RANDOM_META_CM"),
        "H4a_epistatic_vs_shuffled": ("THIRD_ORDER_EPISTATIC_FULL", "SHUFFLED_EPISTATIC_CTRL"),
        "H4b_nocross_vs_shuffled": ("THIRD_ORDER_EPISTATIC_NOCROSS", "SHUFFLED_EPISTATIC_CTRL"),
        "H5a_epistatic_vs_human": ("THIRD_ORDER_EPISTATIC_FULL", "HUMAN_STATIC"),
        "H5b_epistatic_vs_frozen_2nd": ("THIRD_ORDER_EPISTATIC_FULL", "FROZEN_G1_2ND"),
    }
    raw_p, rc = {}, {}
    for ck, (a1, a2) in pairs.items():
        b1, b2 = arm_bools[a1], arm_bools[a2]
        w = sum(1 for x, y in zip(b1, b2) if x and not y)
        l = sum(1 for x, y in zip(b1, b2) if y and not x)
        p = exact_binom_two_sided(w, w + l)
        diff = (sum(b1) - sum(b2)) / max(1, len(b1))
        raw_p[ck] = p
        rc[ck] = {"diff": diff, "wins": w, "losses": l, "p_exact": p}
        lg = res["contrasts"][ck]
        if lg["wins"] != w or lg["losses"] != l or abs(lg["p_exact"] - p) > 1e-9:
            errors.append(f"Contrast {ck} mismatch")
    holm = holm_adjust(raw_p)
    for ck in pairs:
        rc[ck]["p_holm"] = holm[ck]
        if abs(res["contrasts"][ck]["p_holm"] - holm[ck]) > 1e-9:
            errors.append(f"Holm p mismatch for {ck}")

    pred_r = {}
    for a in ("THIRD_ORDER_EPISTATIC_FULL", "THIRD_ORDER_EPISTATIC_NOCROSS", "SHUFFLED_EPISTATIC_CTRL"):
        xs, ys = [], []
        for ld in res["lineages"]:
            for dkey in ("GRID", "INTERVAL"):
                for p in ld["arms"][a][dkey]["predictions"]:
                    xs.append(float(p["predicted_abs_utility"]))
                    ys.append(float(p["actual_abs_utility"]))
        r_v = pearson_r(xs, ys)
        pred_r[a] = r_v
        if abs(r_v - res["gate_l_prediction_stats"][a]["pearson_r"]) > 1e-4:
            errors.append(f"Gate-L Pearson r mismatch for {a}")

    fp_ef = arm_fp["THIRD_ORDER_EPISTATIC_FULL"] / max(1, arm_n_all["THIRD_ORDER_EPISTATIC_FULL"])
    fp_ef_ub = cp_upper(arm_fp["THIRD_ORDER_EPISTATIC_FULL"], arm_n_all["THIRD_ORDER_EPISTATIC_FULL"], 0.05)
    fp_nr = arm_fp["NONREC_CM_5X"] / max(1, arm_n_all["NONREC_CM_5X"])
    recomp_h = {
        "H1": (rc["H1_epistatic_vs_additive_hoe1"]["diff"] >= 0.08 and rc["H1_epistatic_vs_additive_hoe1"]["p_holm"] < 0.01),
        "H2": (rc["H2_epistatic_vs_frozen_cal"]["diff"] >= 0.12 and rc["H2_epistatic_vs_frozen_cal"]["p_holm"] < 0.01),
        "H3": (rc["H3_epistatic_vs_random_cm"]["diff"] >= 0.10 and rc["H3_epistatic_vs_random_cm"]["p_holm"] < 0.01),
        "H4": (
            rc["H4a_epistatic_vs_shuffled"]["diff"] >= 0.18 and rc["H4a_epistatic_vs_shuffled"]["p_holm"] < 0.01
            and rc["H4b_nocross_vs_shuffled"]["diff"] >= 0.18 and rc["H4b_nocross_vs_shuffled"]["p_holm"] < 0.01
        ),
        "H5": (
            rc["H5a_epistatic_vs_human"]["diff"] >= 0.15 and rc["H5a_epistatic_vs_human"]["p_holm"] < 0.01
            and rc["H5b_epistatic_vs_frozen_2nd"]["diff"] >= 0.15 and rc["H5b_epistatic_vs_frozen_2nd"]["p_holm"] < 0.01
            and fp_ef < fp_nr and st.mean(arm_ops["THIRD_ORDER_EPISTATIC_FULL"]) < st.mean(arm_ops["NONREC_CM_5X"])
        ),
        "H6": (fp_ef <= 0.02 and fp_ef_ub <= 0.03 and arm_unsolv_fp["THIRD_ORDER_EPISTATIC_FULL"] == 0),
        "H7": (
            pred_r["THIRD_ORDER_EPISTATIC_FULL"] >= 0.40
            and res["gate_l_prediction_stats"]["THIRD_ORDER_EPISTATIC_FULL"]["perm_p_one_sided"] < 0.01
            and pred_r["THIRD_ORDER_EPISTATIC_FULL"] > pred_r["SHUFFLED_EPISTATIC_CTRL"]
            and arm_lggx["THIRD_ORDER_EPISTATIC_FULL"] > arm_lggx["THIRD_ORDER_ADDITIVE_HOE1"]
        ),
    }
    n_pass = sum(int(v) for v in recomp_h.values())
    ls_ok = bool(res["part_s3_falsification"]["label_shuffle"]["pass"])
    gov_ok = bool(res["part_s3_falsification"]["governance_chains_all_valid"])
    if n_pass == 7 and ls_ok and gov_ok:
        exp_verdict = "EPISTATIC_THIRD_ORDER_EVOLUTION_SUPPORTED"
    elif n_pass >= 5:
        exp_verdict = "EPISTATIC_THIRD_ORDER_EVOLUTION_PARTIAL"
    else:
        exp_verdict = "EPISTATIC_THIRD_ORDER_EVOLUTION_NOT_SUPPORTED"

    if res.get("verdict") != exp_verdict or res.get("hypotheses_passed") != recomp_h:
        errors.append(f"Verdict/hypotheses mismatch: recomputed {exp_verdict} {recomp_h}")

    seal_checked = False
    mp = study_dir / "MERKLE_MANIFEST.json"
    if check_seal and mp.is_file():
        seal_checked = True
        man = json.loads(mp.read_text())
        if merkle_root([e["sha256"] for e in man.get("files", [])]) != man.get("merkle_root"):
            errors.append("Merkle root self-consistency failed")
        for e in man.get("files", []):
            fp = study_dir / e["path"]
            if not fp.is_file() or sha256_file(fp) != e["sha256"]:
                errors.append(f"Manifest mismatch: {e['path']}")
        sig_p, pub_p = study_dir / "MERKLE_MANIFEST.json.sig", study_dir / "SIGNING_PUBLIC_KEY.pem"
        if sig_p.is_file() and pub_p.is_file():
            cp = subprocess.run(
                ["openssl", "pkeyutl", "-verify", "-pubin", "-inkey", str(pub_p), "-rawin", "-in", str(mp), "-sigfile", str(sig_p)],
                capture_output=True, text=True,
            )
            if cp.returncode != 0:
                errors.append("Ed25519 signature verification failed")

    return {
        "verified": len(errors) == 0,
        "verdict": exp_verdict,
        "hypotheses_recomputed": recomp_h,
        "replayed_rows": replayed_rows,
        "replayed_accepted": replayed_accepted,
        "replayed_hidden_ok": replayed_hidden_ok,
        "seal_checked": seal_checked,
        "errors": errors[:20],
        "error_count": len(errors),
    }


def run_tamper_tests(study_dir: pathlib.Path) -> dict[str, Any]:
    results = []

    def _run_case(name: str, fn) -> None:
        with tempfile.TemporaryDirectory() as td:
            dst = pathlib.Path(td) / "pkg"
            shutil.copytree(study_dir, dst, ignore=shutil.ignore_patterns("_checkpoints", "__pycache__", "reproduce_hoe2"))
            fn(dst)
            out = verify_study(dst, check_seal=True)
            results.append({"case": name, "caught": not out["verified"], "sample_error": out["errors"][0] if out["errors"] else None})

    def _m1(d): (d / "HOE2_PREREGISTRATION.json").write_text((d / "HOE2_PREREGISTRATION.json").read_text().replace("RSI-HOE-2", "RSI-HOE-X", 1))
    def _m2(d):
        p = d / "HOE2_RESULTS.json"; data = json.loads(p.read_text())
        for r in data["lineages"][0]["arms"]["THIRD_ORDER_EPISTATIC_FULL"]["GRID"]["rows"]:
            if r["accepted"]:
                r["hidden_correct"] = not r["hidden_correct"]; break
        p.write_text(json.dumps(data))
    def _m3(d):
        p = d / "HOE2_RESULTS.json"; data = json.loads(p.read_text())
        data["lineages"][0]["arms"]["THIRD_ORDER_EPISTATIC_FULL"]["GRID"]["rows"][0]["ops"] = 1
        p.write_text(json.dumps(data))
    def _m4(d):
        p = d / "HOE2_RESULTS.json"; data = json.loads(p.read_text())
        r = data["lineages"][0]["arms"]["THIRD_ORDER_EPISTATIC_FULL"]["GRID"]["rows"][0]
        r["queries"] = 3; r["ledger"]["oracle_queries"] = 3; r["ledger"]["task_ops"] += 30; r["ops"] = r["ledger"]["task_ops"]
        p.write_text(json.dumps(data))
    def _m5(d):
        p = d / "HOE2_TASKS.json"; data = json.loads(p.read_text())
        data["lineages"]["L0"]["GRID_held"][0]["hidden_eval"][0][1] += 77777
        p.write_text(json.dumps(data))
    def _m6(d):
        p = d / "HOE2_RESULTS.json"; data = json.loads(p.read_text()); data["external_replications"] = 1; p.write_text(json.dumps(data))
    def _m7(d):
        p = d / "HOE2_RESULTS.json"; data = json.loads(p.read_text()); data["verdict"] = "FORGED"; p.write_text(json.dumps(data))
    def _m8(d):
        sig_p = d / "MERKLE_MANIFEST.json.sig"
        if sig_p.is_file():
            b = bytearray(sig_p.read_bytes()); b[0] ^= 0xFF; sig_p.write_bytes(bytes(b))
        else:
            p = d / "HOE2_BEACON.json"; data = json.loads(p.read_text()); data["beacon"]["randomness"] = "0" * 64; p.write_text(json.dumps(data))

    for nm, fn in (
        ("1_prereg_1byte_edit", _m1), ("2_flipped_hidden_correct", _m2),
        ("3_underreported_ops", _m3), ("4_oracle_budget_violation", _m4),
        ("5_corrupted_hidden_eval", _m5), ("6_forged_external_replications", _m6),
        ("7_forged_verdict", _m7), ("8_forged_signature_or_beacon", _m8),
    ):
        _run_case(nm, fn)
    caught_n = sum(int(r["caught"]) for r in results)
    return {"passed": caught_n == len(results), "caught": f"{caught_n}/{len(results)}", "cases": results}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default=str(pathlib.Path(__file__).resolve().parent))
    ap.add_argument("--tamper-test", action="store_true")
    ap.add_argument("--no-seal", action="store_true")
    args = ap.parse_args()
    sdir = pathlib.Path(args.dir)
    rep = verify_study(sdir, check_seal=not args.no_seal)
    print(json.dumps(rep, indent=2))
    if not rep["verified"]:
        print("HOE2 VERIFICATION FAILED")
        return 1
    print(f"HOE2 VERIFIED ({rep['replayed_rows']} rows replayed, {rep['replayed_accepted']} accepted ASTs re-evaluated)")
    if args.tamper_test:
        t_rep = run_tamper_tests(sdir)
        (sdir / "TAMPER_TEST_RESULTS.json").write_text(json.dumps(t_rep, indent=2) + "\n")
        print(f"TAMPER SUITE: {t_rep['caught']} caught (passed={t_rep['passed']})")
        if not t_rep["passed"]:
            return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
