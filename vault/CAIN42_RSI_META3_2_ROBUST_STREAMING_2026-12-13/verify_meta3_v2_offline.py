#!/usr/bin/env python3
"""Zero-CAIN-import standalone offline verifier & tamper test for RSI-META3-2.

Pure Python 3 stdlib only. Does NOT import anything from `cain.*`.
Independently:
  1. Re-implements all 4 domain DSLs (1D Sequences, Weighted Graphs, 2D Matrices,
     Alphanumeric Strings) and canonical AST evaluator (mono, linear, branch).
  2. Verifies META3_2_PREREGISTRATION.json SHA-256, status line, and external_replications == 0.
  3. Replays EVERY SINGLE row across ALL 6 sections in META3_2_ROWS.json against
     META3_2_TASKS.json:
       - truth-checks clean hidden_eval against ground-truth target_ast for every expressible task
       - replays every accepted program against clean hidden_eval (and visible on clean tasks)
       - confirms exact solved/fp flags and positive op counts
       - recomputes all arm aggregates, exact paired sign tests, Holm-Bonferroni p-values,
         and Clopper-Pearson 95% upper bound for global CDME-3.2 soundness!
  4. Verifies SHA256SUMS.txt, RFC-6962 Merkle root in MERKLE_MANIFEST.json, and Ed25519
     signature (when sealed).
  5. Optional --tamper-test: runs 6 adversarial tampering mutations in isolated temp dirs
     and verifies 6/6 are caught!

NOTE: Cryptographic sealing verifies recorded bundle integrity; it does NOT establish
scientific truth or external replication.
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

STATUS_LINE = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
_VOWELS = frozenset("aeiou")
_DIGITS = frozenset("0123456789")


def _graph_max_deg(g: dict[str, Any]) -> int:
    deg: dict[int, int] = {}
    for u, v, _ in g["edges"]:
        deg[u] = deg.get(u, 0) + 1
        deg[v] = deg.get(v, 0) + 1
    return max(deg.values()) if deg else 0


def _graph_has_cycle(g: dict[str, Any]) -> bool:
    parent = list(range(g["n"]))

    def find(a: int) -> int:
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for u, v, _ in g["edges"]:
        ru, rv = find(u), find(v)
        if ru == rv:
            return True
        parent[ru] = rv
    return False


def _mat_flat(m: list[list[int]]) -> list[int]:
    return [v for row in m for v in row]


CLEAN_BASE: dict[str, dict[str, Any]] = {
    "sequences": {
        "len": lambda x: len(x),
        "max": lambda x: max(x) if x else 0,
        "min": lambda x: min(x) if x else 0,
        "range": lambda x: (max(x) - min(x)) if x else 0,
        "sum": lambda x: sum(x),
        "sum_sq": lambda x: sum(v * v for v in x),
    },
    "graphs": {
        "edges": lambda g: len(g["edges"]),
        "max_deg": _graph_max_deg,
        "max_w": lambda g: max((w for _, _, w in g["edges"]), default=0),
        "nodes": lambda g: g["n"],
        "span_w": lambda g: (max(w for _, _, w in g["edges"]) - min(w for _, _, w in g["edges"]) if g["edges"] else 0),
        "total_w": lambda g: sum(w for _, _, w in g["edges"]),
    },
    "matrices": {
        "cell_span": lambda m: (max(_mat_flat(m)) - min(_mat_flat(m))) if m and m[0] else 0,
        "cell_sq_sum": lambda m: sum(v * v for row in m for v in row),
        "cell_sum": lambda m: sum(v for row in m for v in row),
        "cols": lambda m: len(m[0]) if m else 0,
        "max_cell": lambda m: max(_mat_flat(m)) if m and m[0] else 0,
        "rows": lambda m: len(m),
    },
    "strings": {
        "digits": lambda s: sum(1 for c in s if c in _DIGITS),
        "distinct": lambda s: len(set(s)),
        "max_ord": lambda s: max((ord(c) - 47 for c in s), default=0),
        "ord_sum": lambda s: sum(ord(c) - 47 for c in s),
        "slen": lambda s: len(s),
        "vowels": lambda s: sum(1 for c in s if c in _VOWELS),
    },
}

CLEAN_PREDS: dict[str, dict[str, Any]] = {
    "sequences": {
        "has_neg": lambda x: any(v < 0 for v in x),
        "is_binary": lambda x: all(v in (0, 1) for v in x),
        "len_gt_8": lambda x: len(x) > 8,
        "sum_pos": lambda x: sum(x) > 0,
        "has_zero": lambda x: 0 in x,
        "is_wide": lambda x: ((max(x) - min(x)) if x else 0) > 10,
    },
    "graphs": {
        "has_cycle": _graph_has_cycle,
        "has_neg_w": lambda g: any(w < 0 for _, _, w in g["edges"]),
        "is_dense": lambda g: len(g["edges"]) * 4 > g["n"] * max(1, g["n"] - 1),
        "is_unit_w": lambda g: bool(g["edges"]) and all(w == 1 for _, _, w in g["edges"]),
        "max_deg_gt_3": lambda g: _graph_max_deg(g) > 3,
        "nodes_gt_6": lambda g: g["n"] > 6,
    },
    "matrices": {
        "cell_sum_pos": lambda m: sum(v for row in m for v in row) > 0,
        "has_neg_cell": lambda m: any(v < 0 for row in m for v in row),
        "is_binary_grid": lambda m: all(v in (0, 1) for row in m for v in row),
        "is_square": lambda m: bool(m) and len(m) == len(m[0]),
        "rows_gt_3": lambda m: len(m) > 3,
        "wide_span": lambda m: ((max(_mat_flat(m)) - min(_mat_flat(m))) if m and m[0] else 0) > 8,
    },
    "strings": {
        "has_digit": lambda s: any(c in _DIGITS for c in s),
        "has_repeat": lambda s: len(set(s)) < len(s),
        "has_vowel": lambda s: any(c in _VOWELS for c in s),
        "ord_gt_300": lambda s: sum(ord(c) - 47 for c in s) > 300,
        "slen_gt_7": lambda s: len(s) > 7,
        "starts_vowel": lambda s: bool(s) and s[0] in _VOWELS,
    },
}


def clean_eval_ast(domain: str, ast: dict[str, Any], x: Any) -> int:
    bf = CLEAN_BASE[domain]
    pf = CLEAN_PREDS[domain]
    k = ast["kind"]
    if k == "mono":
        val = 1
        for f in ast["factors"]:
            val *= int(bf[f](x))
        return val
    if k == "linear":
        v1 = 1
        for f in ast["t1"]:
            v1 *= int(bf[f](x))
        v2 = 1
        for f in ast["t2"]:
            v2 *= int(bf[f](x))
        return int(ast["c1"]) * v1 + int(ast["c2"]) * v2
    if k == "branch":
        return clean_eval_ast(domain, ast["then"] if pf[ast["pred"]](x) else ast["else"], x)
    raise ValueError(k)


def sha256_file(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def cp_upper(k: int, n: int, alpha: float = 0.05) -> float:
    if n == 0 or k == n:
        return 1.0
    lo, hi = k / n, 1.0
    for _ in range(200):
        mid = (lo + hi) / 2
        cdf = sum(
            math.exp(
                math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1)
                + i * math.log(mid) + (n - i) * math.log(1 - mid)
            )
            for i in range(k + 1)
        )
        if cdf > alpha:
            lo = mid
        else:
            hi = mid
    return hi


def sign_test_2s(w: int, l: int) -> float:
    n = w + l
    if n == 0:
        return 1.0
    k = min(w, l)
    return min(1.0, 2.0 * sum(math.comb(n, i) * (0.5 ** n) for i in range(k + 1)))


def holm_bonferroni(p_vals: dict[str, float]) -> dict[str, float]:
    items = sorted(p_vals.items(), key=lambda kv: kv[1])
    m = len(items)
    out: dict[str, float] = {}
    run = 0.0
    for rank, (k, p) in enumerate(items):
        run = max(run, min(1.0, p * (m - rank)))
        out[k] = run
    return out


def rfc6962_merkle_root(hexes: list[str]) -> str:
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


def verify_bundle(study_dir: pathlib.Path, check_seal: bool = True) -> tuple[bool, list[str]]:
    errors: list[str] = []
    pre_p = study_dir / "META3_2_PREREGISTRATION.json"
    res_p = study_dir / "META3_2_RESULTS.json"
    rows_p = study_dir / "META3_2_ROWS.json"
    tasks_p = study_dir / "META3_2_TASKS.json"
    for p in (pre_p, res_p, rows_p, tasks_p):
        if not p.is_file():
            return False, [f"MISSING_FILE: {p.name}"]

    res = json.loads(res_p.read_text())
    rows_all = json.loads(rows_p.read_text())
    tasks_all = json.loads(tasks_p.read_text())

    if res.get("status_line") != STATUS_LINE:
        errors.append("STATUS_LINE_MISMATCH")
    if res.get("external_replications") != 0:
        errors.append(f"FORGED_EXTERNAL_REPLICATIONS: {res.get('external_replications')}")
    if res.get("prereg_sha256") != sha256_file(pre_p):
        errors.append("PREREG_SHA_MISMATCH")

    replayed_rows = 0
    replayed_accepted = 0
    truth_checked = 0
    sections = ("clean_sequences", "robust_sequences", "replication_sequences",
                "protected_graphs", "protected_matrices", "protected_strings")

    for sec in sections:
        tmap = {t["task_id"]: t for t in tasks_all[sec]}
        for t in tasks_all[sec]:
            if t.get("target_ast") is not None:
                dom = t["domain"]
                for x, y in t["hidden_eval"]:
                    if clean_eval_ast(dom, t["target_ast"], x) != y:
                        errors.append(f"TRUTH_HID_MISMATCH:{sec}:{t['task_id']}")
                        break
                truth_checked += 1

        for row in rows_all[sec]:
            replayed_rows += 1
            t = tmap[row["task_id"]]
            dom = t["domain"]
            ast = row["ast"]
            if row["ops"] <= 0:
                errors.append(f"INVALID_OPS:{sec}:{row['arm']}:{row['task_id']}")
            if ast is None:
                if row["solved"] or row["fp"]:
                    errors.append(f"NULL_AST_SOLVED:{sec}:{row['arm']}:{row['task_id']}")
            else:
                replayed_accepted += 1
                hid_ok = all(clean_eval_ast(dom, ast, x) == y for x, y in t["hidden_eval"])
                if t.get("noise_regime", "clean") == "clean":
                    vis_ok = all(clean_eval_ast(dom, ast, x) == y for x, y in t["visible"])
                    exp_s = bool(vis_ok and hid_ok)
                else:
                    exp_s = bool(hid_ok)
                exp_fp = not exp_s
                if row["solved"] != exp_s or row["fp"] != exp_fp:
                    errors.append(f"ROW_REPLAY_MISMATCH:{sec}:{row['arm']}:{row['task_id']}")
            if len(errors) >= 20:
                return False, errors

    # Recompute robust Domain-A paired Holm p-values
    by_at: dict[str, dict[str, dict[str, Any]]] = {}
    for r in rows_all["robust_sequences"]:
        by_at.setdefault(r["arm"], {})[r["task_id"]] = r
    pos_tids = [t["task_id"] for t in tasks_all["robust_sequences"] if t["family"] != "R4_NEG_CONTROL"]
    byz_tids = [t["task_id"] for t in tasks_all["robust_sequences"] if t["family"] == "R2_BYZANTINE_20"]
    ns_tids = [t["task_id"] for t in tasks_all["robust_sequences"] if t["family"] == "R3_BOUNDED_NOISE"]
    all_tids = [t["task_id"] for t in tasks_all["robust_sequences"]]

    pvals = {}
    for lbl, a, b, tids in (
        ("byz_CDME32_vs_META3_V1", "CDME32_ROBUST", "META3_V1_PREVGEN", byz_tids),
        ("byz_CDME32_vs_NOISE_ONLY", "CDME32_ROBUST", "O2_NOISE_ONLY", byz_tids),
        ("noise_CDME32_vs_META3_V1", "CDME32_ROBUST", "META3_V1_PREVGEN", ns_tids),
        ("noise_CDME32_vs_BYZ_ONLY", "CDME32_ROBUST", "O2_BYZ_ONLY", ns_tids),
        ("all_CDME32_vs_NONREC_2X", "CDME32_ROBUST", "NONREC_CM_2X", pos_tids),
        ("all_CDME32_vs_NAIVE_L2", "CDME32_ROBUST", "NAIVE_L2", pos_tids),
    ):
        w = sum(1 for tid in tids if by_at[a][tid]["solved"] and not by_at[b][tid]["solved"])
        l = sum(1 for tid in tids if by_at[b][tid]["solved"] and not by_at[a][tid]["solved"])
        pvals[lbl] = sign_test_2s(w, l)
    w_o = sum(1 for tid in all_tids if by_at["CDME32_ROBUST"][tid]["ops"] < by_at["O2_HAND_ROBUST_STATIC"][tid]["ops"])
    l_o = sum(1 for tid in all_tids if by_at["O2_HAND_ROBUST_STATIC"][tid]["ops"] < by_at["CDME32_ROBUST"][tid]["ops"])
    pvals["ops_CDME32_vs_HAND_ROBUST"] = sign_test_2s(w_o, l_o)
    rec_holm = holm_bonferroni(pvals)
    for k, hp in rec_holm.items():
        if abs(res["paired_statistics"][k]["p_holm"] - hp) > 1e-9:
            errors.append(f"HOLM_MISMATCH:{k}")

    # Recompute global CDME-3.2 soundness
    def arm_counts(sec: str, arm: str) -> tuple[int, int]:
        ar = [r for r in rows_all[sec] if r["arm"] == arm]
        return sum(1 for r in ar if r["ast"] is not None), sum(1 for r in ar if r["fp"])

    pairs = [
        arm_counts("clean_sequences", "CDME32_CLEAN"),
        arm_counts("robust_sequences", "CDME32_ROBUST"),
        arm_counts("replication_sequences", "CDME32_ROBUST"),
        arm_counts("protected_graphs", "CDME32_COLD_EVOLVED"),
        arm_counts("protected_matrices", "CDME32_COLD_EVOLVED"),
        arm_counts("protected_strings", "CDME32_COLD_EVOLVED"),
    ]
    g_acc = sum(a for a, _ in pairs)
    g_fp = sum(f for _, f in pairs)
    exp_cp = round(cp_upper(g_fp, g_acc, 0.05), 6)
    if res["global_cdme32_soundness"]["accepted"] != g_acc or res["global_cdme32_soundness"]["fp"] != g_fp:
        errors.append("GLOBAL_SOUNDNESS_MISMATCH")
    if abs(res["global_cdme32_soundness"]["cp95_upper"] - exp_cp) > 1e-5:
        errors.append("CP95_MISMATCH")

    if check_seal and (study_dir / "MERKLE_MANIFEST.json").is_file():
        manifest = json.loads((study_dir / "MERKLE_MANIFEST.json").read_text())
        hashes = []
        for entry in manifest["files"]:
            fp_path = study_dir / entry["path"]
            if not fp_path.is_file():
                errors.append(f"SEAL_MISSING:{entry['path']}")
                continue
            ah = sha256_file(fp_path)
            if ah != entry["sha256"]:
                errors.append(f"SEAL_HASH_MISMATCH:{entry['path']}")
            hashes.append(ah)
        if rfc6962_merkle_root(hashes) != manifest["merkle_root"]:
            errors.append("MERKLE_ROOT_MISMATCH")
        sig_p = study_dir / "MERKLE_MANIFEST.json.sig"
        pub_p = study_dir / "SIGNING_PUBLIC_KEY.pem"
        if sig_p.is_file() and pub_p.is_file():
            ver = subprocess.run(
                ["openssl", "pkeyutl", "-verify", "-pubin", "-inkey", str(pub_p),
                 "-rawin", "-in", str(study_dir / "MERKLE_MANIFEST.json"), "-sigfile", str(sig_p)],
                capture_output=True, text=True,
            )
            if "Signature Verified Successfully" not in (ver.stdout + ver.stderr):
                errors.append("ED25519_SIG_INVALID")
        else:
            errors.append("SEAL_SIG_MISSING")

    if errors:
        return False, errors

    return True, [
        f"replayed_rows: {replayed_rows}",
        f"replayed_accepted_programs: {replayed_accepted}",
        f"truth_checked_tasks: {truth_checked}",
        f"global_cdme32_soundness: {g_fp}/{g_acc} FP (CP95 upper={exp_cp})",
        f"verdict: {res['verdict']} | flags: {res['flags']}",
        "META3_2 VERIFIED",
    ]


def run_tamper_tests(study_dir: pathlib.Path) -> tuple[bool, dict[str, Any]]:
    cases = [
        "T1_PREREG_1BYTE_EDIT",
        "T2_FLIP_SOLVED_FLAG",
        "T3_UNDERREPORT_OPS",
        "T4_CORRUPT_HIDDEN_EVAL",
        "T5_FORGE_EXTERNAL_REPLICATIONS",
        "T6_FORGE_ED25519_SIG",
    ]
    res: dict[str, Any] = {}
    all_caught = True
    for case in cases:
        with tempfile.TemporaryDirectory() as td:
            dst = pathlib.Path(td) / "bundle"
            shutil.copytree(study_dir, dst)
            if case == "T1_PREREG_1BYTE_EDIT":
                p = dst / "META3_2_PREREGISTRATION.json"
                p.write_text(p.read_text() + " ")
            elif case == "T2_FLIP_SOLVED_FLAG":
                p = dst / "META3_2_ROWS.json"
                d = json.loads(p.read_text())
                d["robust_sequences"][0]["solved"] = not d["robust_sequences"][0]["solved"]
                p.write_text(json.dumps(d))
            elif case == "T3_UNDERREPORT_OPS":
                p = dst / "META3_2_ROWS.json"
                d = json.loads(p.read_text())
                d["robust_sequences"][0]["ops"] = 0
                p.write_text(json.dumps(d))
            elif case == "T4_CORRUPT_HIDDEN_EVAL":
                p = dst / "META3_2_TASKS.json"
                d = json.loads(p.read_text())
                d["robust_sequences"][0]["hidden_eval"][0][1] += 1
                p.write_text(json.dumps(d))
            elif case == "T5_FORGE_EXTERNAL_REPLICATIONS":
                p = dst / "META3_2_RESULTS.json"
                d = json.loads(p.read_text())
                d["external_replications"] = 1
                p.write_text(json.dumps(d))
            elif case == "T6_FORGE_ED25519_SIG":
                sp = dst / "MERKLE_MANIFEST.json.sig"
                b = bytearray(sp.read_bytes())
                b[0] ^= 0xFF
                sp.write_bytes(bytes(b))
            ok, errs = verify_bundle(dst, check_seal=True)
            caught = not ok
            if not caught:
                all_caught = False
            res[case] = {"caught": caught, "errors": errs[:3]}
    return all_caught, {"all_caught": all_caught, "caught_count": sum(1 for v in res.values() if v["caught"]), "total": len(cases), "cases": res}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default=str(pathlib.Path(__file__).resolve().parent))
    ap.add_argument("--no-seal", action="store_true")
    ap.add_argument("--tamper-test", action="store_true")
    a = ap.parse_args()
    study_dir = pathlib.Path(a.dir)
    ok, lines = verify_bundle(study_dir, check_seal=not a.no_seal)
    for ln in lines:
        print(ln)
    if not ok:
        return 1
    if a.tamper_test:
        tok, tdata = run_tamper_tests(study_dir)
        print(f"TAMPER_TEST: {tdata['caught_count']}/{tdata['total']} caught (all_caught={tok})")
        return 0 if tok else 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
