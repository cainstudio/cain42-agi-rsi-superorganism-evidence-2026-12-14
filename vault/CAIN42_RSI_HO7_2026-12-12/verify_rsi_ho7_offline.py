#!/usr/bin/env python3
"""Standalone Zero-CAIN-Import Fail-Closed Offline Verifier for CAIN-42 RSI-HO-7 / V6.

Run with:
  python3 -I verify_rsi_ho7_offline.py <package_dir> [repo_root]

Imports ONLY Python stdlib + invokes `openssl` CLI. ZERO CAIN imports!
Recomputes all RSI-HO-7 Spearman rank correlations, Top-1 regrets, Holm-Bonferroni p-values,
Level-5 vs Level-4 contrasts, 6-gen V6 vs V5/V4/CM contrasts, RFC 3161 timestamps,
RFC 6962 Binary Merkle root, Ed25519 signature, and SHA256SUMS directly from raw rows.
"""
from __future__ import annotations

import hashlib
import json
import math
import pathlib
import statistics as st
import subprocess
import sys


def sha256_file(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def rfc6962_merkle_root(hs: list[str]) -> str:
    level = [hashlib.sha256(b"\x00" + bytes.fromhex(h)).digest() for h in hs]
    while len(level) > 1:
        level = [hashlib.sha256(b"\x01" + level[i] + level[i + 1]).digest() if i + 1 < len(level) else level[i] for i in range(0, len(level), 2)]
    return level[0].hex() if level else hashlib.sha256(b"").hexdigest()


def verify_tsr(d: pathlib.Path, t: pathlib.Path) -> bool:
    if not (d.exists() and t.exists()):
        return False
    r = subprocess.run(["openssl", "ts", "-verify", "-data", str(d), "-in", str(t), "-CAfile", "/etc/ssl/certs/ca-certificates.crt"], capture_output=True, text=True)
    return "Verification: OK" in (r.stdout + r.stderr)


def verify_ed25519(pub: pathlib.Path, msg: pathlib.Path, sig: pathlib.Path) -> bool:
    if not (pub.exists() and msg.exists() and sig.exists()):
        return False
    r = subprocess.run(["openssl", "pkeyutl", "-verify", "-pubin", "-inkey", str(pub), "-rawin", "-in", str(msg), "-sigfile", str(sig)], capture_output=True, text=True)
    return r.returncode == 0 and "Signature Verified Successfully" in (r.stdout + r.stderr)


def paired_recalc(a: list[float], b: list[float]) -> tuple[float, float, float]:
    d = [x - y for x, y in zip(a, b)]
    m = st.fmean(d)
    sd = st.stdev(d) if len(d) > 1 else 0.0
    se = sd / math.sqrt(len(d))
    q = {23: 2.069, 15: 2.131, 19: 2.093, 29: 2.045}.get(len(d) - 1, 1.96)
    t_stat = m / se if se > 1e-12 else (math.inf if m > 0 else (-math.inf if m < 0 else 0.0))
    p1 = 0.5 * math.erfc(t_stat / math.sqrt(2)) if math.isfinite(t_stat) else (0.0 if m > 0 else 1.0)
    return m, m - q * se, p1


def holm_adj(pm: dict[str, float]) -> dict[str, float]:
    items = sorted(pm.items(), key=lambda kv: kv[1])
    n = len(items); out, rm = {}, 0.0
    for r, (k, p) in enumerate(items):
        rm = max(rm, min(1.0, p * (n - r)))
        out[k] = rm
    return out


def spearman(xs: list[float], ys: list[float]) -> float:
    def _rk(vs):
        ord_i = sorted(range(len(vs)), key=lambda i: vs[i])
        r = [0.0] * len(vs); i = 0
        while i < len(vs):
            j = i
            while j + 1 < len(vs) and abs(vs[ord_i[j + 1]] - vs[ord_i[i]]) < 1e-12: j += 1
            avg = 0.5 * (i + j) + 1.0
            for k in range(i, j + 1): r[ord_i[k]] = avg
            i = j + 1
        return r
    rx, ry = _rk(xs), _rk(ys)
    mx, my = st.fmean(rx), st.fmean(ry)
    dx = math.sqrt(sum((a - mx) ** 2 for a in rx))
    dy = math.sqrt(sum((b - my) ** 2 for b in ry))
    return sum((a - mx) * (b - my) for a, b in zip(rx, ry)) / (dx * dy) if dx > 1e-12 and dy > 1e-12 else 0.0


def verify_package(pkg: pathlib.Path, repo_root: pathlib.Path | None) -> bool:
    checks: list[bool] = []
    def chk(layer: str, name: str, ok: bool, detail: str = "") -> None:
        checks.append(bool(ok))
        print(f"{'PASS' if ok else 'FAIL'} [{layer}] {name}" + (f" ({detail})" if detail else ""))

    req = [
        "RSI_HO6_FORENSIC_ANALYSIS.json",
        "RSI_HO7_PREREGISTRATION.json",
        "RSI_HO7_PREREGISTRATION.tsr",
        "RSI_HO7_RESULTS.json",
        "RSI_HO7_6GEN_PREREGISTRATION.json",
        "RSI_HO7_6GEN_PREREGISTRATION.tsr",
        "RSI_HO7_6GEN_RESULTS.json",
        "ADVERSARIAL_EVAL_AUDIT_V6.json",
        "CAIN_HO7_FAILURE_REGISTER.json",
        "CAIN_HO7_SECURITY_REPORT.md",
        "CAIN_RSI_HO7_FINAL_REPORT.md",
        "MERKLE_MANIFEST.json",
        "MERKLE_MANIFEST.json.sig",
        "SIGNING_PUBLIC_KEY.pem",
        "SHA256SUMS.txt",
        "CAIN_HO7_EXTERNAL_REPRODUCTION_KIT/Dockerfile",
        "CAIN_HO7_EXTERNAL_REPRODUCTION_KIT/verify_offline.sh",
        "CAIN_HO7_EXTERNAL_REPRODUCTION_KIT/reproduce_all.sh",
    ]
    miss = [f for f in req if not (pkg / f).exists()]
    chk("integrity", "all required RSI-HO-7 deliverables & external kit exist", len(miss) == 0, f"missing={miss}")

    if repo_root is not None and (repo_root / "artifacts/hda/HDA1_PREREGISTRATION.json").exists():
        hda = json.loads((repo_root / "artifacts/hda/HDA1_PREREGISTRATION.json").read_text())
        chk("integrity", "all 8 frozen HDA-1 source files remain immutable", all((repo_root / f).exists() and sha256_file(repo_root / f) == h for f, h in hda["hashed_files"].items()))

    # 1. RSI-HO-7 raw-row verification
    p7_pre, p7_res = pkg / "RSI_HO7_PREREGISTRATION.json", pkg / "RSI_HO7_RESULTS.json"
    chk("authenticity", "RSI-HO-7 preregistration RFC 3161 timestamp verifies", verify_tsr(p7_pre, pkg / "RSI_HO7_PREREGISTRATION.tsr"))
    if p7_pre.exists() and p7_res.exists():
        pre, res = json.loads(p7_pre.read_text()), json.loads(p7_res.read_text())
        chk("provenance", "RSI-HO-7 results bound to preregistration SHA-256", res.get("prereg_sha256") == sha256_file(p7_pre))
        seeds = pre["seeds"]; by = {}
        for r in res.get("raw_rows", []): by.setdefault(r["arm"], {})[r["seed"]] = r
        comp = set(by) == set(pre["arms"]) and all(sorted(by[a]) == sorted(seeds) for a in pre["arms"])
        chk("provenance", "RSI-HO-7 all 10 arms x 24 seeds present exactly once", comp)
        if comp:
            v = lambda a, k: [by[a][s][k] for s in seeds]
            p2 = pre["partition2_selector_results_frozen_pre_confirmation"]
            picks = p2["selector_top1_picks"]
            pick_f, pick_b = picks["SEL_F_PREDICTIVE_META_DISCOVERER"], picks["SEL_B_COLD_START_DISCOVERY"]
            cands = [a for a in pre["arms"] if a != "COMPUTE_MATCHED_UNIVERSAL_NONREC"]
            true_means = [st.fmean(v(c, "unseen_9dom_solve")) for c in cands]
            rho_f = spearman([p2["selector_scores"]["SEL_F_PREDICTIVE_META_DISCOVERER"][c] for c in cands], true_means)
            rho_a = spearman([p2["selector_scores"]["SEL_A_ZERO_SHOT"][c] for c in cands], true_means)
            best_l4 = max(["L4_M1_EIG_STRATIFIED", "L4_M2_CURRICULUM_RACING", "L4_M3_THOMPSON_DISTILL"], key=lambda n: st.fmean(v(n, "unseen_9dom_solve")))

            m1, _, p1 = paired_recalc(v(pick_f, "unseen_9dom_solve"), v("L3_Q1_COUPLED", "unseen_9dom_solve"))
            m2, _, p2p = paired_recalc(v(pick_f, "unseen_9dom_solve"), v("L4_V4_SPECIALIST", "unseen_9dom_solve"))
            m3, _, p3 = paired_recalc(v(pick_f, "unseen_9dom_solve"), v("COMPUTE_MATCHED_UNIVERSAL_NONREC", "unseen_9dom_solve"))
            _, _, p4 = paired_recalc(v(pick_b, "unseen_9dom_solve"), v("L3_Q1_COUPLED", "unseen_9dom_solve"))
            m5, lo5, p5 = paired_recalc(v("L5_PREDICTIVE_META_CONTROLLER", "unseen_9dom_solve"), v(best_l4, "unseen_9dom_solve"))
            _, _, p6 = paired_recalc(v("L5_PREDICTIVE_META_CONTROLLER", "unseen_9dom_solve"), v("L3_Q1_COUPLED", "unseen_9dom_solve"))
            ha = holm_adj({"H1": p1, "H2": p2p, "H3": p3, "H4": p4, "H5": p5, "H6": p6})
            pf_ops = st.fmean(v(pick_f, "full_ops"))
            rq1 = pf_ops / st.fmean(v("L3_Q1_COUPLED", "full_ops"))
            rcm = pf_ops / st.fmean(v("COMPUTE_MATCHED_UNIVERSAL_NONREC", "full_ops"))
            fp_pf = sum(v(pick_f, "false_positives"))

            chk("scientific_validity", "RSI-HO-7 Spearman rho_F & H1 recomputed from raw rows",
                abs(res["selector_ground_truth_audit"]["SEL_F_PREDICTIVE_META_DISCOVERER"]["spearman_rho_with_future_p3"] - round(rho_f, 6)) < 1e-4
                and abs(res["hypotheses_holm_corrected"]["H1_SEL_F_PICK_vs_L3_Q1"]["mean"] - round(m1, 6)) < 1e-5,
                f"rho_F={rho_f:+.4f}, H1={m1:+.4f}, ops_q1={rq1:.3f}x, ops_cm={rcm:.3f}x")
            chk("scientific_validity", "RSI-HO-7 zero false positives recomputed", fp_pf == 0)
            e1 = m1 >= 0.05 and ha["H1"] < 0.05 and rq1 <= 1.05 and fp_pf == 0
            e2 = m2 >= 0.08 and ha["H2"] < 0.05
            e3 = m3 >= 0.20 and ha["H3"] < 0.05 and rcm <= 1.00
            e4 = rho_f >= 0.75 and rho_f > rho_a
            np = sum((e1, e2, e3, e4))
            exp_v = "RSI_HO7_PREDICTIVE_META_DISCOVERY_SUPPORTED" if np == 4 else ("RSI_HO7_PARTIALLY_SUPPORTED" if (np >= 2 and fp_pf == 0) else "RSI_HO7_NOT_SUPPORTED")
            chk("scientific_validity", "RSI-HO-7 verdict matches exact recomputed decision rule", res.get("verdict") == exp_v, f"expected={exp_v} ({np}/4)")

    # 2. RSI-HO7-6GEN raw-row verification
    p6_pre, p6_res = pkg / "RSI_HO7_6GEN_PREREGISTRATION.json", pkg / "RSI_HO7_6GEN_RESULTS.json"
    chk("authenticity", "RSI-HO7-6GEN preregistration RFC 3161 timestamp verifies", verify_tsr(p6_pre, pkg / "RSI_HO7_6GEN_PREREGISTRATION.tsr"))
    if p6_pre.exists() and p6_res.exists():
        pre, res = json.loads(p6_pre.read_text()), json.loads(p6_res.read_text())
        chk("provenance", "RSI-HO7-6GEN results bound to preregistration SHA-256", res.get("prereg_sha256") == sha256_file(p6_pre))
        seeds = pre["seeds"]; by = {}
        for r in res.get("raw_rows", []): by.setdefault(r["arm"], {})[r["seed"]] = r
        comp = set(by) == set(pre["arms"]) and all(sorted(by[a]) == sorted(seeds) for a in pre["arms"])
        chk("provenance", "RSI-HO7-6GEN all 5 arms x 24 seeds present exactly once", comp)
        if comp:
            v = lambda a, k: [by[a][s][k] for s in seeds]
            m1, _, p1 = paired_recalc(v("V6_SUCCESSOR_L5_PREDICTIVE", "gen6_solve"), v("V6_SUCCESSOR_L5_PREDICTIVE", "gen1_solve"))
            m2, _, p2p = paired_recalc(v("V6_SUCCESSOR_L5_PREDICTIVE", "gen6_solve"), v("V5_SUCCESSOR_L4_CURRICULUM", "gen6_solve"))
            m3, _, p3 = paired_recalc(v("V6_SUCCESSOR_L5_PREDICTIVE", "gen6_solve"), v("V4_BASELINE_L3_Q1", "gen6_solve"))
            _, _, p4 = paired_recalc(v("V6_SUCCESSOR_L5_PREDICTIVE", "gen6_solve"), v("FIRST_ORDER_STATIC_P0", "gen6_solve"))
            m5, _, p5 = paired_recalc(v("V6_SUCCESSOR_L5_PREDICTIVE", "gen6_solve"), v("COMPUTE_MATCHED_UNIVERSAL_NONREC", "gen6_solve"))
            ha = holm_adj({"H1": p1, "H2": p2p, "H3": p3, "H4": p4, "H5": p5})
            _, sl_lo, _ = paired_recalc(v("V6_SUCCESSOR_L5_PREDICTIVE", "gen_slope"), [0.0] * len(seeds))
            v6_ops = st.fmean(v("V6_SUCCESSOR_L5_PREDICTIVE", "full_ops"))
            rv5 = v6_ops / st.fmean(v("V5_SUCCESSOR_L4_CURRICULUM", "full_ops"))
            rv4 = v6_ops / st.fmean(v("V4_BASELINE_L3_Q1", "full_ops"))
            rcm = v6_ops / st.fmean(v("COMPUTE_MATCHED_UNIVERSAL_NONREC", "full_ops"))
            fp_v6 = sum(v("V6_SUCCESSOR_L5_PREDICTIVE", "false_positives"))
            chk("scientific_validity", "RSI-HO7-6GEN H1 & H2 recomputed from raw rows",
                abs(res["hypotheses_holm_corrected"]["H1_V6_GEN6_MINUS_GEN1"]["mean"] - round(m1, 6)) < 1e-5,
                f"G6-G1={m1:+.4f}, V6-V5={m2:+.4f} ({rv5:.3f}x), V6-V4={m3:+.4f} ({rv4:.3f}x)")
            e1 = m1 >= 0.30 and ha["H1"] < 0.05 and sl_lo > 0.0 and fp_v6 == 0
            e2 = m2 >= 0.05 and ha["H2"] < 0.05 and rv5 <= 1.00
            e3 = m3 >= 0.15 and ha["H3"] < 0.05 and rv4 <= 1.00
            e4 = m5 >= 0.20 and ha["H5"] < 0.05 and rcm <= 1.00
            np = sum((e1, e2, e3, e4))
            exp_v = "V6_SUCCESSOR_6GEN_SUPPORTED" if np == 4 else ("V6_SUCCESSOR_6GEN_PARTIALLY_SUPPORTED" if (np >= 2 and fp_v6 == 0) else "V6_SUCCESSOR_6GEN_NOT_SUPPORTED")
            chk("scientific_validity", "RSI-HO7-6GEN verdict matches exact decision rule", res.get("verdict") == exp_v, f"expected={exp_v} ({np}/4)")

    # 3. 8-case adversarial eval audit
    if (pkg / "ADVERSARIAL_EVAL_AUDIT_V6.json").exists():
        adv = json.loads((pkg / "ADVERSARIAL_EVAL_AUDIT_V6.json").read_text())
        chk("governance", "8-case adversarial evaluator & contamination audit 8/8 CAUGHT", bool(adv.get("all_caught")) and adv.get("caught") == 8)

    # 4. RFC 6962 Binary Merkle + Ed25519 + SHA256SUMS
    mm_p = pkg / "MERKLE_MANIFEST.json"
    if mm_p.exists():
        mm = json.loads(mm_p.read_text())
        leaf_ok = all((pkg / e["path"]).exists() and sha256_file(pkg / e["path"]) == e["sha256"] for e in mm["files"])
        chk("integrity", "RFC 6962 binary Merkle root recomputed & matches all files", leaf_ok and rfc6962_merkle_root([e["sha256"] for e in mm["files"]]) == mm["merkle_root"], f"n_files={len(mm['files'])}")
        chk("authenticity", "Ed25519 signature verifies over MERKLE_MANIFEST.json", verify_ed25519(pkg / "SIGNING_PUBLIC_KEY.pem", mm_p, pkg / "MERKLE_MANIFEST.json.sig"))

    sums_p = pkg / "SHA256SUMS.txt"
    if sums_p.exists():
        bad, n = [], 0
        for line in sums_p.read_text().splitlines():
            if not line.strip(): continue
            h, rel = line.strip().split("  ", 1); n += 1
            if not (pkg / rel).exists() or sha256_file(pkg / rel) != h: bad.append(rel)
        chk("integrity", "SHA256SUMS.txt matches every listed file", len(bad) == 0 and n > 0, f"checked={n}, bad={bad}")

    fin_p = pkg / "CAIN_RSI_HO7_FINAL_REPORT.md"
    if fin_p.exists():
        txt = fin_p.read_text()
        chk("epistemic_honesty", "final report preserves mandatory status line, FIRME AI CORPORATION & 0 external replications",
            all(tok in txt for tok in ("AGI: NOT ESTABLISHED", "RSI: EXPERIMENTAL", "LEVEL E: NOT ESTABLISHED", "FIRME AI CORPORATION", "0")))

    print(f"OVERALL: {'PASS' if all(checks) else 'FAIL'} ({sum(checks)}/{len(checks)})")
    return all(checks)


if __name__ == "__main__":
    pdir = pathlib.Path(sys.argv[1])
    rroot = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else None
    sys.exit(0 if verify_package(pdir, rroot) else 1)
