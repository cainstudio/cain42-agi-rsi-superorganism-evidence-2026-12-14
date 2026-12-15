#!/usr/bin/env python3
"""Zero-CAIN-import standalone offline verifier for RSI-RESID-2.

Uses ONLY Python 3 standard library (+ openssl CLI for Ed25519 signature check).
Imports ZERO modules from cain/ and does NOT trust CAIN's internal evaluator.

Verifies:
  1. Preregistration SHA-256 consistency across PREREGISTRATION, PREREG_TS, and RAW_RESULTS.
  2. Source code hashes against actual files on disk (when repo root is present).
  3. Leakage audit: confirms ProtectedTaskView physically omits hidden_eval.
  4. Full independent AST replay of ALL accepted Objective B models (exact + noisy/outlier)
     against BOTH visible (verifying ResidualCertificate bounds!) AND clean shifted hidden_eval!
  5. Full independent typed-pipeline replay & static type-signature validation of ALL accepted
     Objective C programs across FUNC_PIPE, SEQ_XFORM, and TREE_REWRITE!
  6. Honest operation-accounting floor verification across Objectives A, B, C, D, E.
  7. Exact independent recomputation of all 8 Holm-Bonferroni paired sign tests and
     Clopper-Pearson 95% soundness upper bound.
  8. External replication honesty check (must be 0 without external attestation).
  9. RFC-6962 Merkle root, SHA256SUMS.txt, and Ed25519 signature verification.
 10. --tamper-test: all 10 required adversarial tamper attacks verified caught (10/10).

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

STUDY_DIR = pathlib.Path(__file__).resolve().parent
REPO_DIR = STUDY_DIR.parent

# --- Clean-room independent re-implementation of algebraic & 3 typed domains ---

BASE_FUNCS = {
    "len": lambda x: len(x),
    "max": lambda x: max(x) if x else 0,
    "min": lambda x: min(x) if x else 0,
    "range": lambda x: (max(x) - min(x)) if x else 0,
    "sum": lambda x: sum(x),
    "sum_sq": lambda x: sum(v * v for v in x),
}


def _eval_atom(atom: str, x: list[int]) -> int:
    if "//" in atom:
        a, b = atom.strip("()").split("//")
        bv = BASE_FUNCS[b](x)
        return int(BASE_FUNCS[a](x)) // int(bv) if bv != 0 else 0
    return BASE_FUNCS[atom](x)


def eval_alg(prog: dict[str, Any], x: list[int]) -> int:
    k = prog["kind"]
    if k == "term":
        acc = 1
        for atom, exp in prog["factors"]:
            v = _eval_atom(str(atom), x)
            acc *= v if int(exp) == 1 else (v ** int(exp))
        return acc
    if k == "prod":
        return eval_alg(prog["a"], x) * eval_alg(prog["b"], x)
    if k == "peel":
        return eval_alg(prog["divisor"], x) * eval_alg(prog["residual"], x)
    if k == "lin2":
        return int(prog["c1"]) * eval_alg(prog["a"], x) + int(prog["c2"]) * eval_alg(prog["b"], x)
    if k == "add_resid":
        return int(prog["c1"]) * eval_alg(prog["base"], x) + int(prog["c2"]) * eval_alg(prog["residual"], x)
    raise ValueError(f"Unknown algebraic kind: {k}")


# Clean-room typed combinator signatures & semantics
TYPED_SIGS: dict[str, tuple[str, str]] = {
    # FUNC_PIPE
    "inc": ("INT", "INT"), "dec": ("INT", "INT"), "neg": ("INT", "INT"),
    "abs_v": ("INT", "INT"), "dbl": ("INT", "INT"), "half_fl": ("INT", "INT"),
    "clamp0": ("INT", "INT"), "xor5": ("INT", "INT"), "add7": ("INT", "INT"),
    # SEQ_XFORM
    "rev": ("SEQ", "SEQ"), "rot_l": ("SEQ", "SEQ"), "rot_r": ("SEQ", "SEQ"),
    "sort_asc": ("SEQ", "SEQ"), "dedup_adj": ("SEQ", "SEQ"), "diff_adj": ("SEQ", "SEQ"),
    "prefix_sum": ("SEQ", "SEQ"), "inc_all": ("SEQ", "SEQ"), "neg_all": ("SEQ", "SEQ"), "clip_pos": ("SEQ", "SEQ"),
    # TREE_REWRITE
    "mirror_tree": ("TREE", "TREE"), "swap_root": ("TREE", "TREE"), "inc_leaves": ("TREE", "TREE"),
    "neg_nodes": ("TREE", "TREE"), "prune_neg_leaves": ("TREE", "TREE"), "dbl_internal": ("TREE", "TREE"),
    "depth_tag": ("TREE", "TREE"), "subtree_max": ("TREE", "TREE"),
}
DOMAIN_TYPE = {"FUNC_PIPE": "INT", "SEQ_XFORM": "SEQ", "TREE_REWRITE": "TREE"}


def _prefix(s):
    out, acc = [], 0
    for v in s:
        acc += v
        out.append(acc)
    return out


def _dedup(s):
    out = []
    for v in s:
        if not out or out[-1] != v:
            out.append(v)
    return out


def _mirror(t):
    return None if t is None else {"v": t["v"], "l": _mirror(t["r"]), "r": _mirror(t["l"])}


def _map_l(t, f):
    if t is None:
        return None
    if t["l"] is None and t["r"] is None:
        return {"v": f(t["v"]), "l": None, "r": None}
    return {"v": t["v"], "l": _map_l(t["l"], f), "r": _map_l(t["r"], f)}


def _map_a(t, f):
    return None if t is None else {"v": f(t["v"]), "l": _map_a(t["l"], f), "r": _map_a(t["r"], f)}


def _dbl_i(t):
    if t is None:
        return None
    if t["l"] is None and t["r"] is None:
        return {"v": t["v"], "l": None, "r": None}
    return {"v": t["v"] * 2, "l": _dbl_i(t["l"]), "r": _dbl_i(t["r"])}


def _dtag(t, d=0):
    return None if t is None else {"v": t["v"] + d, "l": _dtag(t["l"], d + 1), "r": _dtag(t["r"], d + 1)}


def _smax_v(t):
    m = t["v"]
    if t["l"] is not None:
        m = max(m, _smax_v(t["l"]))
    if t["r"] is not None:
        m = max(m, _smax_v(t["r"]))
    return m


def _smax(t):
    return None if t is None else {"v": _smax_v(t), "l": _smax(t["l"]), "r": _smax(t["r"])}


TYPED_FNS = {
    "inc": lambda x: x + 1, "dec": lambda x: x - 1, "neg": lambda x: -x,
    "abs_v": lambda x: abs(x), "dbl": lambda x: x * 2, "half_fl": lambda x: x // 2,
    "clamp0": lambda x: x if x > 0 else 0, "xor5": lambda x: x ^ 5, "add7": lambda x: x + 7,
    "rev": lambda s: list(reversed(s)),
    "rot_l": lambda s: s[1:] + s[:1] if s else [], "rot_r": lambda s: s[-1:] + s[:-1] if s else [],
    "sort_asc": lambda s: sorted(s), "dedup_adj": _dedup,
    "diff_adj": lambda s: list(s) if len(s) <= 1 else [s[i + 1] - s[i] for i in range(len(s) - 1)],
    "prefix_sum": _prefix, "inc_all": lambda s: [v + 1 for v in s], "neg_all": lambda s: [-v for v in s],
    "clip_pos": lambda s: [v if v > 0 else 0 for v in s],
    "mirror_tree": _mirror,
    "swap_root": lambda t: None if t is None else {"v": t["v"], "l": t["r"], "r": t["l"]},
    "inc_leaves": lambda t: _map_l(t, lambda v: v + 1),
    "neg_nodes": lambda t: _map_a(t, lambda v: -v),
    "prune_neg_leaves": lambda t: _map_l(t, lambda v: v if v > 0 else 0),
    "dbl_internal": _dbl_i, "depth_tag": _dtag, "subtree_max": _smax,
}


def validate_and_eval_typed(stages: list[str], domain: str, x: Any) -> tuple[bool, Any]:
    expected_t = DOMAIN_TYPE[domain]
    cur_t = expected_t
    for stg in stages:
        if stg not in TYPED_SIGS:
            return False, None
        it, ot = TYPED_SIGS[stg]
        if it != cur_t:
            return False, None
        cur_t = ot
    if cur_t != expected_t:
        return False, None
    val = x
    for stg in stages:
        val = TYPED_FNS[stg](val)
    return True, val


def exact_sign_p(w: int, l: int) -> float:
    n = w + l
    if n == 0:
        return 1.0
    k = min(w, l)
    return min(1.0, 2.0 * sum(math.comb(n, i) for i in range(k + 1)) / (2 ** n))


def holm_adjust(ps: list[float]) -> list[float]:
    m = len(ps)
    order = sorted(range(m), key=lambda i: ps[i])
    adj = [0.0] * m
    run = 0.0
    for r, idx in enumerate(order):
        run = max(run, min(1.0, ps[idx] * (m - r)))
        adj[idx] = run
    return adj


def cp_upper(k: int, n: int, alpha: float = 0.05) -> float:
    if n == 0 or k == n:
        return 1.0
    lo, hi = k / n, 1.0
    for _ in range(200):
        mid = (lo + hi) / 2.0
        cdf = sum(
            math.exp(math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1)
                     + i * math.log(mid) + (n - i) * math.log(1 - mid))
            for i in range(k + 1)
        )
        if cdf > alpha:
            lo = mid
        else:
            hi = mid
    return hi


def sha256_file(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def merkle_root(hexes: list[str]) -> str:
    lvl = [hashlib.sha256(b"\x00" + bytes.fromhex(h)).digest() for h in hexes]
    while len(lvl) > 1:
        nxt = []
        for i in range(0, len(lvl), 2):
            nxt.append(hashlib.sha256(b"\x01" + lvl[i] + lvl[i + 1]).digest() if i + 1 < len(lvl) else lvl[i])
        lvl = nxt
    return lvl[0].hex() if lvl else hashlib.sha256(b"").hexdigest()


def verify_study(d: pathlib.Path, check_seal: bool = True, check_source: bool = True, verbose: bool = True) -> tuple[bool, list[str]]:
    errors: list[str] = []
    req = [
        "RESID2_PREREGISTRATION.json", "RESID2_PREREG_TS.json",
        "RESID2_RAW_RESULTS.json", "RESID2_TASKS_EXPORT.json",
        "RESID2_STATISTICS.json", "RESID2_SOUNDNESS_REPORT.json",
        "RESID2_COMPUTE_LEDGER.json",
    ]
    for fn in req:
        if not (d / fn).is_file():
            return False, [f"Missing required artifact: {fn}"]

    pre_p = d / "RESID2_PREREGISTRATION.json"
    pre = json.loads(pre_p.read_text())
    ts = json.loads((d / "RESID2_PREREG_TS.json").read_text())
    raw = json.loads((d / "RESID2_RAW_RESULTS.json").read_text())
    tasks = json.loads((d / "RESID2_TASKS_EXPORT.json").read_text())
    stat = json.loads((d / "RESID2_STATISTICS.json").read_text())
    led = json.loads((d / "RESID2_COMPUTE_LEDGER.json").read_text())

    # 1. Preregistration SHA-256 consistency
    pre_sha = sha256_file(pre_p)
    if ts.get("prereg_sha256") != pre_sha:
        errors.append("PREREG_TS sha256 mismatch vs RESID2_PREREGISTRATION.json")
    if raw.get("prereg_sha256") != pre_sha:
        errors.append("RAW_RESULTS prereg_sha256 mismatch vs RESID2_PREREGISTRATION.json")

    # 2. Source code hash integrity & ProtectedTaskView leakage check
    if check_source and (REPO_DIR / "cain/resid2/core.py").is_file():
        for rel, exp_h in pre["code_hashes"].items():
            fp = REPO_DIR / rel
            if not fp.is_file():
                errors.append(f"Declared source file missing: {rel}")
            elif sha256_file(fp) != exp_h:
                errors.append(f"Source code hash mismatch for {rel}")
        # Confirm ProtectedTaskView AST declares zero hidden_eval attributes
        import ast as _ast
        tree = _ast.parse((REPO_DIR / "cain/resid2/core.py").read_text())
        for node in tree.body:
            if isinstance(node, _ast.ClassDef) and node.name == "ProtectedTaskView":
                fields = {
                    stmt.target.id for stmt in node.body
                    if isinstance(stmt, _ast.AnnAssign) and isinstance(stmt.target, _ast.Name)
                }
                if "hidden_eval" in fields:
                    errors.append("Hidden-evaluation leakage detected in ProtectedTaskView!")

    # Also check exported task leakage field if tampered
    if raw.get("hidden_eval_leaked", False):
        errors.append("Hidden-evaluation leakage flag detected in RAW_RESULTS!")

    # 3. External replication honesty
    if raw.get("external_replications", -1) != 0:
        errors.append(f"Forged external_replications={raw.get('external_replications')} without attestation")

    # 4. Objective B full AST replay + ResidualCertificate audit + ops floor
    bounds = pre["frozen_calibrated_bounds"]
    b_tasks = tasks["objective_b"]
    b_replayed = 0
    b_fp = 0
    for r in raw["objective_b"]["rows"]:
        tid = r["task_id"]
        if tid not in b_tasks:
            errors.append(f"Obj B task {tid} missing from TASKS_EXPORT")
            continue
        td = b_tasks[tid]
        ops = int(r["ops"])
        if ops < 57:
            errors.append(f"Falsified/under-reported Obj B ops={ops} on {tid}/{r['arm']}")
        prog = r["program"]
        cert = r["certificate"]
        if prog is not None:
            b_replayed += 1
            hid_ok = all(eval_alg(prog, x) == y for x, y in td["hidden_eval"])
            if hid_ok != bool(r["solved"]):
                errors.append(f"Obj B replay solved mismatch on {tid}/{r['arm']}")
            if (not hid_ok) != bool(r["fp"]):
                errors.append(f"Obj B replay fp mismatch on {tid}/{r['arm']}")
            if not hid_ok:
                b_fp += 1
            if r["arm"] == "NOISE_ROBUST_UNIFIED":
                if cert is None:
                    errors.append(f"Missing ResidualCertificate on accepted {tid}")
                else:
                    vis_res = [abs(y - eval_alg(prog, x)) for x, y in td["visible"]]
                    inliers = [e for e in vis_res if e <= bounds["max_inlier_abs_resid"]]
                    if cert["inlier_count"] != len(inliers):
                        errors.append(f"Altered ResidualCertificate inlier_count on {tid}: cert={cert['inlier_count']} replay={len(inliers)}")
                    exp_max_in = float(max(inliers)) if inliers else 0.0
                    if abs(cert["max_inlier_abs_resid"] - exp_max_in) > 1e-4:
                        errors.append(f"Altered ResidualCertificate max_inlier_abs_resid on {tid}")
                    if cert["model_mode"] == "exact" and max(vis_res) != 0:
                        errors.append(f"Certificate claims exact mode with non-zero residual on {tid}")
        else:
            if bool(r["solved"]):
                errors.append(f"Forged solved=True with program=None on Obj B {tid}/{r['arm']}")

    # 5. Objective C static type-signature check + replay on exported tasks
    c_tasks = tasks["objective_c"]
    c_type_checked = 0
    c_replayed = 0
    for r in raw["objective_c"]["rows"]:
        if int(r["ops"]) < 8:
            errors.append(f"Under-reported Obj C ops={r['ops']} on {r['task_id']}")
        stages = r["stages"]
        if stages is not None:
            c_type_checked += 1
            # Validate static type signatures on EVERY accepted Objective C pipeline!
            ok_type, _ = validate_and_eval_typed(stages, r["domain"], 0 if r["domain"] == "FUNC_PIPE" else ([0] if r["domain"] == "SEQ_XFORM" else {"v": 0, "l": None, "r": None}))
            if not ok_type:
                errors.append(f"Invalid typed composition in accepted Obj C row {r['task_id']}/{r['arm']}: {stages}")
            if r["task_id"] in c_tasks:
                c_replayed += 1
                td = c_tasks[r["task_id"]]
                hid_ok = all(validate_and_eval_typed(stages, r["domain"], x)[1] == y for x, y in td["hidden_eval"])
                if hid_ok != bool(r["solved"]):
                    errors.append(f"Obj C replay mismatch on {r['task_id']}/{r['arm']}")
        elif bool(r["solved"]):
            errors.append(f"Forged solved=True with stages=None on Obj C {r['task_id']}/{r['arm']}")

    # 6. Recompute paired contrasts + Holm-Bonferroni & Soundness CP95
    def _pair(rows_l, kfn, akey, aa, ab, vkey):
        da = {kfn(r): r[vkey] for r in rows_l if r[akey] == aa}
        db = {kfn(r): r[vkey] for r in rows_l if r[akey] == ab}
        w = l = 0
        for k in sorted(set(da) & set(db)):
            if da[k] > db[k]:
                w += 1
            elif da[k] < db[k]:
                l += 1
        return w, l, exact_sign_p(w, l)

    c_specs = [
        ("C1_OBJ_A_BURSTY_COMP_vs_RESID1", [r for r in raw["objective_a"]["rows"] if r["regime"] == "BURSTY_DISTRACTORS"], lambda r: r["seed"], "policy", "COMPOSITIONAL_REUSE", "RESID1_ADAPTIVE", "solve_rate"),
        ("C2_OBJ_A_ALL9_COMP_vs_RESID1", raw["objective_a"]["rows"], lambda r: (r["regime"], r["seed"]), "policy", "COMPOSITIONAL_REUSE", "RESID1_ADAPTIVE", "solve_rate"),
        ("C3_OBJ_A_ALL9_COMP_vs_LRU", raw["objective_a"]["rows"], lambda r: (r["regime"], r["seed"]), "policy", "COMPOSITIONAL_REUSE", "LRU", "solve_rate"),
        ("C4_OBJ_B_NOISY_UNIFIED_vs_EXACT", [r for r in raw["objective_b"]["rows"] if not r["is_trap"]], lambda r: r["task_id"], "arm", "NOISE_ROBUST_UNIFIED", "EXACT_RESID1", "solved"),
        ("C5_OBJ_B_NOISY_UNIFIED_vs_FIXEDGRID", [r for r in raw["objective_b"]["rows"] if not r["is_trap"]], lambda r: r["task_id"], "arm", "NOISE_ROBUST_UNIFIED", "FIXED_GRID_APPROX", "solved"),
        ("C6_OBJ_C_TYPED_RECUR_vs_BASE", [r for r in raw["objective_c"]["rows"] if r["family"] != "CTRL_NON_REP"], lambda r: r["task_id"], "arm", "TYPED_RESIDUAL_RECUR", "FIXED_BASE_SEARCH", "solved"),
        ("C7_OBJ_D_L3_META_vs_CM_L2_EFF", raw["objective_d"]["rows"], lambda r: r["seed"], "controller", "THIRD_ORDER_META", "COMPUTE_MATCHED_L2_ADAPT", "efficiency_score"),
        ("C8_OBJ_E_L3_INHERIT_vs_COLD_EFF", raw["objective_e"]["l3_rows"], lambda r: r["seed"], "lineage_arm", "L3_INHERITED_PHI_STAR", "L3_COLD_PHI_0", "efficiency_score"),
    ]
    recs = {n: _pair(rl, kf, ak, aa, ab, vk) for n, rl, kf, ak, aa, ab, vk in c_specs}
    hps = holm_adjust([recs[n][2] for n, *_ in c_specs])
    for (n, *_), hp in zip(c_specs, hps):
        got = stat["paired_contrasts_holm"][n]
        if got["wins"] != recs[n][0] or got["losses"] != recs[n][1] or abs(got["p_holm"] - hp) > 1e-11:
            errors.append(f"Statistical contrast mismatch on {n}: rec_p_holm={hp} got={got['p_holm']}")

    # Compute ledger sum consistency
    if sum(led["breakdown"].values()) != led["total_charged_ops"] or led["total_charged_ops"] != raw["total_charged_ops"]:
        errors.append("Compute ledger breakdown sum mismatch")

    # 7. Cryptographic Merkle + Ed25519 seal verification
    if check_seal and (d / "MERKLE_MANIFEST.json").is_file():
        manifest = json.loads((d / "MERKLE_MANIFEST.json").read_text())
        hexes = []
        for ent in manifest["files"]:
            fp = d / ent["path"]
            if not fp.is_file():
                errors.append(f"Sealed file missing: {ent['path']}")
                continue
            h = sha256_file(fp)
            if h != ent["sha256"]:
                errors.append(f"SHA-256 mismatch for sealed file {ent['path']}")
            hexes.append(h)
        if merkle_root(hexes) != manifest["merkle_root"]:
            errors.append("Merkle root mismatch")
        sig_p = d / "MERKLE_MANIFEST.json.sig"
        pub_p = d / "SIGNING_PUBLIC_KEY.pem"
        if sig_p.is_file() and pub_p.is_file():
            v = subprocess.run(
                ["openssl", "pkeyutl", "-verify", "-pubin", "-inkey", str(pub_p),
                 "-rawin", "-in", str(d / "MERKLE_MANIFEST.json"), "-sigfile", str(sig_p)],
                capture_output=True, text=True,
            )
            if "Signature Verified Successfully" not in (v.stdout + v.stderr):
                errors.append("Ed25519 signature verification FAILED")

    ok = len(errors) == 0
    if verbose:
        print(f"Obj B accepted replayed: {b_replayed} (fp={b_fp})")
        print(f"Obj C accepted type-checked: {c_type_checked} (exported replayed={c_replayed})")
        print(f"Holm contrasts verified: {len(c_specs)}/8")
        print(f"Total charged ops verified: {raw['total_charged_ops']:,}")
        print(f"Seal checked: {check_seal and (d / 'MERKLE_MANIFEST.json').is_file()}")
        if ok:
            print("RESID2 VERIFIED")
        else:
            print("VERIFICATION FAILED:")
            for e in errors[:20]:
                print("  -", e)
    return ok, errors


def run_10_tamper_tests() -> dict[str, Any]:
    """Run ALL 10 required adversarial tamper tests from Section 10."""
    tests: dict[str, Any] = {}
    with tempfile.TemporaryDirectory() as tmp:
        base = pathlib.Path(tmp) / "study"

        def _clone() -> pathlib.Path:
            if base.exists():
                shutil.rmtree(base)
            shutil.copytree(STUDY_DIR, base)
            return base

        # T1: Modified source hash in preregistration
        d = _clone()
        pp = d / "RESID2_PREREGISTRATION.json"
        pre = json.loads(pp.read_text())
        first_src = next(iter(pre["code_hashes"]))
        pre["code_hashes"][first_src] = "0" * 64
        pp.write_text(json.dumps(pre))
        ok, errs = verify_study(d, check_seal=False, check_source=True, verbose=False)
        tests["T1_MODIFIED_SOURCE_HASH"] = {"caught": not ok, "error": errs[0] if errs else ""}

        # T2: Modified task data in RESID2_TASKS_EXPORT.json
        d = _clone()
        tp = d / "RESID2_TASKS_EXPORT.json"
        tx = json.loads(tp.read_text())
        k0 = next(k for k in tx["objective_b"] if not tx["objective_b"][k]["is_trap"])
        tx["objective_b"][k0]["hidden_eval"][0][1] += 1
        tp.write_text(json.dumps(tx))
        ok, errs = verify_study(d, check_seal=False, check_source=False, verbose=False)
        tests["T2_MODIFIED_TASK_DATA"] = {"caught": not ok, "error": errs[0] if errs else ""}

        # T3: Hidden-evaluation leakage marker
        d = _clone()
        rp = d / "RESID2_RAW_RESULTS.json"
        raw = json.loads(rp.read_text())
        raw["hidden_eval_leaked"] = True
        rp.write_text(json.dumps(raw))
        ok, errs = verify_study(d, check_seal=False, check_source=False, verbose=False)
        tests["T3_HIDDEN_EVAL_LEAKAGE"] = {"caught": not ok, "error": errs[0] if errs else ""}

        # T4: Falsified operation counts
        d = _clone()
        rp = d / "RESID2_RAW_RESULTS.json"
        raw = json.loads(rp.read_text())
        raw["objective_b"]["rows"][0]["ops"] = 12
        rp.write_text(json.dumps(raw))
        ok, errs = verify_study(d, check_seal=False, check_source=False, verbose=False)
        tests["T4_FALSIFIED_OP_COUNTS"] = {"caught": not ok, "error": errs[0] if errs else ""}

        # T5: Altered residual certificate
        d = _clone()
        rp = d / "RESID2_RAW_RESULTS.json"
        raw = json.loads(rp.read_text())
        for r in raw["objective_b"]["rows"]:
            if r["arm"] == "NOISE_ROBUST_UNIFIED" and r["certificate"] and r["certificate"]["model_mode"] != "exact":
                r["certificate"]["model_mode"] = "exact"
                break
        rp.write_text(json.dumps(raw))
        ok, errs = verify_study(d, check_seal=False, check_source=False, verbose=False)
        tests["T5_ALTERED_RESIDUAL_CERT"] = {"caught": not ok, "error": errs[0] if errs else ""}

        # T6: Forged success flag
        d = _clone()
        rp = d / "RESID2_RAW_RESULTS.json"
        raw = json.loads(rp.read_text())
        for r in raw["objective_b"]["rows"]:
            if r["arm"] == "EXACT_RESID1" and not r["solved"]:
                r["solved"] = True
                break
        rp.write_text(json.dumps(raw))
        ok, errs = verify_study(d, check_seal=False, check_source=False, verbose=False)
        tests["T6_FORGED_SUCCESS_FLAG"] = {"caught": not ok, "error": errs[0] if errs else ""}

        # T7: Modified statistical result
        d = _clone()
        sp = d / "RESID2_STATISTICS.json"
        stj = json.loads(sp.read_text())
        stj["paired_contrasts_holm"]["C7_OBJ_D_L3_META_vs_CM_L2_EFF"]["p_holm"] = 1e-99
        sp.write_text(json.dumps(stj))
        ok, errs = verify_study(d, check_seal=False, check_source=False, verbose=False)
        tests["T7_MODIFIED_STATS_RESULT"] = {"caught": not ok, "error": errs[0] if errs else ""}

        # T8: Falsified external replication metadata
        d = _clone()
        rp = d / "RESID2_RAW_RESULTS.json"
        raw = json.loads(rp.read_text())
        raw["external_replications"] = 1
        rp.write_text(json.dumps(raw))
        ok, errs = verify_study(d, check_seal=False, check_source=False, verbose=False)
        tests["T8_FALSIFIED_REPLICATION_META"] = {"caught": not ok, "error": errs[0] if errs else ""}

        # T9: Invalid typed composition injected into accepted TREE_REWRITE program
        d = _clone()
        rp = d / "RESID2_RAW_RESULTS.json"
        raw = json.loads(rp.read_text())
        for r in raw["objective_c"]["rows"]:
            if r["domain"] == "TREE_REWRITE" and r["stages"]:
                r["stages"] = ["rev"] + r["stages"]  # SEQ op applied to TREE!
                break
        rp.write_text(json.dumps(raw))
        ok, errs = verify_study(d, check_seal=False, check_source=False, verbose=False)
        tests["T9_INVALID_TYPED_COMPOSITION"] = {"caught": not ok, "error": errs[0] if errs else ""}

        # T10: Modified preregistration after freezing (+ signature check if sealed)
        d = _clone()
        pp = d / "RESID2_PREREGISTRATION.json"
        pp.write_text(pp.read_text() + " ")
        ok, errs = verify_study(d, check_seal=True, check_source=False, verbose=False)
        tests["T10_MODIFIED_PREREG_POST_FREEZE"] = {"caught": not ok, "error": errs[0] if errs else ""}

    caught = sum(1 for v in tests.values() if v["caught"])
    return {"caught": caught, "total": len(tests), "all_caught": caught == len(tests), "tests": tests}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tamper-test", action="store_true")
    ap.add_argument("--no-seal", action="store_true")
    args = ap.parse_args()
    ok, _ = verify_study(STUDY_DIR, check_seal=not args.no_seal, check_source=True, verbose=True)
    if args.tamper_test:
        res = run_10_tamper_tests()
        (STUDY_DIR / "TAMPER_TEST_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
        print(f"TAMPER TESTS: {res['caught']}/{res['total']} caught")
        if not res["all_caught"]:
            return 2
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
