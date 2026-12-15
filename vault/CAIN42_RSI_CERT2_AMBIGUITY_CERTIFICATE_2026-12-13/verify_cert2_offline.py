#!/usr/bin/env python3
"""Zero-CAIN verifier for RSI-CERT-2.

Imports the standalone CERT-1 verifier (which imports no CAIN code) to obtain the banks, task
generators and controller, then replays every CERT-2 task and recomputes every aggregate, false
set, primary contrast, flag and the verdict.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import math
import pathlib
import statistics as st

HERE = pathlib.Path(__file__).resolve().parent
CERT1 = HERE.parent / "CAIN42_RSI_CERT1_SEPARATING_CERTIFICATE_2026-12-13" / "verify_cert1_offline.py"
_spec = importlib.util.spec_from_file_location("cert1ver", CERT1)
V = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(V)

STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
KINDS = ("AMBIGUOUS_IN_BASE", "IDENTIFIED_IN_BASE", "OUT_OF_BASE", "MASQUERADE")
PER_KIND, REVISION = 32, 4
ARMS = (("PRIOR", "PRIOR", 0, 4), ("RANDOM3", "RANDOM", 3, 4),
        ("RANDOM6", "RANDOM", 6, 4), ("CERT", "CERT", 0, 4))
LABELS = tuple(a[0] for a in ARMS)


def fisher_p(k1, n1, k2, n2):
    from math import comb

    def h(k):
        return comb(n1, k) * comb(n2, k1 + k2 - k) / comb(n1 + n2, k1 + k2)
    K = k1 + k2
    p = h(k1)
    return sum(h(k) for k in range(max(0, K - n2), min(n1, K) + 1) if h(k) <= p + 1e-12)


def summary(rows, kinds=None):
    R = [r for r in rows if kinds is None or r["kind"] in kinds]
    out = {"n": len(R)}
    for lab in LABELS:
        f = sum(1 for r in R if r["arms"][lab]["false_commit"])
        out[lab] = {"solve": round(st.fmean(r["arms"][lab]["correct"] for r in R), 6),
                    "ident": round(st.fmean(r["arms"][lab]["identified"] for r in R), 6),
                    "false_commits": f, "false_rate": round(f / max(len(R), 1), 6),
                    "ops": round(st.fmean(r["arms"][lab]["ops"] for r in R), 1),
                    "probe_ops": round(st.fmean(r["arms"][lab]["probe_ops"] for r in R), 1),
                    "expanded": round(st.fmean(r["arms"][lab]["expanded"] for r in R), 4)}
    return out


def main():
    pub = json.loads((HERE / "CERT2_RESULTS.json").read_text())
    pre = json.loads((HERE / "CERT2_PREREGISTRATION.json").read_text())
    ok = True

    def chk(c, m):
        nonlocal ok
        if not c:
            ok = False; print("FAIL:", m)

    chk(hashlib.sha256((HERE / "CERT2_PREREGISTRATION.json").read_bytes()).hexdigest()
        == pub["prereg_sha256"], "prereg hash")
    chk(pre["status_line"] == STATUS and pub["status_line"] == STATUS, "status")
    chk(pre["external_replications"] == 0 and pub["external_replications"] == 0, "external")
    chk(pre["test_seeds"] == pub["test_seeds"], "seeds")

    rows = []
    for seed in pub["test_seeds"]:
        for kind in KINDS:
            for i in range(PER_KIND):
                t = V.build(kind, seed * 100 + i)
                rows.append({"seed": seed, "kind": kind, "i": i,
                             "arms": {lab: V.evaluate(t, p, k, b, REVISION, seed)
                                      for lab, p, k, b in ARMS}})

    for key in list(KINDS) + ["in_base", "all"]:
        kinds = None if key == "all" else ({"in_base": ("AMBIGUOUS_IN_BASE", "IDENTIFIED_IN_BASE")}
                                           .get(key, (key,)))
        mine, pg = summary(rows, kinds), pub["aggregate"][key]
        chk(mine["n"] == pg["n"], f"{key} n")
        for lab in LABELS:
            for f in ("solve", "ident", "false_rate", "expanded"):
                chk(abs(mine[lab][f] - pg[lab][f]) <= 1e-9, f"{key} {lab} {f}")
            chk(mine[lab]["false_commits"] == pg[lab]["false_commits"], f"{key} {lab} false")
            chk(abs(mine[lab]["ops"] - pg[lab]["ops"]) <= 0.11, f"{key} {lab} ops")
            chk(abs(mine[lab]["probe_ops"] - pg[lab]["probe_ops"]) <= 0.11, f"{key} {lab} probe")

    def fset(lab):
        return sorted({f"{r['seed']}:{r['i']}@{r['kind']}" for r in rows
                       if r["arms"][lab]["false_commit"]})

    for lab in LABELS:
        chk(fset(lab) == pub["false_commit_sets"][lab], f"false set {lab}")

    amb = summary(rows, ("AMBIGUOUS_IN_BASE",)); m = summary(rows, ("MASQUERADE",))
    rd = amb["RANDOM3"]["false_rate"] - amb["CERT"]["false_rate"]
    p = fisher_p(amb["RANDOM3"]["false_commits"], amb["n"], amb["CERT"]["false_commits"], amb["n"])
    chk(abs(rd - pub["primary"]["risk_difference"]) <= 1e-9, "primary rd")
    chk(abs(p - pub["primary"]["fisher_p"]) <= 1e-12, "primary p")
    H = {
        "H1": amb["CERT"]["false_rate"] <= 0.01,
        "H2": amb["RANDOM3"]["false_rate"] >= 0.03,
        "H3": (rd >= 0.03 and p < 0.005),
        "H4": (m["CERT"]["false_rate"] <= 0.03
               and m["PRIOR"]["false_rate"] >= 2 * max(m["CERT"]["false_rate"], 1e-9)),
        "H5": m["CERT"]["probe_ops"] <= 0.6 * m["RANDOM6"]["probe_ops"],
        "H6": fset("CERT") == fset("RANDOM6"),
    }
    verdict = ("CERT2_AMBIGUITY_SOUNDNESS_CONFIRMED"
               if H["H1"] and H["H2"] and H["H3"] and H["H5"] else "NOT_CONFIRMED")
    chk(H == pub["flags"], f"flags {H} vs {pub['flags']}")
    chk(verdict == pub["verdict"], f"verdict {verdict} vs {pub['verdict']}")
    print("replayed", len(rows), "tasks; flags", H, "verdict", verdict)
    print("CERT2 VERIFIED" if ok else "CERT2 VERIFICATION FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
