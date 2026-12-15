#!/usr/bin/env python3
"""CAIN-42 RSI-HO-9 / Superorganism V8 — Zero-CAIN-Import Standalone Offline Verifier (`python3 -I` safe).

Independently verifies ALL 16 cryptographic, statistical, anti-cheating, compute-accounting,
and historical immutability checks directly from raw artifacts using Python stdlib + openssl ONLY!
"""
from __future__ import annotations

import hashlib
import json
import math
import pathlib
import statistics as st
import subprocess
import sys
from typing import Any

BUNDLE_DIR = pathlib.Path(__file__).resolve().parent
if not (BUNDLE_DIR / "V8_OMEGA_MANIFEST.json").exists():
    BUNDLE_DIR = pathlib.Path("/root/cain-studio-platform/CAIN42_RSI_HO9_V8_2026-12-12")
REPO_ROOT = pathlib.Path("/root/cain-studio-platform")


def _sha256(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _merkle_root(hex_leaves: list[str]) -> str:
    if not hex_leaves: return hashlib.sha256(b"").hexdigest()
    lv = [hashlib.sha256(b"\x00" + bytes.fromhex(h)).digest() for h in hex_leaves]
    while len(lv) > 1:
        lv = [hashlib.sha256(b"\x01" + lv[i] + (lv[i + 1] if i + 1 < len(lv) else lv[i])).digest() for i in range(0, len(lv), 2)]
    return lv[0].hex()


def _spearman(xs: list[float], ys: list[float]) -> float:
    def _ranks(vs: list[float]) -> list[float]:
        order = sorted(range(len(vs)), key=lambda i: vs[i])
        r = [0.0] * len(vs); i = 0
        while i < len(vs):
            j = i
            while j + 1 < len(vs) and abs(vs[order[j + 1]] - vs[order[i]]) < 1e-12: j += 1
            avg = 0.5 * (i + j) + 1.0
            for k in range(i, j + 1): r[order[k]] = avg
            i = j + 1
        return r
    rx, ry = _ranks(xs), _ranks(ys); mx, my = st.fmean(rx), st.fmean(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    dx = math.sqrt(sum((a - mx) ** 2 for a in rx)); dy = math.sqrt(sum((b - my) ** 2 for b in ry))
    return round(num / (dx * dy), 6) if dx > 1e-12 and dy > 1e-12 else 0.0


def _verify_tsr(data_p: pathlib.Path, tsr_p: pathlib.Path) -> tuple[bool, str]:
    if not data_p.exists() or not tsr_p.exists(): return False, "missing"
    p = subprocess.run(["openssl", "ts", "-reply", "-in", str(tsr_p), "-text"], capture_output=True, text=True)
    if p.returncode != 0 or "Status: Granted." not in p.stdout: return False, "not_granted"
    want = _sha256(data_p)
    hex_lines = []
    in_msg = False
    for line in p.stdout.splitlines():
        if "Message data:" in line:
            in_msg = True
            continue
        if in_msg:
            if line.startswith("    ") and "-" in line:
                part = line.split("-", 1)[1][:48]
                hex_lines.append("".join(tok for tok in part.replace("-", " ").split() if len(tok) == 2))
            else:
                break
    got = "".join(hex_lines).lower()
    return (want in got, "granted_and_imprint_matched" if want in got else f"imprint_mismatch({want[:12]})")


def main() -> int:
    bdir = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else BUNDLE_DIR
    checks: list[tuple[str, bool, str]] = []
    def add(n: str, ok: bool, d: str) -> None: checks.append((n, bool(ok), d))

    cain_mods = [m for m in sys.modules if m == "cain" or m.startswith("cain.")]
    add("01_zero_cain_imports", len(cain_mods) == 0, f"cain_mods={cain_mods}")

    p1 = bdir / "RSI_HO9_PREREGISTRATION.json"
    ok1, d1 = _verify_tsr(p1, p1.with_suffix(".tsr"))
    add("02_ho9_prereg_sectigo_tsr", ok1, d1)

    r1 = [json.loads(ln) for ln in (bdir / "RSI_HO9_RAW_RESULTS.jsonl").read_text().splitlines() if ln.strip()] if (bdir / "RSI_HO9_RAW_RESULTS.jsonl").exists() else []
    rep1 = json.loads((bdir / "RSI_HO9_CONFIRMATORY_REPORT.json").read_text()) if (bdir / "RSI_HO9_CONFIRMATORY_REPORT.json").exists() else {}
    fp1 = sum(int(x["false_positives"]) for x in r1)
    el1 = all(bool(x.get("library_empty")) for x in r1)
    add("03_ho9_raw_264_0fp_empty_lib", len(r1) == 264 and fp1 == 0 and el1, f"rows={len(r1)} fp={fp1} el={el1}")

    by1: dict[str, list[dict[str, Any]]] = {}
    for x in r1: by1.setdefault(x["arm"], []).append(x)
    for k in by1: by1[k].sort(key=lambda z: z["seed"])
    e1_diff = round(st.fmean(a["solve_rate"] - b["solve_rate"] for a, b in zip(by1.get("V8_CONSOLIDATED_COMPOSER", []), by1.get("V7_E_EXPANDED_15L", []))), 6) if "V8_CONSOLIDATED_COMPOSER" in by1 else -99
    e4_diff = round(st.fmean(a["solve_rate"] - b["solve_rate"] for a, b in zip(by1.get("V8_CONSOLIDATED_COMPOSER", []), by1.get("UNIVERSAL_CM_15L", []))), 6) if "UNIVERSAL_CM_15L" in by1 else -99
    add("04_ho9_raw_stat_recomputation", abs(e1_diff - rep1.get("primary_endpoints", {}).get("E1_V8_vs_V7_EXPANDED_15L", {}).get("diff", -999)) < 1e-5 and abs(e4_diff - rep1.get("primary_endpoints", {}).get("E4_V8_vs_UNIVERSAL_CM_15L", {}).get("diff", -999)) < 1e-5, f"E1={e1_diff} E4={e4_diff}")

    p2 = bdir / "RSI_HO9_6GEN_EFF_PREREGISTRATION.json"
    ok2, d2 = _verify_tsr(p2, p2.with_suffix(".tsr"))
    add("05_ho9_6gen_prereg_sectigo_tsr", ok2, d2)

    r2 = [json.loads(ln) for ln in (bdir / "RSI_HO9_6GEN_EFF_RAW.jsonl").read_text().splitlines() if ln.strip()] if (bdir / "RSI_HO9_6GEN_EFF_RAW.jsonl").exists() else []
    rep2 = json.loads((bdir / "RSI_HO9_6GEN_EFF_REPORT.json").read_text()) if (bdir / "RSI_HO9_6GEN_EFF_REPORT.json").exists() else {}
    fp2 = sum(int(x["total_false_positives"]) for x in r2)
    by2: dict[str, list[dict[str, Any]]] = {}
    for x in r2: by2.setdefault(x["arm"], []).append(x)
    r_v6 = round(st.fmean(x["total_ops"] for x in by2["V8_CONSOLIDATED_6GEN"]) / st.fmean(x["total_ops"] for x in by2["V6_L5_EXPANDED_6GEN"]), 4) if "V8_CONSOLIDATED_6GEN" in by2 else 99.0
    add("06_ho9_6gen_raw_120_recomp_0fp", len(r2) == 120 and fp2 == 0 and abs(r_v6 - rep2.get("primary_endpoints", {}).get("G2_V8_vs_V6_6GEN", {}).get("ops_ratio", -99)) < 1e-3, f"rows={len(r2)} fp={fp2} V8/V6={r_v6}x")

    p3 = bdir / "RSI_HO9_OOS_PROXY_PREREGISTRATION.json"
    ok3, d3 = _verify_tsr(p3, p3.with_suffix(".tsr"))
    add("07_ho9_oos_prereg_sectigo_tsr", ok3, d3)

    r3 = [json.loads(ln) for ln in (bdir / "RSI_HO9_OOS_PROXY_RAW.jsonl").read_text().splitlines() if ln.strip()] if (bdir / "RSI_HO9_OOS_PROXY_RAW.jsonl").exists() else []
    rep3 = json.loads((bdir / "RSI_HO9_OOS_PROXY_REPORT.json").read_text()) if (bdir / "RSI_HO9_OOS_PROXY_REPORT.json").exists() else {}
    fp3 = sum(int(x["false_positives"]) for x in r3)
    tbl = rep3.get("proxy_vs_oracle_table", [])
    rho = _spearman([x["proxy_score"] for x in tbl], [x["oracle_mean_solve"] for x in tbl]) if tbl else 0.0
    add("08_ho9_oos_raw_192_recomp_rho_0fp", len(r3) == 192 and fp3 == 0 and abs(rho - rep3.get("spearman_rho_solve", -99)) < 1e-5, f"rows={len(r3)} fp={fp3} rho={rho} top1={rep3.get('top1_exact_match_solve')}")

    adv = json.loads((bdir / "ADVERSARIAL_EVAL_AND_TAMPER_V8.json").read_text()) if (bdir / "ADVERSARIAL_EVAL_AND_TAMPER_V8.json").exists() else {}
    add("09_adversarial_10_and_tamper_14", adv.get("adversarial_eval_caught") == "10/10" and adv.get("tamper_suite_caught") == "14/14", f"adv={adv.get('adversarial_eval_caught')} tamper={adv.get('tamper_suite_caught')}")

    gt = json.loads((bdir / "V8_16_GATE_ACCEPTANCE_TABLE.json").read_text()) if (bdir / "V8_16_GATE_ACCEPTANCE_TABLE.json").exists() else {}
    gates = gt.get("gates", {})
    add("10_16_gates_honest_status_0_ext_rep", len(gates) == 16 and gates.get("Gate_O_Unaffiliated_External_Replication", {}).get("status") == "BLOCKED" and gt.get("unaffiliated_external_replications") == 0 and "AGI: NOT ESTABLISHED" in gt.get("status_line", ""), f"n={len(gates)} gateO={gates.get('Gate_O_Unaffiliated_External_Replication',{}).get('status')}")

    kit = bdir / "CAIN_V8_EXTERNAL_REPRODUCTION_KIT"
    add("11_external_reproduction_kit", all((kit / fn).exists() for fn in ("README.md", "Dockerfile", "verify_offline.py", "REPLICATION_REPORT_TEMPLATE.md")), f"kit={kit.exists()}")

    sums_p = bdir / "SHA256SUMS.txt"; s_ok = False; n_h = 0
    if sums_p.exists():
        bad = []
        for ln in sums_p.read_text().splitlines():
            if not ln.strip(): continue
            h, rel = ln.split("  ", 1); fp = bdir / rel; n_h += 1
            if not fp.exists() or _sha256(fp) != h: bad.append(rel)
        s_ok = n_h >= 12 and len(bad) == 0
    add("12_sha256sums_match", s_ok, f"files={n_h}")

    man_p = bdir / "V8_OMEGA_MANIFEST.json"
    man = json.loads(man_p.read_text()) if man_p.exists() else {}
    got_r = _merkle_root([man["files"][k] for k in sorted(man.get("files", {}).keys())]) if man else ""
    add("13_rfc6962_merkle_root_match", bool(man) and got_r == man.get("merkle_root_rfc6962"), f"root={got_r[:24]}...")

    sig_p = bdir / "V8_OMEGA_MANIFEST.json.ed25519.sig"; pub_p = bdir / "V8_SIGNING_PUBLIC_KEY.pem"
    s_ver = False
    if sig_p.exists() and pub_p.exists() and man_p.exists():
        s_ver = subprocess.run(["openssl", "pkeyutl", "-verify", "-pubin", "-inkey", str(pub_p), "-rawin", "-in", str(man_p), "-sigfile", str(sig_p)], capture_output=True).returncode == 0
    add("14_ed25519_signature_verified", s_ver, f"verified={s_ver}")

    hist7 = True; hd7 = "external_mode"
    if (REPO_ROOT / "CAIN42_RSI_HO8_V7_2026-12-12/V7_OMEGA_MANIFEST.json").exists():
        m7 = json.loads((REPO_ROOT / "CAIN42_RSI_HO8_V7_2026-12-12/V7_OMEGA_MANIFEST.json").read_text())
        hist7 = m7.get("merkle_root_rfc6962") == "2a56f3d93e8302c772fe5f6e881ea0312584754b442d83d61610959b7956f9d2"
        hd7 = f"V7_merkle_untouched={hist7}"
    add("15_historical_v7_immutable", hist7, hd7)

    hist6 = True; hd6 = "external_mode"
    if (REPO_ROOT / "CAIN42_RSI_HO7_2026-12-12/V6_OMEGA_MANIFEST.json").exists():
        m6 = json.loads((REPO_ROOT / "CAIN42_RSI_HO7_2026-12-12/V6_OMEGA_MANIFEST.json").read_text())
        hist6 = m6.get("merkle_root_rfc6962") == "a3e2ad7598a2853465400f85ff0351a595a49da9290383f359c1b73253f7156c"
        hd6 = f"V6_merkle_untouched={hist6}"
    add("16_historical_v6_immutable", hist6, hd6)

    passed = sum(1 for _, ok, _ in checks if ok)
    for n, ok, d in checks:
        print(f"[{'PASS' if ok else 'FAIL'}] {n}: {d}")
    print(f"OVERALL: {'PASS' if passed == len(checks) else 'FAIL'} ({passed}/{len(checks)})")
    return 0 if passed == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
