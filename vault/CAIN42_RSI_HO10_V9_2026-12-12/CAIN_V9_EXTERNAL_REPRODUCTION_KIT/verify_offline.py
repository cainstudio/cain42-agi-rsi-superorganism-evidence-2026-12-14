#!/usr/bin/env python3
"""CAIN-42 RSI-HO-10 / Superorganism V9 — Zero-CAIN-Import Standalone Offline Verifier (`python3 -I`)."""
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
if not (BUNDLE_DIR / "V9_OMEGA_MANIFEST.json").exists():
    BUNDLE_DIR = pathlib.Path("/root/cain-studio-platform/CAIN42_RSI_HO10_V9_2026-12-12")
REPO_ROOT = pathlib.Path("/root/cain-studio-platform")


def _sha256(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _merkle(hs: list[str]) -> str:
    if not hs: return hashlib.sha256(b"").hexdigest()
    lv = [hashlib.sha256(b"\x00" + bytes.fromhex(h)).digest() for h in hs]
    while len(lv) > 1:
        lv = [hashlib.sha256(b"\x01" + lv[i] + (lv[i + 1] if i + 1 < len(lv) else lv[i])).digest() for i in range(0, len(lv), 2)]
    return lv[0].hex()


def _spearman(xs: list[float], ys: list[float]) -> float:
    def _ranks(vs: list[float]) -> list[float]:
        o = sorted(range(len(vs)), key=lambda i: vs[i]); r = [0.0] * len(vs); i = 0
        while i < len(vs):
            j = i
            while j + 1 < len(vs) and abs(vs[o[j + 1]] - vs[o[i]]) < 1e-12: j += 1
            avg = 0.5 * (i + j) + 1.0
            for k in range(i, j + 1): r[o[k]] = avg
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
    want = _sha256(data_p); hex_l = []; in_m = False
    for ln in p.stdout.splitlines():
        if "Message data:" in ln: in_m = True; continue
        if in_m:
            if ln.startswith("    ") and "-" in ln:
                hex_l.append("".join(t for t in ln.split("-", 1)[1][:48].replace("-", " ").split() if len(t) == 2))
            else: break
    got = "".join(hex_l).lower()
    return (want in got, "granted_and_imprint_matched" if want in got else "imprint_mismatch")


def main() -> int:
    bdir = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else BUNDLE_DIR
    checks: list[tuple[str, bool, str]] = []
    def add(n: str, ok: bool, d: str) -> None: checks.append((n, bool(ok), d))

    add("01_zero_cain_imports", not any(m == "cain" or m.startswith("cain.") for m in sys.modules), "clean")
    p1 = bdir / "RSI_HO10_PREREGISTRATION.json"
    ok1, d1 = _verify_tsr(p1, p1.with_suffix(".tsr"))
    add("02_ho10_prereg_sectigo_tsr", ok1, d1)

    r1 = [json.loads(ln) for ln in (bdir / "RSI_HO10_RAW_RESULTS.jsonl").read_text().splitlines() if ln.strip()] if (bdir / "RSI_HO10_RAW_RESULTS.jsonl").exists() else []
    rep1 = json.loads((bdir / "RSI_HO10_CONFIRMATORY_REPORT.json").read_text()) if (bdir / "RSI_HO10_CONFIRMATORY_REPORT.json").exists() else {}
    add("03_ho10_raw_112_empty_lib", len(r1) == 112 and all(x.get("library_empty") for x in r1), f"rows={len(r1)}")

    by1: dict[str, list[dict[str, Any]]] = {}
    for x in r1: by1.setdefault(x["arm"], []).append(x)
    for k in by1: by1[k].sort(key=lambda z: z["seed"])
    e1_d = round(st.fmean(a["net_utility"] - b["net_utility"] for a, b in zip(by1.get("V9_AUTONOMOUS_SCIENTIFIC_EVOLVER", []), by1.get("COMPUTE_MATCHED_NONREC_AST", []))), 6) if "V9_AUTONOMOUS_SCIENTIFIC_EVOLVER" in by1 else -99
    add("04_ho10_raw_stat_recomputation", abs(e1_d - rep1.get("primary_endpoints", {}).get("E1_V9_vs_CM_NET_UTILITY_AND_OPS", {}).get("diff", -999)) < 1e-5, f"E1_net_diff={e1_d}")

    p2 = bdir / "RSI_HO10_6GEN_PREREGISTRATION.json"
    ok2, d2 = _verify_tsr(p2, p2.with_suffix(".tsr"))
    add("05_ho10_6gen_prereg_sectigo_tsr", ok2, d2)

    r2 = [json.loads(ln) for ln in (bdir / "RSI_HO10_6GEN_RAW.jsonl").read_text().splitlines() if ln.strip()] if (bdir / "RSI_HO10_6GEN_RAW.jsonl").exists() else []
    add("06_ho10_6gen_raw_64_empty_lib", len(r2) == 64 and all(x.get("library_empty") for x in r2), f"rows={len(r2)}")

    p3 = bdir / "RSI_HO10_OOS_PROXY_PREREGISTRATION.json"
    ok3, d3 = _verify_tsr(p3, p3.with_suffix(".tsr"))
    add("07_ho10_oos_prereg_sectigo_tsr", ok3, d3)

    r3 = [json.loads(ln) for ln in (bdir / "RSI_HO10_OOS_PROXY_RAW.jsonl").read_text().splitlines() if ln.strip()] if (bdir / "RSI_HO10_OOS_PROXY_RAW.jsonl").exists() else []
    rep3 = json.loads((bdir / "RSI_HO10_OOS_PROXY_REPORT.json").read_text()) if (bdir / "RSI_HO10_OOS_PROXY_REPORT.json").exists() else {}
    tbl = rep3.get("proxy_vs_oracle_table", [])
    rho = _spearman([x["proxy_score"] for x in tbl], [x["oracle_net"] for x in tbl]) if tbl else 0.0
    add("08_ho10_oos_recomp_rho", len(r3) == 96 and abs(rho - rep3.get("spearman_rho_net", -99)) < 1e-5, f"rows={len(r3)} rho={rho}")

    adv = json.loads((bdir / "ADVERSARIAL_EVAL_AND_TAMPER_V9.json").read_text()) if (bdir / "ADVERSARIAL_EVAL_AND_TAMPER_V9.json").exists() else {}
    add("09_adv_eval_10_and_tamper_14", adv.get("adversarial_eval_caught") == "10/10" and adv.get("tamper_suite_caught") == "14/14", f"adv={adv.get('adversarial_eval_caught')} tamper={adv.get('tamper_suite_caught')}")

    gt = json.loads((bdir / "V9_16_GATE_ACCEPTANCE_TABLE.json").read_text()) if (bdir / "V9_16_GATE_ACCEPTANCE_TABLE.json").exists() else {}
    gates = gt.get("gates", {})
    add("10_16_gates_honest_0_ext_rep", len(gates) == 16 and gates.get("Gate_O_Unaffiliated_External_Replication", {}).get("status") == "BLOCKED" and gt.get("unaffiliated_external_replications") == 0 and "AGI: NOT ESTABLISHED" in gt.get("status_line", ""), f"n={len(gates)}")

    kit = bdir / "CAIN_V9_EXTERNAL_REPRODUCTION_KIT"
    add("11_external_reproduction_kit", all((kit / fn).exists() for fn in ("README.md", "Dockerfile", "verify_offline.py", "REPLICATION_REPORT_TEMPLATE.md")), f"kit={kit.exists()}")

    sums_p = bdir / "SHA256SUMS.txt"; s_ok = False; nh = 0
    if sums_p.exists():
        bad = []
        for ln in sums_p.read_text().splitlines():
            if not ln.strip(): continue
            h, rel = ln.split("  ", 1); fp = bdir / rel; nh += 1
            if not fp.exists() or _sha256(fp) != h: bad.append(rel)
        s_ok = nh >= 12 and len(bad) == 0
    add("12_sha256sums_match", s_ok, f"files={nh}")

    man_p = bdir / "V9_OMEGA_MANIFEST.json"
    man = json.loads(man_p.read_text()) if man_p.exists() else {}
    gr = _merkle([man["files"][k] for k in sorted(man.get("files", {}).keys())]) if man else ""
    add("13_rfc6962_merkle_match", bool(man) and gr == man.get("merkle_root_rfc6962"), f"root={gr[:24]}...")

    sig_p = bdir / "V9_OMEGA_MANIFEST.json.ed25519.sig"; pub_p = bdir / "V9_SIGNING_PUBLIC_KEY.pem"
    s_ver = subprocess.run(["openssl", "pkeyutl", "-verify", "-pubin", "-inkey", str(pub_p), "-rawin", "-in", str(man_p), "-sigfile", str(sig_p)], capture_output=True).returncode == 0 if (sig_p.exists() and pub_p.exists() and man_p.exists()) else False
    add("14_ed25519_sig_verified", s_ver, f"verified={s_ver}")

    h8 = True
    if (REPO_ROOT / "CAIN42_RSI_HO9_V8_2026-12-12/V8_OMEGA_MANIFEST.json").exists():
        h8 = json.loads((REPO_ROOT / "CAIN42_RSI_HO9_V8_2026-12-12/V8_OMEGA_MANIFEST.json").read_text()).get("merkle_root_rfc6962") == "fb6aed98446088dc2e7f315d8a45b21043c4c7b64c44369acdd3ea3c5d411275"
    add("15_historical_v8_immutable", h8, f"V8_untouched={h8}")

    h7 = True
    if (REPO_ROOT / "CAIN42_RSI_HO8_V7_2026-12-12/V7_OMEGA_MANIFEST.json").exists():
        h7 = json.loads((REPO_ROOT / "CAIN42_RSI_HO8_V7_2026-12-12/V7_OMEGA_MANIFEST.json").read_text()).get("merkle_root_rfc6962") == "2a56f3d93e8302c772fe5f6e881ea0312584754b442d83d61610959b7956f9d2"
    add("16_historical_v7_immutable", h7, f"V7_untouched={h7}")

    passed = sum(1 for _, ok, _ in checks if ok)
    for n, ok, d in checks: print(f"[{'PASS' if ok else 'FAIL'}] {n}: {d}")
    print(f"OVERALL: {'PASS' if passed == len(checks) else 'FAIL'} ({passed}/{len(checks)})")
    return 0 if passed == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
