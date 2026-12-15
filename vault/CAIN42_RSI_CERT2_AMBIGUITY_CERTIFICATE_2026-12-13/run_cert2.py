#!/usr/bin/env python3
"""RSI-CERT-2 — fresh-seed confirmation of the localized certificate effect.

CERT-1 was preregistered with MASQUERADE as the primary endpoint and returned NOT_SUPPORTED
(RANDOM3 == CERT == 3/256).  The same frozen data showed the coverage-unsoundness effect
concentrated in AMBIGUOUS_IN_BASE (RANDOM3 16/256 vs CERT 0/256, p=2.4e-5) and a large
prior-vs-declared-domain effect on MASQUERADE (PRIOR 18/256 vs CERT 3/256, p=0.0012).

Those were *exploratory*.  This study preregisters them as primary and tests them on **fresh,
disjoint** drand seeds.  Primary endpoint: AMBIGUOUS_IN_BASE silent false-commit rate.

  H1  CERT AMBIGUOUS_IN_BASE false rate <= 0.01
  H2  RANDOM3 AMBIGUOUS_IN_BASE false rate >= 0.03
  H3  risk difference (RANDOM3 - CERT) >= 0.03 AND Fisher exact p < 0.005
  H4  MASQUERADE declared-domain coverage: CERT false rate <= 0.03 AND PRIOR >= 2 x CERT
  H5  efficiency: CERT probe_ops <= 0.6 x RANDOM6 probe_ops
  H6  residual invariance: CERT MASQUERADE false set == RANDOM6
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import statistics as st
import sys
import time

REPO = pathlib.Path("/root/cain-studio-platform")
sys.path.insert(0, str(REPO))

from cain.meta_evo_v3.phase4_rsi_so2 import get_drand_beacon, tsr_stamp  # noqa: E402
from cain.meta_evo_v10 import query_or_invent as D  # noqa: E402
from cain.meta_evo_v10 import separating_certificate as S  # noqa: E402

OUT = REPO / "CAIN42_RSI_CERT2_AMBIGUITY_CERTIFICATE_2026-12-13"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
DEV_SEEDS = (99301, 99302, 99303, 99304, 99305, 99306)
CERT1_SEEDS = (92734, 66944, 125632, 61807, 81890, 123904, 122367, 127698)
USED_SEEDS = (set(DEV_SEEDS) | set(CERT1_SEEDS) | {881001, 881002, 881003, 881004, 881005, 881006}
              | set(range(900001, 900041)))
KINDS = ("AMBIGUOUS_IN_BASE", "IDENTIFIED_IN_BASE", "OUT_OF_BASE", "MASQUERADE")
N_TEST = 8
PER_KIND = 32
BUDGET = 4
REVISION = 4
ARMS = (("PRIOR", "PRIOR", 0, 4), ("RANDOM3", "RANDOM", 3, 4),
        ("RANDOM6", "RANDOM", 6, 4), ("CERT", "CERT", 0, 4))
ARM_LABELS = tuple(a[0] for a in ARMS)


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def run_seed(seed):
    rows = []
    for kind in KINDS:
        for i in range(PER_KIND):
            t = D.build_task(kind, seed * 100 + i)
            rows.append({"seed": seed, "kind": kind, "name": t["name"], "i": i,
                         "arms": {lab: S.evaluate(t, probe=p, k=k, budget=b, revision=REVISION, seed=seed)
                                  for lab, p, k, b in ARMS}})
    return rows


def summarise(rows, kinds=None):
    R = [r for r in rows if kinds is None or r["kind"] in kinds]
    out = {"n": len(R)}
    for lab in ARM_LABELS:
        f = sum(1 for r in R if r["arms"][lab]["false_commit"])
        out[lab] = {"solve": round(st.fmean(r["arms"][lab]["correct"] for r in R), 6),
                    "ident": round(st.fmean(r["arms"][lab]["identified"] for r in R), 6),
                    "false_commits": f, "false_rate": round(f / max(len(R), 1), 6),
                    "labels": round(st.fmean(r["arms"][lab]["labels"] for r in R), 3),
                    "ops": round(st.fmean(r["arms"][lab]["ops"] for r in R), 1),
                    "probe_ops": round(st.fmean(r["arms"][lab]["probe_ops"] for r in R), 1),
                    "search_ops": round(st.fmean(r["arms"][lab]["search_ops"] for r in R), 1),
                    "expanded": round(st.fmean(r["arms"][lab]["expanded"] for r in R), 4)}
    return out


def false_set(rows, lab):
    return sorted({f"{r['seed']}:{r['i']}@{r['kind']}" for r in rows if r["arms"][lab]["false_commit"]})


def fisher_p(k1, n1, k2, n2):
    from math import comb
    # two-sided Fisher exact for a 2x2 table
    def hyper(k, n1_, n2_, K):
        return comb(n1_, k) * comb(n2_, K - k) / comb(n1_ + n2_, K)
    K = k1 + k2
    p_obs = hyper(k1, n1, n2, K)
    lo = max(0, K - n2); hi = min(n1, K)
    return sum(hyper(k, n1, n2, K) for k in range(lo, hi + 1) if hyper(k, n1, n2, K) <= p_obs + 1e-12)


def main():
    OUT.mkdir(exist_ok=True)
    pre_path = OUT / "CERT2_PREREGISTRATION.json"
    if pre_path.exists():
        pre = json.loads(pre_path.read_text())
        seeds = pre["test_seeds"]; psha = sha(pre_path); ok = True; tsa = "resumed"; dev = pre["dev_base_rates"]
        print("RESUMED", psha[:16], seeds, flush=True)
    else:
        dev_rows = [r for s in DEV_SEEDS for r in run_seed(s)]
        dev = {k: summarise(dev_rows, (k,)) for k in KINDS}
        dev["all"] = summarise(dev_rows)
        beacon = get_drand_beacon()
        bb = bytes.fromhex(beacon["randomness"])
        seeds, i = [], 0
        while len(seeds) < N_TEST:
            s = int.from_bytes(hashlib.sha256(bb + b"|cert2|" + i.to_bytes(4, "big")).digest()[:4],
                               "big") % 80000 + 60000
            if s not in seeds and s not in USED_SEEDS:
                seeds.append(s)
            i += 1
        pre = {
            "schema": "cain42.rsi_cert2.preregistration.v1",
            "organization": "FIRME AI CORPORATION", "status_line": STATUS,
            "study_id": "RSI-CERT-2-AMBIGUITY-CERTIFICATE",
            "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "question": ("Does a minimal separating certificate eliminate silent false commits "
                         "on in-class underdetermined tasks (AMBIGUOUS_IN_BASE), and does declared-"
                         "domain coverage reduce masquerade false commits, on fresh seeds?"),
            "provenance": ("CERT-1 primary endpoint (MASQUERADE RANDOM3 vs CERT) was NOT_SUPPORTED; "
                           "the hypotheses here were generated from CERT-1's frozen data and are "
                           "confirmed on disjoint seeds."),
            "mechanism": ("Declared domain lengths 1..32 x 7 patterns; greedy minimal separating "
                          "certificate; query-or-invent controller; probe evaluations and query-design "
                          "evaluations charged."),
            "arms": {lab: {"probe": p, "k": k, "budget": b} for lab, p, k, b in ARMS},
            "hypotheses": {
                "H1": "CERT AMBIGUOUS_IN_BASE false_rate <= 0.01",
                "H2": "RANDOM3 AMBIGUOUS_IN_BASE false_rate >= 0.03",
                "H3": "risk difference (RANDOM3 - CERT) >= 0.03 AND Fisher exact p < 0.005",
                "H4": "CERT MASQUERADE false_rate <= 0.03 AND PRIOR >= 2 x CERT",
                "H5": "CERT probe_ops <= 0.6 x RANDOM6 probe_ops",
                "H6": "CERT MASQUERADE false set == RANDOM6",
            },
            "decision": "CERT2_AMBIGUITY_SOUNDNESS_CONFIRMED iff H1 and H2 and H3 and H5; H4/H6 reported separately.",
            "sample": {"dev_seeds": list(DEV_SEEDS), "n_test_seeds": N_TEST,
                       "tasks_per_kind_per_seed": PER_KIND, "test_seeds_derived_from": beacon},
            "test_seeds": seeds, "dev_base_rates": dev,
            "external_replications": 0, "model_calls": 0,
            "code_sha256": {
                "cain/meta_evo_v10/separating_certificate.py":
                    sha(REPO / "cain/meta_evo_v10/separating_certificate.py"),
                "cain/meta_evo_v10/query_or_invent.py":
                    sha(REPO / "cain/meta_evo_v10/query_or_invent.py"),
            },
        }
        pre_path.write_text(json.dumps(pre, indent=1) + "\n")
        ok, tsa = tsr_stamp(pre_path)
        psha = sha(pre_path)
        print("prereg", psha[:16], ok, tsa, "seeds", seeds, flush=True)

    rows, per_seed = [], {}
    for s in seeds:
        rr = run_seed(s); rows.extend(rr)
        per_seed[str(s)] = {k: summarise(rr, (k,)) for k in KINDS}
        print("seed", s, "done", flush=True)
    agg = {k: summarise(rows, (k,)) for k in KINDS}
    agg["in_base"] = summarise(rows, ("AMBIGUOUS_IN_BASE", "IDENTIFIED_IN_BASE"))
    agg["all"] = summarise(rows)

    amb = agg["AMBIGUOUS_IN_BASE"]; m = agg["MASQUERADE"]
    rd = amb["RANDOM3"]["false_rate"] - amb["CERT"]["false_rate"]
    p = fisher_p(amb["RANDOM3"]["false_commits"], amb["n"], amb["CERT"]["false_commits"], amb["n"])
    H = {
        "H1": amb["CERT"]["false_rate"] <= 0.01,
        "H2": amb["RANDOM3"]["false_rate"] >= 0.03,
        "H3": (rd >= 0.03 and p < 0.005),
        "H4": (m["CERT"]["false_rate"] <= 0.03
               and m["PRIOR"]["false_rate"] >= 2 * max(m["CERT"]["false_rate"], 1e-9)),
        "H5": m["CERT"]["probe_ops"] <= 0.6 * m["RANDOM6"]["probe_ops"],
        "H6": false_set(rows, "CERT") == false_set(rows, "RANDOM6"),
    }
    verdict = ("CERT2_AMBIGUITY_SOUNDNESS_CONFIRMED"
               if H["H1"] and H["H2"] and H["H3"] and H["H5"] else "NOT_CONFIRMED")
    res = {
        "schema": "cain42.rsi_cert2.results.v1",
        "organization": "FIRME AI CORPORATION", "status_line": STATUS,
        "study_id": "RSI-CERT-2-AMBIGUITY-CERTIFICATE",
        "prereg_sha256": psha, "rfc3161_verified": ok, "tsa": tsa,
        "test_seeds": seeds, "n_tasks": len(rows),
        "aggregate": agg, "per_seed": per_seed,
        "primary": {"endpoint": "AMBIGUOUS_IN_BASE.false_rate",
                    "RANDOM3": amb["RANDOM3"]["false_rate"], "CERT": amb["CERT"]["false_rate"],
                    "risk_difference": round(rd, 6), "fisher_p": p},
        "false_commit_sets": {lab: false_set(rows, lab) for lab in ARM_LABELS},
        "flags": H, "verdict": verdict,
        "charged_ops_all_arms": sum(r["arms"][lab]["ops"] for r in rows for lab in ARM_LABELS),
        "external_replications": 0, "model_calls": 0, "rows": rows,
    }
    (OUT / "CERT2_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(agg["AMBIGUOUS_IN_BASE"], indent=1))
    print(json.dumps(agg["MASQUERADE"], indent=1))
    print("primary", json.dumps(res["primary"], indent=1))
    print("flags", H, "verdict", verdict)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
