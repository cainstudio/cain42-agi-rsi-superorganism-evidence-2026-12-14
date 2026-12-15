#!/usr/bin/env python3
"""RSI-CERT-1 driver — separating certificates for sound version-space identification.

Preregisters the confirmatory test, then runs it on fresh drand-derived seeds and writes
CERT1_PREREGISTRATION.json, CERT1_RESULTS.json, and a dev-calibration section.

Hypotheses (frozen before the test seeds are drawn):
  C1  coverage unsoundness: RANDOM3 MASQUERADE false-commit rate >= 2 x CERT and >= 0.02
  C2  certificate soundness: CERT MASQUERADE false-commit rate <= 0.01 and solve >= 0.97
  C3  probe efficiency: CERT probe_ops <= 0.6 x RANDOM6 probe_ops, CERT solve >= RANDOM6 - 0.01
  C4  residual invariance: CERT false-commit task set == RANDOM6 == RANDOM100
  C5  no in-base tax: CERT in-base solve >= 0.99
  C7  labels do not fix unsoundness: RANDOM3 with 8 labels still has false-commit rate
      >= 2 x CERT and >= 0.02 on MASQUERADE
  S2  transfer: on an independent positional bank, random3 separation-failure rate >= 0.30,
      random6 >= 0.10, and a certificate of size <= 4 separates every class pair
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
from cain.meta_evo_v10 import positional_bank as B  # noqa: E402

OUT = REPO / "CAIN42_RSI_CERT1_SEPARATING_CERTIFICATE_2026-12-13"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
DEV_SEEDS = (99301, 99302, 99303, 99304, 99305, 99306)
USED_SEEDS = set(DEV_SEEDS) | {881001, 881002, 881003, 881004, 881005, 881006} | set(range(900001, 900041))
KINDS = ("AMBIGUOUS_IN_BASE", "IDENTIFIED_IN_BASE", "OUT_OF_BASE", "MASQUERADE")
N_TEST = 8
PER_KIND = 32
BUDGET = 4
REVISION = 4
# (label, probe, k, budget)
ARMS = (
    ("PRIOR", "PRIOR", 0, 4),
    ("RANDOM3", "RANDOM", 3, 4),
    ("RANDOM3_L8", "RANDOM", 3, 8),
    ("RANDOM6", "RANDOM", 6, 4),
    ("RANDOM10", "RANDOM", 10, 4),
    ("RANDOM100", "RANDOM", 100, 4),
    ("CERT", "CERT", 0, 4),
)
ARM_LABELS = tuple(a[0] for a in ARMS)


def sha(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def run_one(task, probe, k, budget, seed):
    return S.evaluate(task, probe=probe, k=k, budget=budget, revision=REVISION, seed=seed)


def run_seed(seed):
    rows = []
    for kind in KINDS:
        for i in range(PER_KIND):
            t = D.build_task(kind, seed * 100 + i)
            rows.append({"seed": seed, "kind": kind, "name": t["name"], "i": i,
                         "arms": {lab: run_one(t, p, k, b, seed) for lab, p, k, b in ARMS}})
    return rows


def summarise(rows, kinds=None):
    R = [r for r in rows if kinds is None or r["kind"] in kinds]
    out = {"n": len(R)}
    for lab in ARM_LABELS:
        out[lab] = {
            "solve": round(st.fmean(r["arms"][lab]["correct"] for r in R), 6),
            "ident": round(st.fmean(r["arms"][lab]["identified"] for r in R), 6),
            "false_commits": sum(1 for r in R if r["arms"][lab]["false_commit"]),
            "false_rate": round(sum(1 for r in R if r["arms"][lab]["false_commit"]) / max(len(R), 1), 6),
            "labels": round(st.fmean(r["arms"][lab]["labels"] for r in R), 3),
            "ops": round(st.fmean(r["arms"][lab]["ops"] for r in R), 1),
            "probe_ops": round(st.fmean(r["arms"][lab]["probe_ops"] for r in R), 1),
            "search_ops": round(st.fmean(r["arms"][lab]["search_ops"] for r in R), 1),
            "expanded": round(st.fmean(r["arms"][lab]["expanded"] for r in R), 4),
        }
    return out


def false_set(rows, lab):
    return sorted({f"{r['seed']}:{r['i']}@{r['kind']}" for r in rows if r["arms"][lab]["false_commit"]})


def main():
    OUT.mkdir(exist_ok=True)
    pre_path = OUT / "CERT1_PREREGISTRATION.json"

    if pre_path.exists():
        pre = json.loads(pre_path.read_text())
        seeds = pre["test_seeds"]
        psha = sha(pre_path)
        tsr = pre_path.with_suffix(".tsr")
        ok = tsr.exists() and tsr.stat().st_size > 0
        tsa = pre.get("tsa", "resumed")
        dev = pre["dev_base_rates"]
        print("RESUMED frozen prereg", psha[:16], "seeds", seeds, flush=True)
    else:
        # ---- dev calibration (not the confirmatory test) ----
        dev_rows = []
        for s in DEV_SEEDS:
            dev_rows.extend(run_seed(s))
        dev = {k: summarise(dev_rows, (k,)) for k in KINDS}
        dev["all"] = summarise(dev_rows)
        print("DEV all", json.dumps(dev["all"], indent=1), flush=True)

        # ---- fresh test seeds ----
        beacon = get_drand_beacon()
        bb = bytes.fromhex(beacon["randomness"])
        seeds, i = [], 0
        while len(seeds) < N_TEST:
            s = int.from_bytes(hashlib.sha256(bb + b"|cert1|" + i.to_bytes(4, "big")).digest()[:4],
                               "big") % 80000 + 60000
            if s not in seeds and s not in USED_SEEDS:
                seeds.append(s)
            i += 1

        pre = {
        "schema": "cain42.rsi_cert1.preregistration.v1",
        "organization": "FIRME AI CORPORATION", "status_line": STATUS,
        "study_id": "RSI-CERT-1-SEPARATING-CERTIFICATE",
        "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "question": ("DECIDE-1 left a 9.4% masquerade residual. Is it label-budget exhaustion, "
                     "or unsound version-space identification by a partial probe sample — and "
                     "does a minimal separating certificate remove it?"),
        "prior_generation": ("RSI-DECIDE-1 (query_or_invent.py): identify when survivors agree on a "
                             "20-probe random check set; expand only when the base space is empty."),
        "mechanism": ("Declared operating domain D = lengths 1..32 x 7 deterministic value patterns. "
                      "A separating certificate is a greedy minimal subset of D that separates every "
                      "pair of behaviourally-distinct programs in the current class. Identification on "
                      "the certificate is sound within the class and domain. Comparison arms draw k "
                      "random probes from the same declared domain, or use DECIDE-1's check set."),
        "arms": {lab: {"probe": p, "k": k, "budget": b, "revision": 0 if lab == "PRIOR" else REVISION}
                 for lab, p, k, b in ARMS},
        "hypotheses": {
            "C1": "RANDOM3 MASQ false_rate >= 2 x CERT MASQ false_rate AND >= 0.02",
            "C2": "CERT MASQ false_rate <= 0.01 AND solve >= 0.97",
            "C3": "CERT probe_ops <= 0.6 x RANDOM6 probe_ops AND CERT solve >= RANDOM6 solve - 0.01",
            "C4": "CERT false-commit task set == RANDOM6 == RANDOM100",
            "C5": "CERT in-base solve >= 0.99",
            "C7": "RANDOM3_L8 MASQ false_rate >= 2 x CERT AND >= 0.02 (labels do not fix unsoundness)",
            "S2": ("independent positional bank: random3 separation-failure rate >= 0.30, "
                   "random6 >= 0.10, certificate size <= 4 separates all class pairs"),
        },
        "decision": ("CERT_IDENTIFICATION_SUPPORTED iff C1 and C2 and C3 and C5; PARTIAL iff C2 and C3; "
                     "else NOT_SUPPORTED. C4, C7 and S2 are reported separately."),
        "sample": {"dev_seeds": list(DEV_SEEDS), "n_test_seeds": N_TEST,
                   "tasks_per_kind_per_seed": PER_KIND, "test_seeds_derived_from": beacon},
        "test_seeds": seeds,
        "dev_base_rates": dev,
        "compute_policy": ("every primitive application is charged: model fits, ambiguity-probe "
                           "evaluations, and query-design evaluations. DECIDE-1 charged only fits and "
                           "labels, so its published ops are not comparable; PRIOR is re-scored here."),
        "external_replications": 0, "model_calls": 0,
        "code_sha256": {
            "cain/meta_evo_v10/separating_certificate.py": sha(REPO / "cain/meta_evo_v10/separating_certificate.py"),
            "cain/meta_evo_v10/positional_bank.py": sha(REPO / "cain/meta_evo_v10/positional_bank.py"),
            "cain/meta_evo_v10/query_or_invent.py": sha(REPO / "cain/meta_evo_v10/query_or_invent.py"),
        },
    }
        pre_path.write_text(json.dumps(pre, indent=1) + "\n")
        ok, tsa = tsr_stamp(pre_path)
        psha = sha(pre_path)
        print("prereg", psha[:16], "rfc3161", ok, tsa, "seeds", seeds, flush=True)

    # ---- confirmatory run ----
    rows, per_seed = [], {}
    for s in seeds:
        rr = run_seed(s)
        rows.extend(rr)
        per_seed[str(s)] = {k: summarise(rr, (k,)) for k in KINDS}
        print("seed", s, "done", flush=True)

    agg = {k: summarise(rows, (k,)) for k in KINDS}
    agg["in_base"] = summarise(rows, ("AMBIGUOUS_IN_BASE", "IDENTIFIED_IN_BASE"))
    agg["all"] = summarise(rows)

    # ---- independent-bank transfer (S2) ----
    s2_pairs = B.pair_separation(n_draws=2000, seed=2718)
    s2_audit = B.audit(n_trials=400, seed=31337)

    m = agg["MASQUERADE"]
    ib = agg["in_base"]
    allg = agg["all"]
    cert_f, r3_f, r3l8_f, r6_f, r10_f, r100_f = (m[x]["false_rate"] for x in
                                                 ("CERT", "RANDOM3", "RANDOM3_L8", "RANDOM6", "RANDOM10", "RANDOM100"))
    H = {
        "C1": (r3_f >= 2 * max(cert_f, 1e-9) and r3_f >= 0.02),
        "C2": (cert_f <= 0.01 and m["CERT"]["solve"] >= 0.97),
        "C3": (m["CERT"]["probe_ops"] <= 0.6 * m["RANDOM6"]["probe_ops"]
               and m["CERT"]["solve"] >= m["RANDOM6"]["solve"] - 0.01),
        "C4": (false_set(rows, "CERT") == false_set(rows, "RANDOM6") == false_set(rows, "RANDOM100")),
        "C5": (ib["CERT"]["solve"] >= 0.99),
        "C7": (r3l8_f >= 2 * max(cert_f, 1e-9) and r3l8_f >= 0.02),
        "S2": (s2_pairs["cert_separates"] and s2_pairs["cert_size"] <= 4
               and s2_pairs["random3_fail_rate"] >= 0.30 and s2_pairs["random6_fail_rate"] >= 0.10),
    }
    if H["C1"] and H["C2"] and H["C3"] and H["C5"]:
        verdict = "CERT_IDENTIFICATION_SUPPORTED"
    elif H["C2"] and H["C3"]:
        verdict = "PARTIAL"
    else:
        verdict = "NOT_SUPPORTED"

    res = {
        "schema": "cain42.rsi_cert1.results.v1",
        "organization": "FIRME AI CORPORATION", "status_line": STATUS,
        "study_id": "RSI-CERT-1-SEPARATING-CERTIFICATE",
        "prereg_sha256": psha, "rfc3161_verified": ok, "tsa": tsa,
        "test_seeds": seeds, "n_tasks": len(rows), "n_tasks_per_arm": len(rows),
        "aggregate": agg, "per_seed": per_seed,
        "false_commit_sets": {lab: false_set(rows, lab) for lab in ARM_LABELS},
        "transfer_S2": {"pair_separation": s2_pairs, "survivor_audit": s2_audit},
        "flags": H, "verdict": verdict,
        "charged_ops_all_arms": sum(r["arms"][lab]["ops"] for r in rows for lab in ARM_LABELS),
        "charged_ops_CERT": sum(r["arms"]["CERT"]["ops"] for r in rows),
        "external_replications": 0, "model_calls": 0,
        "rows": rows,
    }
    (OUT / "CERT1_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(agg["MASQUERADE"], indent=1))
    print(json.dumps(agg["all"], indent=1))
    print("flags", H, "verdict", verdict)
    print("S2", json.dumps(s2_pairs, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
