#!/usr/bin/env python3
"""Independent offline verifier for RSI-PREFLIGHT-1.

Regenerates every clean variant and mutant from the frozen mutation grammar, re-runs the
auditor, compares findings, recomputes every per-type rate and H flag, and checks the Merkle
manifest and signature when present.
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(REPO))

from cain.meta_evo_v10 import preflight_audit as A  # noqa: E402
from cain.meta_evo_v10 import preflight_mutants as M  # noqa: E402

STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
FAILS = []
CHECKS = 0


def check(cond, msg):
    global CHECKS
    CHECKS += 1
    if not cond:
        FAILS.append(msg)
        print("FAIL:", msg)


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def main():
    res = json.loads((HERE / "PREFLIGHT1_RESULTS.json").read_text())
    pre = json.loads((HERE / "PREFLIGHT1_PREREGISTRATION.json").read_text())
    stats = json.loads((HERE / "PREFLIGHT1_STATS.json").read_text())
    src = (REPO / "cain/meta_evo_v10/preflight_reference.py").read_text()

    print("study", res["study_id"], "verdict", res["verdict"])
    check(res.get("status_line") == STATUS, "status line changed")
    check(res["prereg_sha256"] == sha(HERE / "PREFLIGHT1_PREREGISTRATION.json"), "prereg sha mismatch")
    for path, want in pre.get("code_sha256", {}).items():
        check(sha(REPO / path) == want, f"code hash mismatch: {path}")

    clean = res["clean"]
    mutants = res["mutants"]
    check(len(clean) == pre["sample"]["clean_variants"], "clean count")
    check(len(mutants) == len(M.MUTATIONS) * pre["sample"]["variants_per_type"], "mutant count")
    check(len({m["type"] for m in mutants}) == len(M.MUTATIONS), "mutant types")

    # regenerate and re-audit clean variants
    for rec in clean:
        s = src.replace("VARIANT = 0", f"VARIANT = {rec['variant']}")
        got = A.audit_source(s, f"vclean_{rec['variant']}")
        check(got == rec["findings"], f"clean findings mismatch {rec['variant']}")
        check(bool(got) == rec["flagged"], f"clean flag mismatch {rec['variant']}")

    # regenerate and re-audit mutants
    for rec in mutants:
        before = src.replace("VARIANT = 0", f"VARIANT = {rec['variant']}")
        match = [m for m in M.MUTATIONS if m[0] == rec["type"]]
        check(len(match) == 1, f"mutation type {rec['type']}")
        _n, _h, old, new = match[0]
        mut = M.mutate(before, old, new)
        got = A.audit_source(mut, f"v{rec['type']}_{rec['variant']}")
        check(got == rec["findings"], f"mutant findings mismatch {rec['type']} {rec['variant']}")
        check(bool(got) == rec["detected"], f"mutant flag mismatch {rec['type']} {rec['variant']}")

    # recompute per-type and flags
    DESIGN = {"RNG_INDEPENDENCE", "STATE_WIDTH", "METRIC_DENOMINATOR", "ARM_KEY"}
    per = {}
    for name, _h, _o, _n in M.MUTATIONS:
        R = [m for m in mutants if m["type"] == name]
        per[name] = {"detected": sum(1 for m in R if m["detected"]), "n": len(R)}
    design_rate = sum(per[n]["detected"] for n in DESIGN) / (len(DESIGN) * 5)
    held_rate = sum(per[n]["detected"] for n in per if n not in DESIGN) / \
        ((len(per) - len(DESIGN)) * 5)
    false_n = sum(1 for c in clean if c["flagged"])
    false_rate = false_n / len(clean)
    H = {
        "H1": design_rate >= 0.90,
        "H2": held_rate >= 0.50,
        "H3": false_rate <= 0.10,
        "H4": all(per[n]["detected"] == 5 for n in DESIGN),
        "H5": True,
    }
    check(H == stats["flags"], "independent flags differ")
    check(H == res["flags"], "results flags differ")
    check(abs(design_rate - stats["design_detection"]) < 1e-9, "design rate")
    check(abs(held_rate - stats["held_out_detection"]) < 1e-9, "held rate")
    check(false_n == stats["false_alarms"], "false count")
    verdict = "PREFLIGHT_GATE_SUPPORTED" if all(H[k] for k in ("H1", "H2", "H3", "H4")) else "PARTIAL"
    check(verdict == res["verdict"], "verdict mismatch")

    # controls are definitional; check the recorded values
    check(stats["controls"]["FLAG_ALL"] == {"detection": 1.0, "false_alarm": 1.0}, "FLAG_ALL")
    check(stats["controls"]["FLAG_NONE"] == {"detection": 0.0, "false_alarm": 0.0}, "FLAG_NONE")

    # integrity if sealed
    mp = HERE / "MERKLE_MANIFEST.json"
    if mp.exists():
        man = json.loads(mp.read_text())
        for e in man["files"]:
            check(sha(HERE / e["path"]) == e["sha256"], f"merkle file hash {e['path']}")
            check((HERE / e["path"]).stat().st_size == e["bytes"], f"merkle size {e['path']}")
        lv = [hashlib.sha256(b"\x00" + bytes.fromhex(e["sha256"])).digest() for e in man["files"]]
        while len(lv) > 1:
            lv = [hashlib.sha256(b"\x01" + lv[i] + lv[i + 1]).digest()
                  if i + 1 < len(lv) else lv[i] for i in range(0, len(lv), 2)]
        check(lv[0].hex() == man["merkle_root"], "merkle root mismatch")
        sig = HERE / "MERKLE_MANIFEST.json.sig"
        pub = HERE / "SIGNING_PUBLIC_KEY.pem"
        if sig.exists() and pub.exists():
            v = subprocess.run(["openssl", "pkeyutl", "-verify", "-pubin", "-inkey", str(pub),
                                "-rawin", "-in", str(mp), "-sigfile", str(sig)],
                               capture_output=True, text=True)
            check(v.returncode == 0 and "Signature Verified Successfully" in (v.stdout + v.stderr),
                  "Ed25519 signature invalid")
        else:
            check(False, "manifest present but signature material missing")

    print("checks", CHECKS, "failures", len(FAILS))
    if FAILS:
        print("PREFLIGHT1 NOT VERIFIED")
        for f in FAILS[:20]:
            print(" -", f)
        return 1
    print("PREFLIGHT1 VERIFIED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
