#!/usr/bin/env python3
"""Independent verifier for RSI-GATE-1.

Re-runs the package audit on the historical/valid packages and the five injected variants,
re-runs the code layer on the clean reference and four design mutants, recomputes the combined
gate decisions and every H flag, and checks the Merkle manifest and signature.
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(REPO))

from cain.meta_evo_v10 import package_audit_v2 as P  # noqa: E402
from cain.meta_evo_v10 import preflight_audit as C  # noqa: E402
from cain.meta_evo_v10 import preflight_mutants as M  # noqa: E402

STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
HIST = {
    "OBS1_ATT1": "CAIN42_RSI_OBS1_OBSERVABILITY_2026-12-14/ATTEMPT1_INVALID/OBS1_PREREGISTRATION.json",
    "POL1_ATT1": "CAIN42_RSI_POL1_PROBE_POLICY_2026-12-14/ATTEMPT1_INVALID/POL1_PREREGISTRATION.json",
    "AUDIT1_ATT1": "CAIN42_RSI_AUDIT1_ONTOLOGY_AUDIT_2026-12-14/ATTEMPT1_INVALID/AUDIT1_PREREGISTRATION.json",
}
VALID = {
    "OBS1_ATT2": "CAIN42_RSI_OBS1_OBSERVABILITY_2026-12-14/OBS1_PREREGISTRATION.json",
    "POL1_ATT2": "CAIN42_RSI_POL1_PROBE_POLICY_2026-12-14/POL1_PREREGISTRATION.json",
    "AUDIT1_ATT2": "CAIN42_RSI_AUDIT1_ONTOLOGY_AUDIT_2026-12-14/AUDIT1_PREREGISTRATION.json",
    "AUDIT2": "CAIN42_RSI_AUDIT2_TWO_REGIONS_2026-12-14/AUDIT2_PREREGISTRATION.json",
    "BOUND1": "CAIN42_RSI_BOUND1_LABEL_BOUND_2026-12-14/BOUND1_PREREGISTRATION.json",
    "AUDIT3": "CAIN42_RSI_AUDIT3_MULTI_AXIS_2026-12-14/AUDIT3_PREREGISTRATION.json",
    "PREFLIGHT1": "CAIN42_RSI_PREFLIGHT1_GATE_2026-12-14/PREFLIGHT1_PREREGISTRATION.json",
}
BASE_PKG = REPO / "CAIN42_RSI_POL1_PROBE_POLICY_2026-12-14"
REF = REPO / "cain/meta_evo_v10/preflight_reference.py"
DESIGN = {"RNG_INDEPENDENCE", "STATE_WIDTH", "METRIC_DENOMINATOR", "ARM_KEY"}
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


def make_variant(name, transform, with_log):
    d = json.loads((BASE_PKG / "POL1_PREREGISTRATION.json").read_text())
    transform(d)
    tmp = pathlib.Path(tempfile.mkdtemp())
    (tmp / "P.json").write_text(json.dumps(d))
    if with_log:
        shutil.copy(BASE_PKG / "PUBLICATION_LOG.json", tmp / "PUBLICATION_LOG.json")
    return tmp / "P.json"


def gate(pkg, code):
    pf = P.audit_package(pkg)
    cf = C.audit_source(code, "vcode")
    fs = [f"PKG:{x}" for x in pf] + [f"CODE:{x}" for x in cf]
    return ("BLOCK" if fs else "PASS"), fs


def main():
    res = json.loads((HERE / "GATE1_RESULTS.json").read_text())
    pre = json.loads((HERE / "GATE1_PREREGISTRATION.json").read_text())
    stats = json.loads((HERE / "GATE1_STATS.json").read_text())
    print("study", res["study_id"], "verdict", res["verdict"])
    check(res.get("status_line") == STATUS, "status line")
    check(res["prereg_sha256"] == sha(HERE / "GATE1_PREREGISTRATION.json"), "prereg sha")
    for path, want in pre.get("code_sha256", {}).items():
        check(sha(REPO / path) == want, f"code hash {path}")

    for n, p in HIST.items():
        got = P.audit_package(REPO / p)
        check(got == stats["historical"][n], f"hist {n}")
    for n, p in VALID.items():
        got = P.audit_package(REPO / p)
        check(got == stats["valid"][n], f"valid {n}")

    def clean(d): pass
    def floor(d): d["hypotheses"]["H2"] = "Fixed hedge: test-A detection >= 0.95."
    def stale(d): d["code_sha256"]["cain/meta_evo_v10/probe_policy.py"] = "0" * 64
    def nolog(d): pass
    def seed(d): d["sample"]["dev_seeds"].append(d["test_seeds"][0])
    specs = (("clean", clean, True), ("floor", floor, True), ("stale_hash", stale, True),
             ("no_log", nolog, False), ("seed_overlap", seed, True))
    inj = {}
    for name, fn, wl in specs:
        p = make_variant(name, fn, wl)
        f = P.audit_package(p)
        inj[name] = {"findings": f, "blocked": bool(f)}
        check(f == stats["injected"][name]["findings"], f"injected {name}")

    src = REF.read_text()
    clean_find = C.audit_source(src, "vclean")
    check(clean_find == stats["clean_code"], "clean code")
    code = {}
    for n, _h, old, new in M.MUTATIONS:
        if n in DESIGN:
            code[n] = C.audit_source(M.mutate(src, old, new), f"v{n}")
            check(code[n] == stats["code_mutations"][n], f"code {n}")

    h1 = (all("NO_PUBLICATION_LOG" in stats["historical"][n] for n in HIST)
          and any(x.startswith("IMPOSSIBLE_FLOOR") for x in stats["historical"]["POL1_ATT1"])
          and any(x.startswith("CODE_HASH_DRIFT") for x in stats["historical"]["OBS1_ATT1"])
          and any(x.startswith("CODE_HASH_DRIFT") for x in stats["historical"]["AUDIT1_ATT1"]))
    h2 = all(not stats["valid"][n] for n in VALID)
    h3 = (all(inj[n]["blocked"] for n in ("floor", "stale_hash", "no_log", "seed_overlap"))
          and not inj["clean"]["blocked"])
    h4 = not clean_find and all(code[n] for n in DESIGN)

    combined = {}
    for name, fn, wl in specs:
        p = make_variant(name, fn, wl)
        combined[name] = gate(p, src)
    for n in DESIGN:
        p = make_variant("clean", clean, True)
        old, new = [x for x in M.MUTATIONS if x[0] == n][0][2:]
        combined[f"code_{n}"] = gate(p, M.mutate(src, old, new))
    h5 = (all(combined[k][0] == "BLOCK" for k in combined if k != "clean")
          and combined["clean"][0] == "PASS")
    H = {"H1": h1, "H2": h2, "H3": h3, "H4": h4, "H5": h5}
    check(H == stats["flags"], "flags")
    check(H == res["flags"], "results flags")
    verdict = "TWO_LAYER_GATE_SUPPORTED" if all(H.values()) else "PARTIAL"
    check(verdict == res["verdict"], "verdict")
    # The specific failure is the floor miss.
    check(not inj["floor"]["blocked"], "floor should be missed (the finding)")

    mp = HERE / "MERKLE_MANIFEST.json"
    if mp.exists():
        man = json.loads(mp.read_text())
        for e in man["files"]:
            check(sha(HERE / e["path"]) == e["sha256"], f"merkle {e['path']}")
            check((HERE / e["path"]).stat().st_size == e["bytes"], f"size {e['path']}")
        lv = [hashlib.sha256(b"\x00" + bytes.fromhex(e["sha256"])).digest() for e in man["files"]]
        while len(lv) > 1:
            lv = [hashlib.sha256(b"\x01" + lv[i] + lv[i + 1]).digest()
                  if i + 1 < len(lv) else lv[i] for i in range(0, len(lv), 2)]
        check(lv[0].hex() == man["merkle_root"], "merkle root")
        sig = HERE / "MERKLE_MANIFEST.json.sig"
        pub = HERE / "SIGNING_PUBLIC_KEY.pem"
        if sig.exists() and pub.exists():
            v = subprocess.run(["openssl", "pkeyutl", "-verify", "-pubin", "-inkey", str(pub),
                                "-rawin", "-in", str(mp), "-sigfile", str(sig)],
                               capture_output=True, text=True)
            check(v.returncode == 0 and "Signature Verified Successfully" in (v.stdout + v.stderr),
                  "signature")
        else:
            check(False, "manifest without signature")

    print("checks", CHECKS, "failures", len(FAILS))
    if FAILS:
        print("GATE1 NOT VERIFIED")
        for f in FAILS[:20]:
            print(" -", f)
        return 1
    print("GATE1 VERIFIED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
