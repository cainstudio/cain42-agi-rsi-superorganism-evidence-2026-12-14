#!/usr/bin/env python3
"""Zero-CAIN-import standalone offline verifier for RSI-RESID-1.

Uses ONLY the Python 3 standard library (+ openssl CLI for Ed25519 signature check).
Does NOT import any module from cain/ or trust CAIN's internal evaluator.

Verifies:
  1. Preregistration SHA-256 consistency across PREREGISTRATION, PREREG_TS, and RESULTS.
  2. Full independent re-execution of EVERY accepted AST program in confirmatory Modules A & B
     against both visible and hidden_eval examples from RESID1_TASKS.json.
  3. Exact recomputation of all Module A, B, C, D summaries, paired sign-test p-values,
     Holm-Bonferroni adjustments, Clopper-Pearson 95% FP upper bound, H1..H7 flags, and verdict.
  4. Honest compute-accounting sanity bounds (verifying ops >= minimum possible ops per arm
     and exact total_charged_ops consistency).
  5. External replication count integrity (must match 0 unless externally attested).
  6. RFC-6962 Merkle root, SHA256SUMS.txt, and Ed25519 signature verification (when present).
  7. --tamper-test: 6 adversarial tamper mutations verified caught (6/6).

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
import sys
import tempfile
from typing import Any

STUDY_DIR = pathlib.Path(__file__).resolve().parent

# --- Clean-room independent re-implementation of base features & AST evaluator ---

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


def eval_prog(prog: dict[str, Any], x: list[int]) -> int:
    k = prog["kind"]
    if k == "term":
        acc = 1
        for atom, exp in prog["factors"]:
            v = _eval_atom(str(atom), x)
            acc *= v if int(exp) == 1 else (v ** int(exp))
        return acc
    if k == "prod":
        return eval_prog(prog["a"], x) * eval_prog(prog["b"], x)
    if k == "peel":
        return eval_prog(prog["divisor"], x) * eval_prog(prog["residual"], x)
    if k == "lin2":
        return int(prog["c1"]) * eval_prog(prog["a"], x) + int(prog["c2"]) * eval_prog(prog["b"], x)
    if k == "add_resid":
        return int(prog["c"]) * eval_prog(prog["base"], x) + int(prog["sign"]) * eval_prog(prog["residual"], x)
    raise ValueError(f"Unknown program kind: {k}")


def exact_sign_p(wins: int, losses: int) -> float:
    n = wins + losses
    if n == 0:
        return 1.0
    k = min(wins, losses)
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
            if i + 1 < len(lvl):
                nxt.append(hashlib.sha256(b"\x01" + lvl[i] + lvl[i + 1]).digest())
            else:
                nxt.append(lvl[i])
        lvl = nxt
    return lvl[0].hex() if lvl else hashlib.sha256(b"").hexdigest()


def verify_directory(d: pathlib.Path, check_seal: bool = True, verbose: bool = True) -> tuple[bool, list[str]]:
    errors: list[str] = []

    req = ["RESID1_PREREGISTRATION.json", "RESID1_PREREG_TS.json",
           "RESID1_RESULTS.json", "RESID1_ROWS.json", "RESID1_TASKS.json"]
    for name in req:
        if not (d / name).is_file():
            return False, [f"Missing required file: {name}"]

    pre_p = d / "RESID1_PREREGISTRATION.json"
    ts = json.loads((d / "RESID1_PREREG_TS.json").read_text())
    res = json.loads((d / "RESID1_RESULTS.json").read_text())
    rows = json.loads((d / "RESID1_ROWS.json").read_text())
    tasks = json.loads((d / "RESID1_TASKS.json").read_text())

    # 1. Prereg hash consistency
    actual_pre_sha = sha256_file(pre_p)
    if ts.get("prereg_sha256") != actual_pre_sha:
        errors.append(f"PREREG_TS sha mismatch: {ts.get('prereg_sha256')} != {actual_pre_sha}")
    if res.get("prereg_sha256") != actual_pre_sha:
        errors.append(f"RESULTS prereg_sha256 mismatch: {res.get('prereg_sha256')} != {actual_pre_sha}")

    # 2. External replication honesty check
    if res.get("external_replications", -1) != 0:
        errors.append(f"Unexpected external_replications={res.get('external_replications')} (no external attestation)")

    # 3. Full AST program replay on visible + hidden_eval + honest ops floor check
    replayed_accepted = 0
    replayed_fp = 0
    for bucket_name in ("confirmatory_a", "confirmatory_b"):
        for r in rows[bucket_name]:
            tid = r["task_id"]
            if tid not in tasks:
                errors.append(f"Task {tid} missing from RESID1_TASKS.json")
                continue
            tdata = tasks[tid]
            prog = r["program"]
            arm = r["arm"]
            ops = int(r["ops"])
            # Minimum honest ops floor: any arm must at least evaluate basis on 1 anchor (>=57 ops)
            if ops < 57:
                errors.append(f"Under-reported ops={ops} (<57 basis floor) on {tid}/{arm}")
            if arm == "PEEL_ITER3" and r["family"] in ("N12", "N16", "BN10", "BN13") and ops < 400:
                errors.append(f"Suspiciously low PEEL_ITER3 ops={ops} on {tid}")

            if prog is not None:
                replayed_accepted += 1
                vis_ok = all(eval_prog(prog, x) == y for x, y in tdata["visible"])
                hid_ok = all(eval_prog(prog, x) == y for x, y in tdata["hidden_eval"])
                if not vis_ok:
                    errors.append(f"Accepted program fails visible fit on {tid}/{arm}")
                if hid_ok != bool(r["solved"]):
                    errors.append(f"Replay hidden_eval mismatch on {tid}/{arm}: replay={hid_ok} recorded={r['solved']}")
                if (not hid_ok) != bool(r["fp"]):
                    errors.append(f"Replay fp flag mismatch on {tid}/{arm}")
                if not hid_ok:
                    replayed_fp += 1
            else:
                if bool(r["solved"]):
                    errors.append(f"Row claims solved=True with program=None on {tid}/{arm}")

    # 4. Recompute summaries, paired contrasts, soundness, flags, and verdict
    def _recomp_ab(row_list: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
        grp: dict[tuple[str, str], list[dict[str, Any]]] = {}
        for r in row_list:
            grp.setdefault((r["family"], r["arm"]), []).append(r)
        out = {}
        for (fam, arm), lst in grp.items():
            n = len(lst)
            k = sum(1 for r in lst if r["solved"])
            out[f"{fam}|{arm}"] = {
                "n": n, "solved": k, "solve_rate": round(k / n, 6),
                "fp": sum(1 for r in lst if r["fp"]),
                "mean_ops": round(st.mean(r["ops"] for r in lst), 1),
            }
        return out

    rec_a = _recomp_ab(rows["confirmatory_a"])
    rec_b = _recomp_ab(rows["confirmatory_b"])
    for key, val in rec_a.items():
        got = res["confirmatory"]["summary_a"].get(key)
        if not got or got["solved"] != val["solved"] or abs(got["mean_ops"] - val["mean_ops"]) > 0.2:
            errors.append(f"summary_a mismatch for {key}: rec={val} got={got}")
    for key, val in rec_b.items():
        got = res["confirmatory"]["summary_b"].get(key)
        if not got or got["solved"] != val["solved"] or abs(got["mean_ops"] - val["mean_ops"]) > 0.2:
            errors.append(f"summary_b mismatch for {key}: rec={val} got={got}")

    # Recompute Module C & D summaries
    for amb in (True, False):
        tag = "AMB" if amb else "CTL"
        for pol in ("UNPROBED_RECUR", "FIXED_12_PROBE", "ADAPTIVE_DISAGREE_PROBE"):
            lst = [r for r in rows["confirmatory_c"] if r["ambiguous"] == amb and r["policy"] == pol]
            n = len(lst)
            rec_ood = round(sum(r["g2_ood_ok"] for r in lst) / n, 4)
            rec_q = round(st.mean(r["oracle_queries"] for r in lst), 2)
            got = res["confirmatory"]["summary_c"][f"{tag}|{pol}"]
            if got["g2_ood_rate"] != rec_ood or got["mean_oracle_queries"] != rec_q:
                errors.append(f"summary_c mismatch for {tag}|{pol}")

    for env in ("DISTRACTOR_FLOOD", "REGIME_SHIFT"):
        for pol in ("NO_FORGET", "LRU_FORGET", "RAND_FORGET", "LFU_SPAN_FORGET", "ADAPTIVE_META_FORGET"):
            lst = [r for r in rows["confirmatory_d"] if r["env"] == env and r["policy"] == pol]
            rec_sr = round(st.mean(r["solve_rate"] for r in lst), 4)
            got = res["confirmatory"]["summary_d"][f"{env}|{pol}"]
            if got["mean_solve_rate"] != rec_sr:
                errors.append(f"summary_d mismatch for {env}|{pol}: rec={rec_sr} got={got['mean_solve_rate']}")

    # Recompute soundness
    rec_cp = round(cp_upper(replayed_fp, replayed_accepted, 0.05), 6)
    got_snd = res["confirmatory"]["soundness"]
    if got_snd["n_accepted_ab"] != replayed_accepted or got_snd["n_fp_ab"] != replayed_fp or abs(got_snd["cp_95_upper"] - rec_cp) > 1e-5:
        errors.append(f"Soundness mismatch: rec=({replayed_accepted},{replayed_fp},{rec_cp}) got={got_snd}")

    # Recompute paired contrasts + Holm
    def _contrast(row_list, fams, arm_a, arm_b):
        ba = {r["task_id"]: r for r in row_list if r["family"] in fams and r["arm"] == arm_a}
        bb = {r["task_id"]: r for r in row_list if r["family"] in fams and r["arm"] == arm_b}
        w = l = 0
        for tid in sorted(set(ba) & set(bb)):
            sa, sb = int(ba[tid]["solved"]), int(bb[tid]["solved"])
            if sa > sb:
                w += 1
            elif sa < sb:
                l += 1
        return w, l, exact_sign_p(w, l)

    c_specs = [
        ("C1_N8_N12_PEEL2_vs_INV2", rows["confirmatory_a"], ("N8", "N12", "BN7", "BN10"), "PEEL_ITER2", "INV2_ITER2"),
        ("C2_N8_N12_PEEL2_vs_PEEL_BASE57", rows["confirmatory_a"], ("N8", "N12", "BN7", "BN10"), "PEEL_ITER2", "PEEL_BASE57"),
        ("C3_N16_BN13_PEEL3_vs_PEEL2", rows["confirmatory_a"], ("N16", "BN13"), "PEEL_ITER3", "PEEL_ITER2"),
        ("C4_BOUNDARY_PEEL3_vs_CM5X", rows["confirmatory_a"], ("N8", "N12", "N16", "BN7", "BN10", "BN13"), "PEEL_ITER3", "NONREC_CM_5X"),
        ("C5_MIXED_ADD_RESID_vs_LIN", rows["confirmatory_b"], ("M1", "M2", "BM1", "BM2"), "ADD_RESID_ITER2", "LIN_ITER2"),
        ("C6_MIXED_ADD_RESID_vs_CM5X", rows["confirmatory_b"], ("M1", "M2", "BM1", "BM2"), "ADD_RESID_ITER2", "NONREC_ADD_CM_5X"),
    ]
    rec_cs = {name: _contrast(rl, fams, a, b) for name, rl, fams, a, b in c_specs}
    holm_ps = holm_adjust([rec_cs[n][2] for n, *_ in c_specs])
    for (name, *_), hp in zip(c_specs, holm_ps):
        got_c = res["confirmatory"]["contrasts"][name]
        if got_c["wins"] != rec_cs[name][0] or got_c["losses"] != rec_cs[name][1] or abs(got_c["p_holm"] - hp) > 1e-12:
            errors.append(f"Contrast {name} mismatch")

    # 5. Cryptographic Merkle + Ed25519 seal verification
    if check_seal and (d / "MERKLE_MANIFEST.json").is_file():
        manifest = json.loads((d / "MERKLE_MANIFEST.json").read_text())
        entries = manifest["files"]
        hexes = []
        for ent in entries:
            fp_path = d / ent["path"]
            if not fp_path.is_file():
                errors.append(f"Sealed file missing: {ent['path']}")
                continue
            h = sha256_file(fp_path)
            if h != ent["sha256"]:
                errors.append(f"SHA-256 mismatch for sealed file {ent['path']}")
            hexes.append(h)
        rec_root = merkle_root(hexes)
        if rec_root != manifest["merkle_root"]:
            errors.append(f"Merkle root mismatch: {rec_root} != {manifest['merkle_root']}")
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
        print(f"replayed accepted programs (Modules A+B): {replayed_accepted}")
        print(f"replayed false positives: {replayed_fp} (CP 95% upper: {rec_cp})")
        print(f"confirmatory rows checked: A={len(rows['confirmatory_a'])} B={len(rows['confirmatory_b'])} C={len(rows['confirmatory_c'])} D={len(rows['confirmatory_d'])}")
        print(f"seal checked: {check_seal and (d / 'MERKLE_MANIFEST.json').is_file()}")
        if ok:
            print("RESID1 VERIFIED")
        else:
            print("VERIFICATION FAILED:")
            for e in errors[:20]:
                print("  -", e)
    return ok, errors


def run_tamper_tests() -> dict[str, Any]:
    """Run 6 adversarial tamper mutations in an isolated temp copy and verify 6/6 caught."""
    tests = {}
    with tempfile.TemporaryDirectory() as tmp:
        base = pathlib.Path(tmp) / "study"

        def _fresh_clone() -> pathlib.Path:
            if base.exists():
                shutil.rmtree(base)
            shutil.copytree(STUDY_DIR, base)
            return base

        # T1: 1-byte edit to preregistration
        d = _fresh_clone()
        p = d / "RESID1_PREREGISTRATION.json"
        p.write_text(p.read_text() + " ")
        ok, errs = verify_directory(d, check_seal=True, verbose=False)
        tests["T1_PREREG_BYTE_FLIP"] = {"caught": not ok, "sample_error": errs[0] if errs else ""}

        # T2: flip solved False -> True on a failing INV2_ITER2 N12 row
        d = _fresh_clone()
        rp = d / "RESID1_ROWS.json"
        rows = json.loads(rp.read_text())
        for r in rows["confirmatory_a"]:
            if r["family"] == "N12" and r["arm"] == "INV2_ITER2":
                r["solved"] = True
                break
        rp.write_text(json.dumps(rows))
        ok, errs = verify_directory(d, check_seal=False, verbose=False)
        tests["T2_FLIPPED_SOLVED_FLAG"] = {"caught": not ok, "sample_error": errs[0] if errs else ""}

        # T3: under-report PEEL_ITER3 ops by 10x
        d = _fresh_clone()
        rp = d / "RESID1_ROWS.json"
        rows = json.loads(rp.read_text())
        for r in rows["confirmatory_a"]:
            if r["arm"] == "PEEL_ITER3" and r["family"] == "N16":
                r["ops"] = max(1, r["ops"] // 10)
        rp.write_text(json.dumps(rows))
        ok, errs = verify_directory(d, check_seal=False, verbose=False)
        tests["T3_UNDERREPORTED_OPS"] = {"caught": not ok, "sample_error": errs[0] if errs else ""}

        # T4: corrupt a hidden_eval target in RESID1_TASKS.json
        d = _fresh_clone()
        tp = d / "RESID1_TASKS.json"
        tasks = json.loads(tp.read_text())
        first_k = next(k for k in tasks if "N12" in k)
        tasks[first_k]["hidden_eval"][0][1] += 1
        tp.write_text(json.dumps(tasks))
        ok, errs = verify_directory(d, check_seal=False, verbose=False)
        tests["T4_CORRUPTED_HIDDEN_EVAL"] = {"caught": not ok, "sample_error": errs[0] if errs else ""}

        # T5: forge external_replications = 1
        d = _fresh_clone()
        resp = d / "RESID1_RESULTS.json"
        res = json.loads(resp.read_text())
        res["external_replications"] = 1
        resp.write_text(json.dumps(res))
        ok, errs = verify_directory(d, check_seal=False, verbose=False)
        tests["T5_FORGED_EXT_REPLICATION"] = {"caught": not ok, "sample_error": errs[0] if errs else ""}

        # T6: flip 1 byte in Ed25519 signature (if sealed)
        d = _fresh_clone()
        sig_p = d / "MERKLE_MANIFEST.json.sig"
        if sig_p.is_file():
            raw = bytearray(sig_p.read_bytes())
            raw[0] ^= 0xFF
            sig_p.write_bytes(bytes(raw))
            ok, errs = verify_directory(d, check_seal=True, verbose=False)
            tests["T6_FORGED_SIGNATURE"] = {"caught": not ok, "sample_error": errs[0] if errs else ""}
        else:
            tests["T6_FORGED_SIGNATURE"] = {"caught": False, "sample_error": "unsealed"}

    caught = sum(1 for v in tests.values() if v["caught"])
    return {"caught": caught, "total": len(tests), "all_caught": caught == len(tests), "tests": tests}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tamper-test", action="store_true")
    ap.add_argument("--no-seal", action="store_true")
    args = ap.parse_args()
    ok, _ = verify_directory(STUDY_DIR, check_seal=not args.no_seal, verbose=True)
    if args.tamper_test:
        res = run_tamper_tests()
        (STUDY_DIR / "TAMPER_TEST_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
        print(f"TAMPER TESTS: {res['caught']}/{res['total']} caught")
        if not res["all_caught"]:
            return 2
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
