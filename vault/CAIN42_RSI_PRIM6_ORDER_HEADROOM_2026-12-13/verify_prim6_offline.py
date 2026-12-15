#!/usr/bin/env python3
"""Zero-CAIN-import verifier for RSI-PRIM-6 (third-order policy headroom).

Checks the prereg hash, dev-selection optimality, per-task raw aggregates, test contrasts,
flags and verdict. Exit 0 = VERIFIED.
"""
import hashlib
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"


def fail(m):
    print("FAIL:", m)
    print("PRIM6 VERIFY FAILED")
    return 1


def main():
    res = json.loads((HERE / "PRIM6_RESULTS.json").read_text())
    pre = json.loads((HERE / "PRIM6_PREREGISTRATION.json").read_text())
    raw = json.loads((HERE / "PRIM6_RAW.json").read_text())
    pb = (HERE / "PRIM6_PREREGISTRATION.json").read_bytes()
    if hashlib.sha256(pb).hexdigest() != res["prereg_sha256"]:
        return fail("prereg sha")
    if res["status_line"] != STATUS or pre["status_line"] != STATUS:
        return fail("status")
    if res["external_replications"] != 0:
        return fail("external replication claim")
    for f, h in pre["code_hashes"].items():
        if hashlib.sha256((REPO / f).read_bytes()).hexdigest() != h:
            return fail(f"code hash {f}")

    rows = raw["rows"]
    n = len(rows)
    if n != 80:
        return fail("raw rows")
    agg = raw["aggregates"]
    for name in ("learned", "frozen", "human"):
        if abs(agg[name]["solve"] - res["test"][name]["solve"]) > 1e-12:
            return fail(f"raw solve {name}")
        if abs(agg[name]["ops"] * n - res["test"][name]["ops"]) > 0.11:
            return fail(f"raw ops {name}")

    dev_top = pre["dev_selection"]["dev_top"]
    best = min(dev_top, key=lambda z: (-z["solve"], z["ops"], z["policy"]))
    if best["policy"] != res["dev"]["learned"]:
        return fail("dev selection")

    lr, fr, hr, rr, orc = (res["test"]["learned"], res["test"]["frozen"],
                           res["test"]["human"], res["test"]["random_mean"],
                           res["test"]["oracle"])
    F = {
        "H1": orc["ops"] <= 0.90 * fr["ops"],
        "H2": lr["solve"] >= fr["solve"],
        "H3": lr["ops"] <= 0.80 * fr["ops"],
        "H4": lr["ops"] <= hr["ops"] and lr["solve"] >= rr["solve"],
        "H5": res["test"]["fp"] == 0,
    }
    verdict = ("THIRD_ORDER_POLICY_HEADROOM_SUPPORTED" if all(F.values()) else
               "NO_HEADROOM" if not F["H1"] else
               "PARTIAL" if (F["H1"] and F["H2"] and F["H3"]) else "NOT_SUPPORTED")
    if F != res["flags"] or verdict != res["verdict"]:
        return fail(f"flags/verdict {F} {verdict}")

    print("dev learned", res["dev"]["learned"], "solve", res["dev"]["solve"], "ops", res["dev"]["ops"])
    print("test learned", lr["solve"], lr["ops"], "frozen", fr["solve"], fr["ops"],
          "human", hr["solve"], hr["ops"], "oracle", orc["solve"], orc["ops"])
    print("flags", F, "verdict", verdict)
    print("PRIM6 VERIFIED")
    return 0


sys.exit(main())
