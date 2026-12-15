#!/usr/bin/env python3
"""Independent verifier for RSI-GATE-3.

Re-runs the package audit on 3 historical invalid, 7 valid, 3 clean base copies and 15 injected
variants; re-runs the code layer; recomputes the combined decisions and H flags; checks integrity.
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

from cain.meta_evo_v10 import package_audit_v3 as P  # noqa: E402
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
BASES = {
    "BOUND1": REPO / "CAIN42_RSI_BOUND1_LABEL_BOUND_2026-12-14",
    "AUDIT2": REPO / "CAIN42_RSI_AUDIT2_TWO_REGIONS_2026-12-14",
    "OBS1_ATT2": REPO / "CAIN42_RSI_OBS1_OBSERVABILITY_2026-12-14",
}
BASE_PREREG = {"BOUND1": "BOUND1_PREREGISTRATION.json", "AUDIT2": "AUDIT2_PREREGISTRATION.json",
               "OBS1_ATT2": "OBS1_PREREGISTRATION.json"}
DEFECTS = ("floor", "stale_hash", "no_log", "seed_overlap", "duplicate_seeds")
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


def variant(base, defect):
    d = json.loads((BASES[base] / BASE_PREREG[base]).read_text())
    with_log = True
    if defect == "floor":
        d.setdefault("mixtures", {})["cost_A"] = {"tail": 0.3, "band": 0.3,
                                                  "coincident": 0.2, "head": 0.2}
        d.setdefault("hypotheses", {})["H_floor"] = "test-A detection >= 0.95."
    elif defect == "stale_hash":
        k = next(iter(d.get("code_sha256", {})))
        d["code_sha256"][k] = "0" * 64
    elif defect == "no_log":
        with_log = False
    elif defect == "seed_overlap":
        d.setdefault("sample", {}).setdefault("dev_seeds", []).append(d["test_seeds"][0])
    elif defect == "duplicate_seeds":
        d["test_seeds"].append(d["test_seeds"][0])
    elif defect != "clean":
        raise ValueError(defect)
    t = pathlib.Path(tempfile.mkdtemp())
    (t / "P.json").write_text(json.dumps(d))
    if with_log:
        shutil.copy(BASES[base] / "PUBLICATION_LOG.json", t / "PUBLICATION_LOG.json")
    return t / "P.json"


def gate(pkg, code):
    pf = P.audit_package(pkg)
    cf = C.audit_source(code, "vcode")
    fs = [f"PKG:{x}" for x in pf] + [f"CODE:{x}" for x in cf]
    return ("BLOCK" if fs else "PASS"), fs


def main():
    res = json.loads((HERE / "GATE3_RESULTS.json").read_text())
    pre = json.loads((HERE / "GATE3_PREREGISTRATION.json").read_text())
    stats = json.loads((HERE / "GATE3_STATS.json").read_text())
    print("study", res["study_id"], "verdict", res["verdict"])
    check(res.get("status_line") == STATUS, "status line")
    check(res["prereg_sha256"] == sha(HERE / "GATE3_PREREGISTRATION.json"), "prereg sha")
    for path, want in pre.get("code_sha256", {}).items():
        check(sha(REPO / path) == want, f"code hash {path}")

    for n, p in HIST.items():
        check(P.audit_package(REPO / p) == stats["historical"][n], f"hist {n}")
    for n, p in VALID.items():
        check(P.audit_package(REPO / p) == stats["valid"][n], f"valid {n}")
    cleans = {}
    injected = {}
    for base in BASES:
        cleans[base] = P.audit_package(variant(base, "clean"))
        check(cleans[base] == stats["clean_copies"][base], f"clean {base}")
        for d in DEFECTS:
            key = f"{base}:{d}"
            injected[key] = P.audit_package(variant(base, d))
            check(injected[key] == stats["injected"][key], f"inj {key}")

    src = REF.read_text()
    check(C.audit_source(src, "vclean") == stats["clean_code"], "clean code")
    code = {n: C.audit_source(M.mutate(src, *[x for x in M.MUTATIONS if x[0] == n][0][2:]), n)
            for n in DESIGN}
    for n in DESIGN:
        check(code[n] == stats["code_mutations"][n], f"code {n}")

    h1 = (all("NO_PUBLICATION_LOG" in stats["historical"][n] for n in HIST)
          and any(x.startswith("IMPOSSIBLE_FLOOR") for x in stats["historical"]["POL1_ATT1"]))
    h2 = all(not stats["valid"][n] for n in VALID) and all(not cleans[b] for b in BASES)
    h3 = all(injected.values()) and not any(cleans.values())
    h4 = not stats["clean_code"] and all(stats["code_mutations"][n] for n in DESIGN)
    combined = {}
    for base in BASES:
        combined[f"{base}:clean"] = gate(variant(base, "clean"), src)
        for d in DEFECTS:
            combined[f"{base}:{d}"] = gate(variant(base, d), src)
    for n in DESIGN:
        combined[f"code:{n}"] = gate(variant("BOUND1", "clean"),
                                     M.mutate(src, *[x for x in M.MUTATIONS if x[0] == n][0][2:]))
    h5 = (all(combined[k][0] == "BLOCK" for k in combined if not k.endswith(":clean"))
          and all(combined[k][0] == "PASS" for k in combined if k.endswith(":clean")))
    H = {"H1": h1, "H2": h2, "H3": h3, "H4": h4, "H5": h5}
    check(H == stats["flags"], "flags")
    check(H == res["flags"], "results flags")
    verdict = "GATE_STRUCTURAL_SUPPORTED" if all(H.values()) else "PARTIAL"
    check(verdict == res["verdict"], "verdict")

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
        print("GATE3 NOT VERIFIED")
        for f in FAILS[:20]:
            print(" -", f)
        return 1
    print("GATE3 VERIFIED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
