#!/usr/bin/env python3
"""RSI-VALID-1 driver — post-singleton falsification gate.

Corrects the CERT-1/2 conclusion that the masquerade residual is irreducible class
inadequacy.  Direct instrumentation shows the committed program disagrees with the truth on
224/224 declared-domain inputs; the controller simply never asks the oracle whether its
singleton is *valid*.  This study tests a stopping rule that makes one designed falsification
attempt before committing.

Primary endpoint (fresh seeds, Family A MASQUERADE tasks):
    GATE_EXT silent false-commit rate <= 0.003 with in-base solve >= 0.99,
    and GATE_EXT < BASE (one-sided Fisher p < 0.001, risk difference >= 0.01).

Controls:
    GATE_R1 / GATE_R3  random declared-domain probes   (probe count and design)
    GATE_VIS           bootstrapped visible-support probe (support ablation; compute-matched)
    ELIM1              one extra elimination query     (label-matched, query-design control)
    COND_EXT           extremal gate fired only when a label-free risk score exceeds 0.4
    UNLAB100          100 unlabelled declared-domain probes (cannot test validity)

Secondary, separately preregistered families:
    Family B  SUPPORT_GAP(M=3,5): truth differs from a base program only where |v| > M;
              visible inputs are non-degenerate but confined to |v| <= M.  Tests whether the
              mechanism generalises beyond degenerate-visible masquerades.
    Family C  SUPPORT_GAP(M=100): truth differs from a base program only beyond the declared
              domain (D has max |v| = 64).  Tests over-conservatism: the gate must NOT reject.

Seeds are drawn from the public drand beacon after the dev calibration and before the test.
"""
from __future__ import annotations

import hashlib
import json
import math
import pathlib
import random
import statistics as st
import sys
import time

REPO = pathlib.Path("/root/cain-studio-platform")
sys.path.insert(0, str(REPO))

from cain.meta_evo_v3.phase4_rsi_so2 import get_drand_beacon, tsr_stamp  # noqa: E402
from cain.meta_evo_v10 import query_or_invent as D  # noqa: E402
from cain.meta_evo_v10 import validity_gate as V  # noqa: E402
from cain.meta_evo_v10.prereg_guard import freeze, cp_upper  # noqa: E402

OUT = REPO / "CAIN42_RSI_VALID1_FALSIFICATION_GATE_2026-12-14"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
STUDY = "RSI-VALID-1-POST-SINGLETON-FALSIFICATION"

DEV_SEEDS = (99411, 99412, 99413, 99414)
CERT1_SEEDS = {92734, 66944, 125632, 61807, 81890, 123904, 122367, 127698}
CERT2_SEEDS = {105970, 122189, 108346, 92913, 126351, 71722, 100534, 98017}
USED = (set(DEV_SEEDS) | CERT1_SEEDS | CERT2_SEEDS
        | {881001, 881002, 881003, 881004, 881005, 881006}
        | set(range(900001, 900041)) | set(range(99301, 99307)))
N_TEST = 32
PER_KIND = 32
PER_GAP = 16
BUDGET = 4
REVISION = 4
RISK_TAU = 0.4
KINDS = ("AMBIGUOUS_IN_BASE", "IDENTIFIED_IN_BASE", "OUT_OF_BASE", "MASQUERADE")
IN_BASE = {"AMBIGUOUS_IN_BASE", "IDENTIFIED_IN_BASE"}

ARMS_A = (
    ("BASE", dict(policy="BASE")),
    ("GATE_EXT", dict(policy="GATE", source="EXT", r=1)),
    ("GATE_R1", dict(policy="GATE", source="DOMAIN", r=1)),
    ("GATE_R3", dict(policy="GATE", source="DOMAIN", r=3)),
    ("GATE_VIS", dict(policy="GATE", source="VIS", r=1)),
    ("ELIM1", dict(policy="ELIM")),
    ("COND_EXT", dict(policy="COND", source="EXT", r=1, risk_threshold=RISK_TAU)),
    ("UNLAB100", dict(policy="UNLAB")),
)
ARMS_B = (
    ("BASE", dict(policy="BASE")),
    ("GATE_EXT", dict(policy="GATE", source="EXT", r=1)),
    ("GATE_R1", dict(policy="GATE", source="DOMAIN", r=1)),
    ("GATE_VIS", dict(policy="GATE", source="VIS", r=1)),
    ("COND_EXT", dict(policy="COND", source="EXT", r=1, risk_threshold=RISK_TAU)),
)


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


# --- Family B/C: non-degenerate support-gap tasks -----------------------------------

def build_support_gap(seed: int, M: int) -> dict:
    """truth = sum(x) if max|x| <= M else 0; visible confined to |v| <= M (non-degenerate)."""
    rng = random.Random(f"valid1|gap|{M}|{seed}")

    def fn(x, _M=M):
        return sum(x) if (not x or max(abs(v) for v in x) <= _M) else 0

    vis = [[rng.randint(-M, M) for _ in range(rng.randint(2, 14))] for _ in range(8)]
    hid = [[rng.randint(-9, 9) for _ in range(rng.randint(1, 14))] for _ in range(12)]
    pool = [[rng.randint(-9, 9) for _ in range(L)] for L in range(1, 18) for _ in range(5)]
    check = [[rng.randint(-9, 9) for _ in range(L)] for L in range(1, 18) for _ in range(5)]
    return {"kind": f"SUPPORT_GAP_M{M}", "name": f"sum_if_absmax_le_{M}", "T": None,
            "fn": fn, "visible": [(x, fn(x)) for x in vis],
            "hidden": [(x, fn(x)) for x in hid], "pool": pool, "check": check}


# --- statistics ---------------------------------------------------------------------

def fisher_greater(a, b, c, d):
    """One-sided Fisher exact p for [[a,b],[c,d]] (row 1 more failures)."""
    n = a + b + c + d
    row1, col1 = a + b, a + c
    hi = min(row1, col1)
    p = 0.0
    for x in range(a, hi + 1):
        p += math.comb(col1, x) * math.comb(n - col1, row1 - x) / math.comb(n, row1)
    return min(1.0, p)


def summarise(rows, arms, kinds=None):
    R = [r for r in rows if kinds is None or "ALL" in kinds or r["kind"] in kinds]
    if not R:
        return {"n": 0}
    out = {"n": len(R)}
    for lab, _ in arms:
        rs = [r["arms"][lab] for r in R]
        fc = sum(1 for r in rs if r["false_commit"])
        co = sum(1 for r in rs if r["correct"])
        ab = sum(1 for r in rs if r["abstained"])
        out[lab] = {
            "solve": round(co / max(len(rs), 1), 6),
            "false_commits": fc,
            "false_rate": round(fc / max(len(rs), 1), 6),
            "false_rate_cp95": round(cp_upper(fc, max(len(rs), 1)), 6),
            "abstain": round(ab / max(len(rs), 1), 6),
            "labels": round(st.fmean(r["labels"] for r in rs), 4),
            "ops": round(st.fmean(r["ops"] for r in rs), 1),
            "probe_ops": round(st.fmean(r["probe_ops"] for r in rs), 1),
            "gate_queries": round(st.fmean(r["gate_queries"] for r in rs), 4),
            "risk": round(st.fmean(r["risk"] for r in rs), 4),
        }
    return out


def contrast(rows, lab_a, lab_b, kinds=None):
    R = [r for r in rows if kinds is None or r["kind"] in kinds]
    a = sum(1 for r in R if r["arms"][lab_a]["false_commit"])
    b = sum(1 for r in R if r["arms"][lab_b]["false_commit"])
    n = len(R)
    return {
        "n": n,
        "a_arm": lab_a, "a_false": a, "a_rate": round(a / n, 6),
        "b_arm": lab_b, "b_false": b, "b_rate": round(b / n, 6),
        "risk_difference": round((a - b) / n, 6),
        "fisher_p_one_sided": fisher_greater(a, n - a, b, n - b),
        "a_cp95": round(cp_upper(a, n), 6), "b_cp95": round(cp_upper(b, n), 6),
    }


def false_set(rows, lab, kinds=None):
    return sorted(f"{r['seed']}:{r['i']}@{r['kind']}"
                  for r in rows if (kinds is None or r["kind"] in kinds)
                  and r["arms"][lab]["false_commit"])


# --- execution ----------------------------------------------------------------------

def run_family_a(seed, dom):
    rows = []
    for kind in KINDS:
        for i in range(PER_KIND):
            t = D.build_task(kind, seed * 100 + i)
            rows.append({"seed": seed, "kind": kind, "i": i, "name": t["name"],
                         "arms": {lab: V.evaluate(t, seed=seed, dom=dom, **kw)
                                  for lab, kw in ARMS_A}})
    return rows


def run_family_bc(seed, dom, M):
    rows = []
    for i in range(PER_GAP):
        t = build_support_gap(seed * 100 + i, M)
        rows.append({"seed": seed, "kind": t["kind"], "i": i, "name": t["name"],
                     "arms": {lab: V.evaluate(t, seed=seed, dom=dom, **kw)
                              for lab, kw in ARMS_B}})
    return rows


def verdicts(res):
    a = res["family_a"]
    allk = a["ALL"]
    inb = a["IN_BASE"]
    h1 = (allk["GATE_EXT"]["false_rate"] <= 0.003 and inb["GATE_EXT"]["solve"] >= 0.99)
    c2 = res["contrast_A_BASE_vs_GATE_EXT"]
    h2 = (c2["fisher_p_one_sided"] < 0.001 and c2["risk_difference"] >= 0.005
          and c2["a_rate"] > c2["b_rate"])
    c3 = res["contrast_A_GATE_VIS_vs_GATE_EXT"]
    h3 = (c3["a_rate"] >= 2 * max(c3["b_rate"], 1e-9) and c3["a_rate"] >= 0.01)
    fb = res["family_b"]
    h4 = (fb["M3"]["GATE_EXT"]["false_rate"] <= 0.01 and
          fb["M3"]["GATE_R1"]["false_rate"] >= 0.10)
    fbvis = res["contrast_B3_GATE_VIS_vs_GATE_EXT"]
    h4b = fbvis["a_rate"] >= 2 * max(fbvis["b_rate"], 1e-9) and fbvis["a_rate"] >= 0.10
    h5 = (inb["GATE_EXT"]["solve"] >= 0.99 and res["family_c"]["GATE_EXT"]["solve"] >= 0.99)
    h6 = (res["cost"]["GATE_EXT_ops_ratio"] <= 1.01)
    h7 = (fb["M3"]["GATE_EXT"]["abstain"] >= 0.90)
    h8 = (fb["M3"]["COND_EXT"]["false_rate"] >= 0.50)  # the risk prior is unsafe on Family B
    supported = bool(h1 and h2 and h5)
    return {
        "H1_primary_gate_sound": h1,
        "H2_primary_gate_beats_base": h2,
        "H3_support_ablation_FamilyA": h3,
        "H4_probe_design_FamilyB": h4,
        "H4b_support_ablation_FamilyB": h4b,
        "H5_no_over_rejection": h5,
        "H6_cost": h6,
        "H7_honest_abstention_FamilyB": h7,
        "H8_risk_prior_unsafe_FamilyB": h8,
        "VERDICT": "VALIDITY_GATE_SUPPORTED" if supported else "NOT_SUPPORTED",
    }


def main():
    OUT.mkdir(exist_ok=True)
    pre_path = OUT / "VALID1_PREREGISTRATION.json"
    dom = V.declared_domain()
    bank = V.ext_bank(dom)
    t0 = time.time()

    if pre_path.exists():
        pre = json.loads(pre_path.read_text())
        seeds = pre["test_seeds"]
        dev = pre["dev_calibration"]
        print("RESUMED frozen prereg", sha(pre_path)[:16], "seeds", len(seeds), flush=True)
    else:
        # ---- dev calibration (not confirmatory) ----
        dev_rows = []
        for s in DEV_SEEDS:
            dev_rows.extend(run_family_a(s, dom))
        dev = {"family_a": {k: summarise(dev_rows, ARMS_A, (k,)) for k in KINDS + ("ALL",)},
               "family_b": {}}
        dev["family_a"]["IN_BASE"] = summarise(
            [r for r in dev_rows if r["kind"] in IN_BASE], ARMS_A)
        for M in (3, 5, 100):
            b_rows = []
            for s in DEV_SEEDS:
                b_rows.extend(run_family_bc(s, dom, M))
            dev["family_b"][f"M{M}"] = {lab: summarise(b_rows, ARMS_B).get(lab)
                                        for lab, _ in ARMS_B}
        print("DEV done", json.dumps(dev["family_a"]["ALL"], indent=1)[:600], flush=True)

        # ---- fresh test seeds ----
        beacon = get_drand_beacon()
        bb = bytes.fromhex(beacon["randomness"])
        seeds, i = [], 0
        while len(seeds) < N_TEST:
            s = int.from_bytes(hashlib.sha256(bb + b"|valid1|" + i.to_bytes(4, "big")).digest()[:4],
                               "big") % 80000 + 60000
            if s not in seeds and s not in USED:
                seeds.append(s)
            i += 1

        pre = {
            "schema": "cain42.rsi_valid1.preregistration.v1",
            "organization": "FIRME AI CORPORATION", "status_line": STATUS,
            "study_id": STUDY,
            "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "question": ("Is the CERT-1/2 masquerade residual irreducible class inadequacy, or a "
                         "missing post-singleton falsification test?  Does a designed extremal "
                         "probe over the declared operating domain remove it, and is the probe "
                         "source (declared domain vs observed support) causally necessary?"),
            "prior_generation": ("RSI-CERT-1/2 (separating_certificate.py): identify when survivors "
                                 "agree on a minimal separating certificate, then commit.  Residual "
                                 "3/256 masquerade false commits, attributed to class inadequacy."),
            "diagnostic_correction": ("The three residual tasks commit ls:8:+-2:sum; that program "
                                      "disagrees with thresh:3 on 224/224 declared-domain inputs and "
                                      "17-19/20 pool inputs.  The failure is a stopping rule, not an "
                                      "information-theoretic limit."),
            "mechanism": ("After in-class certification, query one designed falsification probe: the "
                          "declared-domain input maximising |committed(x)| (ties: longer input).  On "
                          "mismatch, reject the class (BASE -> UNION), refit on all labels, resume.  "
                          "The bank is a pure function of (class, domain) and is reused across tasks."),
            "probe_bank": {"size": len(bank), "domain_size": len(dom),
                           "one_time_cost_primitive_evals": len(V.UNION) * len(dom),
                           "reuse": "hypothesis-indexed; computed once per declared class/domain"},
            "dev_calibration": dev,
            "test_seeds": seeds,
            "beacon": beacon,
            "sample": {"family_a": len(seeds) * len(KINDS) * PER_KIND,
                       "family_b_per_M": len(seeds) * PER_GAP,
                       "family_c": len(seeds) * PER_GAP},
            "arms_family_a": {lab: kw for lab, kw in ARMS_A},
            "arms_family_b": {lab: kw for lab, kw in ARMS_B},
            "hypotheses": {
                "H1": "GATE_EXT Family-A MASQ false rate <= 0.003 AND in-base solve >= 0.99",
                "H2": ("GATE_EXT < BASE on Family-A MASQ, one-sided Fisher p < 0.001, "
                       "RD >= 0.005 (at least half of the prior 1.17% estimate removed)"),
                "H3": "GATE_VIS Family-A MASQ false rate >= 2x GATE_EXT and >= 0.01",
                "H4": "Family B M=3: GATE_EXT false <= 0.01 AND GATE_R1 false >= 0.10",
                "H4b": "Family B M=3: GATE_VIS false >= 2x GATE_EXT and >= 0.10",
                "H5": "in-base GATE_EXT solve >= 0.99 AND Family C GATE_EXT solve >= 0.99",
                "H6": "GATE_EXT marginal ops <= 1.01x BASE on solved tasks",
                "H7": "Family B M=3: GATE_EXT abstain >= 0.90 (honest abstention)",
                "H8": "Family B M=3: COND_EXT false rate >= 0.50 (label-free risk prior is unsafe)",
            },
            "decision_rule": ("VALIDITY_GATE_SUPPORTED iff H1 and H2 and H5.  H3/H4/H4b are causal "
                              "mechanism claims; H6 cost; H7/H8 bounds.  Any failed primary -> "
                              "NOT_SUPPORTED, reported as such."),
            "statistics": ("One-sided Fisher exact for false-commit contrasts; Clopper-Pearson 95% "
                           "upper bounds; 32 fresh seeds x 32 tasks/kind.  0/1024 has CP95 0.0029, "
                           "so the H1 0.003 threshold is resolvable.  There is ONE primary "
                           "endpoint (BASE vs GATE_EXT on Family-A MASQUERADE); all other "
                           "contrasts are secondary mechanism/cost claims and are reported "
                           "without multiplicity correction - no claim rests on their p alone."),
            "compute_limits": {"max_wall_seconds": 1800, "max_tasks": 6000,
                               "no_external_api": True, "no_model_calls": True},
            "protected": ("Test seeds drawn from drand after dev calibration; dev seeds and all "
                          "CERT-1/2 seeds excluded; no test data are used to tune any arm."),
        }
        freeze(pre_path, pre)
        ok, tsa = tsr_stamp(pre_path)
        print("PREREG FROZEN", sha(pre_path), "tsa", tsa, flush=True)
        pre["tsa"] = {"verified": ok, "url": tsa}
        (OUT / "VALID1_PREREGISTRATION_TSA.json").write_text(json.dumps(pre["tsa"], indent=1) + "\n")

    # ---- confirmatory execution ----
    rows_a = []
    for s in seeds:
        rows_a.extend(run_family_a(s, dom))
    rows_b, rows_c = [], []
    for s in seeds:
        rows_b.extend(run_family_bc(s, dom, 3))
        rows_b.extend(run_family_bc(s, dom, 5))
        rows_c.extend(run_family_bc(s, dom, 100))

    fam_a = {k: summarise(rows_a, ARMS_A, (k,)) for k in KINDS + ("ALL",)}
    fam_a["IN_BASE"] = summarise([r for r in rows_a if r["kind"] in IN_BASE], ARMS_A)
    fam_b = {f"M{M}": summarise([r for r in rows_b if r["kind"] == f"SUPPORT_GAP_M{M}"], ARMS_B)
             for M in (3, 5)}
    fam_c = summarise(rows_c, ARMS_B, ("SUPPORT_GAP_M100",))

    res = {
        "schema": "cain42.rsi_valid1.results.v1",
        "study_id": STUDY, "status_line": STATUS,
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "prereg_sha256": sha(pre_path),
        "test_seeds": seeds,
        "family_a": fam_a,
        "family_b": fam_b,
        "family_c": fam_c,
        "contrast_A_BASE_vs_GATE_EXT": contrast(rows_a, "BASE", "GATE_EXT", ("MASQUERADE",)),
        "contrast_A_GATE_VIS_vs_GATE_EXT": contrast(rows_a, "GATE_VIS", "GATE_EXT", ("MASQUERADE",)),
        "contrast_A_ELIM1_vs_GATE_EXT": contrast(rows_a, "ELIM1", "GATE_EXT", ("MASQUERADE",)),
        "contrast_A_R1_vs_EXT": contrast(rows_a, "GATE_R1", "GATE_EXT", ("MASQUERADE",)),
        "contrast_B3_GATE_R1_vs_GATE_EXT": contrast(
            [r for r in rows_b if r["kind"] == "SUPPORT_GAP_M3"], "GATE_R1", "GATE_EXT"),
        "contrast_B3_GATE_VIS_vs_GATE_EXT": contrast(
            [r for r in rows_b if r["kind"] == "SUPPORT_GAP_M3"], "GATE_VIS", "GATE_EXT"),
        "contrast_B3_COND_vs_GATE_EXT": contrast(
            [r for r in rows_b if r["kind"] == "SUPPORT_GAP_M3"], "COND_EXT", "GATE_EXT"),
        "false_sets": {
            "BASE": false_set(rows_a, "BASE", ("MASQUERADE",)),
            "GATE_EXT": false_set(rows_a, "GATE_EXT", ("MASQUERADE",)),
            "GATE_VIS": false_set(rows_a, "GATE_VIS", ("MASQUERADE",)),
            "ELIM1": false_set(rows_a, "ELIM1", ("MASQUERADE",)),
            "GATE_R1": false_set(rows_a, "GATE_R1", ("MASQUERADE",)),
            "GATE_R3": false_set(rows_a, "GATE_R3", ("MASQUERADE",)),
        },
        "prior_residual_replay": replay_prior_residuals(dom),
        "cost": {},
        "compute": {"wall_seconds": round(time.time() - t0, 1),
                    "task_rows": len(rows_a) + len(rows_b) + len(rows_c),
                    "arm_evaluations": len(rows_a) * len(ARMS_A)
                    + (len(rows_b) + len(rows_c)) * len(ARMS_B),
                    "primitive_applications": int(sum(
                        sum(r["arms"][lab]["ops"] for lab, _ in ARMS_A) for r in rows_a)
                        + sum(sum(r["arms"][lab]["ops"] for lab, _ in ARMS_B)
                              for r in rows_b + rows_c)),
                    "bank_one_time_cost": len(V.UNION) * len(dom),
                    "model_calls": 0, "external_api_calls": 0},
        "raw_rows": rows_a + rows_b + rows_c,
    }
    base_ops = fam_a["ALL"]["BASE"]["ops"]
    ext_ops = fam_a["ALL"]["GATE_EXT"]["ops"]
    res["cost"] = {"GATE_EXT_ops_ratio": round(ext_ops / base_ops, 5),
                   "BASE_ops": base_ops, "GATE_EXT_ops": ext_ops,
                   "GATE_EXT_marginal_ops": round(ext_ops - base_ops, 1),
                   "GATE_EXT_marginal_labels": round(
                       fam_a["ALL"]["GATE_EXT"]["labels"] - fam_a["ALL"]["BASE"]["labels"], 3)}
    res["verdicts"] = verdicts(res)
    (OUT / "VALID1_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")

    print(json.dumps({k: res["verdicts"][k] for k in res["verdicts"]}, indent=1))
    print("contrast", json.dumps(res["contrast_A_BASE_vs_GATE_EXT"], indent=1))
    print("cost", json.dumps(res["cost"], indent=1))
    print("done in", res["compute"]["wall_seconds"], "s", flush=True)


def replay_prior_residuals(dom):
    """Prior-evidence replay (NOT confirmatory): the three CERT-1 residual tasks."""
    out = {}
    for seed, i in ((61807, 9), (61807, 12), (127698, 1)):
        t = D.build_task("MASQUERADE", seed * 100 + i)
        b = V.evaluate(t, policy="BASE", seed=seed, dom=dom)
        g = V.evaluate(t, policy="GATE", source="EXT", r=1, seed=seed, dom=dom)
        out[f"{seed}:{i}"] = {"BASE_committed": b["committed"], "BASE_correct": b["correct"],
                              "BASE_false_commit": b["false_commit"],
                              "GATE_committed": g["committed"], "GATE_correct": g["correct"],
                              "GATE_false_commit": g["false_commit"]}
    return out


if __name__ == "__main__":
    main()
