#!/usr/bin/env python3
"""RSI-CRITIC-1 — adequacy-conditioned commitment.

Runs the frozen confirmatory study described in CRITIC1_PREREGISTRATION.json.

Sequence (the preregistration is written exactly once, before any confirmatory task exists):
  1. dev calibration on 8 disclosed development seeds (the same kind of run as the pilot)
  2. derive 36 fresh test seeds from the public drand beacon, excluding every seed found in
     prior preregistrations and the development seeds
  3. freeze the preregistration (prereg_guard refuses to overwrite) and RFC-3161 timestamp it
  4. run the confirmatory arms, checkpointing each seed to CHECKPOINT.jsonl (resumable)
  5. compute aggregates, paired tests, power bounds, flags and the frozen verdict

Honest accounting: labels, probe evaluations, query-design evaluations, audit evaluations and
filter passes are all charged; `audit_ops` and `critic_ops` are subsets of `ops`.
"""
from __future__ import annotations

import hashlib
import json
import math
import pathlib
import statistics as st
import sys
import time
from math import comb

REPO = pathlib.Path("/root/cain-studio-platform")
sys.path.insert(0, str(REPO))

from cain.meta_evo_v3.phase4_rsi_so2 import get_drand_beacon, tsr_stamp  # noqa: E402
from cain.meta_evo_v10 import adequacy_critic as A  # noqa: E402
from cain.meta_evo_v10.prereg_guard import freeze, required_n, cp_upper  # noqa: E402

OUT = REPO / "CAIN42_RSI_CRITIC1_ADEQUACY_2026-12-13"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
DEV_SEEDS = (99401, 99402, 99403, 99404, 99405, 99406, 99407, 99408)
MAIN_KINDS = ("AMBIGUOUS_IN_BASE", "IDENTIFIED_IN_BASE", "OUT_OF_BASE", "MASQUERADE")
SECONDARY_KINDS = ("MASQUERADE_PARITY", "MASQUERADE_OUTSIDE")
PER_SEED = {"AMBIGUOUS_IN_BASE": 32, "IDENTIFIED_IN_BASE": 32, "OUT_OF_BASE": 32,
            "MASQUERADE": 128, "MASQUERADE_PARITY": 32, "MASQUERADE_OUTSIDE": 32}
N_TEST = 28
BUDGET, REVISION, MAX_LABELS = 4, 4, 12
TAU, CAP = 0.10, 1
AUDIT = (A.AUDIT_N_POOL, A.AUDIT_N_DOM)
COMPUTE_CEILING = 150_000_000

MAIN_ARMS = (("CERT", "CERT", {}), ("CERT_FIXED", "CERT_FIXED", {}),
             ("PRIOR", "PRIOR", {}),
             ("RISK_INSTRUMENT", "RISK_ABSTAIN", {"tau": 2.0}),
             ("RISK_ABSTAIN", "RISK_ABSTAIN", {"tau": TAU}),
             ("RISK_QUERY_C1", "RISK_QUERY", {"tau": TAU, "cap": 1}),
             ("RISK_QUERY_C2", "RISK_QUERY", {"tau": TAU, "cap": 2}),
             ("POST_RANDOM1", "POST_RANDOM", {"k": 1}),
             ("POST_RANDOM2", "POST_RANDOM", {"k": 2}),
             ("INCLASS_RISK", "INCLASS_RISK", {"tau": TAU}))
SECONDARY_ARMS = (("CERT", "CERT", {}), ("CERT_FIXED", "CERT_FIXED", {}),
                  ("RISK_QUERY_C1", "RISK_QUERY", {"tau": TAU, "cap": 1}),
                  ("POST_RANDOM1", "POST_RANDOM", {"k": 1}))
MAIN_LABELS = tuple(a[0] for a in MAIN_ARMS)
SEC_LABELS = tuple(a[0] for a in SECONDARY_ARMS)


def sha(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def build(kind: str, seed: int, i: int):
    t = A.build_task(kind, seed * 100 + i)
    t["seed"] = seed
    return t


def run_arm(task, label, policy, kw):
    return A.evaluate(task, policy=policy, budget=BUDGET, revision=REVISION,
                      seed=task["seed"], max_labels=MAX_LABELS, **kw)


def run_seed(seed):
    rows = []
    for kind in MAIN_KINDS:
        for i in range(PER_SEED[kind]):
            t = build(kind, seed, i)
            rows.append({"seed": seed, "kind": kind, "i": i, "name": t["name"],
                         "arms": {lab: run_arm(t, lab, pol, kw) for lab, pol, kw in MAIN_ARMS}})
    return rows


def run_secondary_seed(seed):
    rows = []
    for kind in SECONDARY_KINDS:
        for i in range(PER_SEED[kind]):
            t = build(kind, seed, i)
            rows.append({"seed": seed, "kind": kind, "i": i, "name": t["name"],
                         "arms": {lab: run_arm(t, lab, pol, kw)
                                  for lab, pol, kw in SECONDARY_ARMS}})
    return rows


def summarise(rows, arms, kinds=None):
    R = [r for r in rows if kinds is None or r["kind"] in kinds]
    out = {"n": len(R)}
    for lab in arms:
        f = sum(1 for r in R if r["arms"][lab]["false_commit"])
        ab = sum(1 for r in R if not r["arms"][lab]["identified"])
        out[lab] = {"solve": round(st.fmean(r["arms"][lab]["correct"] for r in R), 6),
                    "ident": round(st.fmean(r["arms"][lab]["identified"] for r in R), 6),
                    "false_commits": f, "false_rate": round(f / max(len(R), 1), 6),
                    "abstain_rate": round(ab / max(len(R), 1), 6),
                    "labels": round(st.fmean(r["arms"][lab]["labels"] for r in R), 4),
                    "extra": round(st.fmean(r["arms"][lab]["extra"] for r in R), 4),
                    "ops": round(st.fmean(r["arms"][lab]["ops"] for r in R), 2),
                    "probe_ops": round(st.fmean(r["arms"][lab]["probe_ops"] for r in R), 2),
                    "search_ops": round(st.fmean(r["arms"][lab]["search_ops"] for r in R), 2),
                    "audit_ops": round(st.fmean(r["arms"][lab]["audit_ops"] for r in R), 2),
                    "critic_ops": round(st.fmean(r["arms"][lab]["critic_ops"] for r in R), 2),
                    "expanded": round(st.fmean(r["arms"][lab]["expanded"] for r in R), 4)}
    return out


def false_set(rows, lab):
    return sorted({f"{r['seed']}:{r['i']}@{r['kind']}" for r in rows
                   if r["arms"][lab]["false_commit"]})


def fisher_p(k1, n1, k2, n2):
    def h(k):
        return comb(n1, k) * comb(n2, k1 + k2 - k) / comb(n1 + n2, k1 + k2)
    K = k1 + k2
    p = h(k1)
    return sum(h(k) for k in range(max(0, K - n2), min(n1, K) + 1) if h(k) <= p + 1e-12)


def binom_two_sided(k, n, p):
    if n == 0:
        return 1.0
    def pmf(x):
        return comb(n, x) * p ** x * (1 - p) ** (n - x)
    obs = pmf(k)
    return min(1.0, sum(pmf(x) for x in range(n + 1) if pmf(x) <= obs + 1e-15))


def cp_lower(k, n, alpha=0.05):
    """Exact one-sided Clopper-Pearson lower bound for k successes in n trials."""
    if k == 0:
        return 0.0
    if k == n:
        return alpha ** (1.0 / n)
    lo, hi = k / n, 1.0
    for _ in range(200):
        mid = (lo + hi) / 2
        cdf = sum(math.exp(math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1)
                           + i * math.log(mid) + (n - i) * math.log(1 - mid))
                  for i in range(k + 1))
        if cdf < alpha:
            lo = mid
        else:
            hi = mid
    return lo


def collect_used_seeds():
    used = set(DEV_SEEDS) | {92734, 66944, 125632, 61807, 81890, 123904, 122367, 127698,
                             99301, 99302, 99303, 99304, 99305, 99306}
    for p in sorted(REPO.glob("CAIN42_RSI_*/*PREREGISTRATION*.json")):
        try:
            d = json.loads(p.read_text())
        except Exception:
            continue
        stack = [d]
        while stack:
            x = stack.pop()
            if isinstance(x, dict):
                for k, v in x.items():
                    if isinstance(v, list) and ("seed" in k.lower()):
                        used.update(v for v in v if isinstance(v, int))
                    elif isinstance(v, (dict, list)):
                        stack.append(v)
            elif isinstance(x, list):
                stack.extend(v for v in x if isinstance(v, (dict, list)))
    return used


def derive_seeds(beacon, used, n=N_TEST):
    b = bytes.fromhex(beacon["randomness"])
    seeds, i = [], 0
    while len(seeds) < n:
        s = int.from_bytes(hashlib.sha256(b + b"|critic1|" + i.to_bytes(4, "big")).digest()[:4],
                           "big") % 80000 + 60000
        if s not in used and s not in seeds:
            seeds.append(s)
        i += 1
    return seeds


def main():
    OUT.mkdir(exist_ok=True)
    pre_path = OUT / "CRITIC1_PREREGISTRATION.json"

    if pre_path.exists():
        pre = json.loads(pre_path.read_text())
        seeds = pre["test_seeds"]
        psha = sha(pre_path)
        fz = OUT / "CRITIC1_FREEZE.json"
        freeze_rec = json.loads(fz.read_text()) if fz.exists() else {"rfc3161_verified": False,
                                                                    "tsa": "unknown"}
        print("RESUMED", psha[:16], len(seeds), "seeds", flush=True)
    else:
        # ---- dev calibration (disclosed; never part of the confirmatory sample) ----
        dev_rows, dev_sec = [], []
        for s in DEV_SEEDS:
            dev_rows.extend(run_seed(s))
            dev_sec.extend(run_secondary_seed(s))
        dev = {k: summarise(dev_rows, MAIN_LABELS, (k,)) for k in MAIN_KINDS}
        dev["all"] = summarise(dev_rows, MAIN_LABELS)
        dev["secondary"] = {k: summarise(dev_sec, SEC_LABELS, (k,)) for k in SECONDARY_KINDS}
        (OUT / "CRITIC1_DEV.json").write_text(json.dumps(
            {"seeds": list(DEV_SEEDS), "aggregate": dev, "rows": dev_rows,
             "secondary_rows": dev_sec}, indent=1) + "\n")

        beacon = get_drand_beacon()
        used = collect_used_seeds()
        seeds = derive_seeds(beacon, used)
        # power: 36 seeds x 128 = 4608 MASQUERADE tasks
        n_masq = N_TEST * PER_SEED["MASQUERADE"]
        pre = {
            "schema": "cain42.rsi_critic1.preregistration.v1",
            "organization": "FIRME AI CORPORATION", "status_line": STATUS,
            "study_id": "RSI-CRITIC-1-ADEQUACY-CONDITIONED-COMMITMENT",
            "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "question": ("Does consulting the declared alternative class before an in-class "
                         "commit detect and repair the residual silent false commit that the "
                         "separating certificate cannot see, at lower label cost than random "
                         "validation?"),
            "provenance": ("CERT-2 left an explicitly located residual: every MASQUERADE false "
                           "commit is a base-space commit after 1 label; correctly solved tasks "
                           "had already expanded. CERT-2's frozen next objective asked for a "
                           "model-criticism signal at the singleton boundary."),
            "mechanism": {
                "identification": "separating certificate on declared domain (CERT-1/2)",
                "adequacy_risk": ("fraction of programs in the declared alternative class UNION "
                                  "consistent with all observations whose audit signature "
                                  "differs from the committed program"),
                "audit_sample": f"{AUDIT[0]} random pool-like inputs + {AUDIT[1]} declared-domain inputs",
                "tau": TAU, "critic_cap": CAP,
                "critic_query": "pool input maximising disagreement committed-vs-rivals",
                "repair": "falsify -> retain all labels -> expand to UNION -> re-identify",
                "negative_control": "INCLASS_RISK: same risk over BASE only",
            },
            "competing_hypotheses": {
                "H_critic": "broader-class risk is a specific, cheap adequacy signal",
                "H_random": "any fresh validation label is equivalent; the critic adds nothing",
                "H_coverage": "the effect is just wider coverage, not class adequacy",
                "H_bug": "the only gain is retaining labels when the predecessor expands",
            },
            "arms": {lab: {"policy": pol, **kw} for lab, pol, kw in MAIN_ARMS},
            "secondary_arms": {lab: {"policy": pol, **kw} for lab, pol, kw in SECONDARY_ARMS},
            "task_families": {
                "main": list(MAIN_KINDS),
                "secondary": list(SECONDARY_KINDS),
                "secondary_masq_parity": "truth parity:2 (inside UNION), degenerate visible",
                "secondary_masq_outside": "truth count(v>5) (outside UNION); repair impossible",
            },
            "test_seeds": seeds,
            "sample": {
                "dev_seeds": list(DEV_SEEDS),
                "n_test_seeds": N_TEST, "per_seed": PER_SEED,
                "n_masquerade_tasks": n_masq,
                "power": {"required_n_for_0_003_at_95": required_n(0.003),
                          "cp_upper_0_of_n": round(cp_upper(0, n_masq), 6)},
                "test_seeds_derived_from": beacon,
                "test_seeds": seeds,
                "excluded_existing_seeds": len(used),
            },
            "primary_endpoint": "MASQUERADE silent false-commit rate (RISK_QUERY_C1)",
            "hypotheses": {
                "H1": "RISK_QUERY_C1 MASQUERADE false_rate <= 0.003 and solve >= 0.99",
                "H2": ("paired repair: among CERT_FIXED false commits, RISK_QUERY_C1 correct "
                       "fraction >= 0.90 (Clopper-Pearson lower >= 0.90) and zero new false "
                       "commits among CERT_FIXED non-false tasks"),
                "H3": ("specificity: in-base (AMBIGUOUS+IDENTIFIED) solve >= 0.99 and abstain "
                       "rate <= 0.005; overall solve >= CERT_FIXED - 0.002"),
                "H4": ("label efficiency: mean labels RISK_QUERY_C1 <= 0.65 x POST_RANDOM1 "
                       "overall and <= 0.75 x on MASQUERADE; solve >= POST_RANDOM1 - 0.002; "
                       "false commits <= POST_RANDOM1"),
                "H5": ("zero-label detection on the instrumented arm: at base-space commits, "
                       "risk > tau for >= 0.90 of false commits (CP lower >= 0.90) and "
                       "risk <= tau for >= 0.99 of correct base commits"),
                "H6": ("negative control: INCLASS_RISK false-commit set == CERT_FIXED and its "
                       "solve == CERT_FIXED (in-class evidence cannot detect the residual)"),
                "H7": ("evidence retention: CERT_FIXED ops <= 0.75 x CERT ops and solve >= "
                       "CERT solve (isolates a predecessor defect from the critic)"),
                "S1": ("transfer family MASQUERADE_PARITY: RISK_QUERY_C1 false_rate <= 0.005 "
                       "and solve >= 0.99"),
                "S2": ("boundary family MASQUERADE_OUTSIDE (truth outside UNION): predicted "
                       "RISK_QUERY_C1 false_rate >= 0.50; the critic cannot act inside UNION, so "
                       "this confirms the declared-class boundary rather than claiming repair"),
            },
            "decision": ("ADEQUACY_CRITIC_SUPPORTED iff H1-H7 all hold. Secondary S1/S2 are "
                         "reported with Holm correction and never change the main verdict. S2 "
                         "is a preregistered predicted failure that locates the class boundary."),
            "statistics": {
                "primary": "Fisher exact (RISK_QUERY_C1 vs CERT_FIXED) on MASQUERADE false commits",
                "paired": "exact McNemar/binomial on the CERT_FIXED false-commit set",
                "bounds": "Clopper-Pearson one-sided 95%",
                "multiplicity": "Holm over S1,S2",
            },
            "compute_accounting": ("all fits, certificate probes, query-design scans, label "
                                   "evaluations, filter passes, audit signatures and critic "
                                   "selection scans are charged; audit_ops and critic_ops are "
                                   "subsets of ops, never hidden"),
            "compute_ceiling": COMPUTE_CEILING,
            "dev_base_rates": dev,
            "disclosures": [
                "development seeds were used to fix tau=0.10 and the audit size; the "
                "confirmatory seeds are disjoint and frozen before execution",
                "the frozen CERT implementation (CERT-1/2) refits on visible data only when it "
                "expands, discarding queried labels; CERT_FIXED is included to isolate this",
                "the audit is relative to the declared alternative class UNION; adequacy "
                "outside UNION is not testable by this signal",
                "constructed integer-list families; one host; one team; 0 external replications",
            ],
            "code_sha256": {
                "cain/meta_evo_v10/adequacy_critic.py":
                    sha(REPO / "cain/meta_evo_v10/adequacy_critic.py"),
                "cain/meta_evo_v10/separating_certificate.py":
                    sha(REPO / "cain/meta_evo_v10/separating_certificate.py"),
                "cain/meta_evo_v10/query_or_invent.py":
                    sha(REPO / "cain/meta_evo_v10/query_or_invent.py"),
            },
            "external_replications": 0, "model_calls": 0,
        }
        freeze(pre_path, pre)
        ok, tsa = tsr_stamp(pre_path)
        psha = sha(pre_path)
        freeze_rec = {"prereg_sha256": psha, "rfc3161_verified": bool(ok), "tsa": tsa,
                      "frozen_at": pre["frozen_at"],
                      "note": "RFC-3161 timestamp of the frozen prereg; integrity only"}
        (OUT / "CRITIC1_FREEZE.json").write_text(json.dumps(freeze_rec, indent=1) + "\n")
        print("PREREG FROZEN", psha[:16], "tsa", ok, tsa, flush=True)
        print("test seeds", seeds, flush=True)

    # ---- confirmatory run, checkpointed per seed ----
    ckpt = OUT / "CHECKPOINT.jsonl"
    done = {}
    if ckpt.exists():
        for line in ckpt.read_text().splitlines():
            if line.strip():
                rec = json.loads(line)
                done[str(rec["seed"])] = rec
    for s in seeds:
        if str(s) in done:
            continue
        rows = run_seed(s)
        sec = run_secondary_seed(s)
        rec = {"seed": s, "rows": rows, "secondary": sec,
               "charged": sum(r["arms"][lab]["ops"] for r in rows for lab in MAIN_LABELS)
                          + sum(r["arms"][lab]["ops"] for r in sec for lab in SEC_LABELS)}
        with ckpt.open("a") as fh:
            fh.write(json.dumps(rec) + "\n")
        done[str(s)] = rec
        print("seed", s, "done", flush=True)

    rows = [r for s in seeds for r in done[str(s)]["rows"]]
    sec_rows = [r for s in seeds for r in done[str(s)]["secondary"]]
    charged = sum(done[str(s)]["charged"] for s in seeds)
    if charged > COMPUTE_CEILING:
        raise SystemExit(f"compute ceiling exceeded: {charged} > {COMPUTE_CEILING}")

    agg = {k: summarise(rows, MAIN_LABELS, (k,)) for k in MAIN_KINDS}
    agg["in_base"] = summarise(rows, MAIN_LABELS, ("AMBIGUOUS_IN_BASE", "IDENTIFIED_IN_BASE"))
    agg["all"] = summarise(rows, MAIN_LABELS)
    sagg = {k: summarise(sec_rows, SEC_LABELS, (k,)) for k in SECONDARY_KINDS}
    per_seed = {str(s): {"main": {k: summarise(done[str(s)]["rows"], MAIN_LABELS, (k,))
                                  for k in MAIN_KINDS},
                         "secondary": {k: summarise(done[str(s)]["secondary"], SEC_LABELS, (k,))
                                       for k in SECONDARY_KINDS}}
                for s in seeds}

    m = agg["MASQUERADE"]
    ib = agg["in_base"]
    fset_cf = set(false_set(rows, "CERT_FIXED"))
    fset_rq = set(false_set(rows, "RISK_QUERY_C1"))
    fset_ic = set(false_set(rows, "INCLASS_RISK"))
    false_tasks = [r for r in rows if r["arms"]["CERT_FIXED"]["false_commit"]]
    repair_n = len(false_tasks)
    repair_k = sum(1 for r in false_tasks if r["arms"]["RISK_QUERY_C1"]["correct"])
    new_false = len(fset_rq - fset_cf)
    mcnemar_p = binom_two_sided(repair_k, repair_n, 0.5) if repair_n else 1.0

    # H5: instrumented base-space commits
    inst = [r for r in rows if r["arms"]["RISK_INSTRUMENT"]["risk"] is not None]
    inst_false = [r for r in inst if r["arms"]["RISK_INSTRUMENT"]["false_commit"]]
    inst_true = [r for r in inst if not r["arms"]["RISK_INSTRUMENT"]["false_commit"]]
    sens_k = sum(1 for r in inst_false if r["arms"]["RISK_INSTRUMENT"]["risk"] > TAU)
    spec_k = sum(1 for r in inst_true if r["arms"]["RISK_INSTRUMENT"]["risk"] <= TAU)
    sens = sens_k / max(len(inst_false), 1)
    spec = spec_k / max(len(inst_true), 1)
    sens_lb = cp_lower(sens_k, len(inst_false)) if inst_false else 0.0
    spec_lb = cp_lower(spec_k, len(inst_true)) if inst_true else 0.0

    H = {
        "H1": (m["RISK_QUERY_C1"]["false_rate"] <= 0.003
               and m["RISK_QUERY_C1"]["solve"] >= 0.99),
        "H2": (repair_n > 0 and cp_lower(repair_k, repair_n) >= 0.90
               and new_false == 0 and repair_k / repair_n >= 0.90),
        "H3": (ib["RISK_QUERY_C1"]["solve"] >= 0.99
               and ib["RISK_QUERY_C1"]["abstain_rate"] <= 0.005
               and agg["all"]["RISK_QUERY_C1"]["solve"]
               >= agg["all"]["CERT_FIXED"]["solve"] - 0.002),
        "H4": (agg["all"]["RISK_QUERY_C1"]["labels"]
               <= 0.65 * agg["all"]["POST_RANDOM1"]["labels"]
               and m["RISK_QUERY_C1"]["labels"] <= 0.75 * m["POST_RANDOM1"]["labels"]
               and m["RISK_QUERY_C1"]["solve"] >= m["POST_RANDOM1"]["solve"] - 0.002
               and m["RISK_QUERY_C1"]["false_commits"] <= m["POST_RANDOM1"]["false_commits"]),
        "H5": (sens >= 0.90 and sens_lb >= 0.90 and spec >= 0.99 and spec_lb >= 0.99),
        "H6": (fset_ic == fset_cf
               and agg["all"]["INCLASS_RISK"]["solve"] == agg["all"]["CERT_FIXED"]["solve"]),
        "H7": (agg["all"]["CERT_FIXED"]["ops"] <= 0.75 * agg["all"]["CERT"]["ops"]
               and agg["all"]["CERT_FIXED"]["solve"] >= agg["all"]["CERT"]["solve"]),
    }
    S1 = (sagg["MASQUERADE_PARITY"]["RISK_QUERY_C1"]["false_rate"] <= 0.005
          and sagg["MASQUERADE_PARITY"]["RISK_QUERY_C1"]["solve"] >= 0.99)
    S2 = sagg["MASQUERADE_OUTSIDE"]["RISK_QUERY_C1"]["false_rate"] >= 0.50
    verdict = "ADEQUACY_CRITIC_SUPPORTED" if all(H.values()) else "NOT_SUPPORTED"

    res = {
        "schema": "cain42.rsi_critic1.results.v1",
        "organization": "FIRME AI CORPORATION", "status_line": STATUS,
        "study_id": "RSI-CRITIC-1-ADEQUACY-CONDITIONED-COMMITMENT",
        "prereg_sha256": psha, "rfc3161_verified": bool(freeze_rec["rfc3161_verified"]),
        "tsa": freeze_rec["tsa"], "test_seeds": seeds, "n_tasks": len(rows),
        "aggregate": agg, "secondary_aggregate": sagg, "per_seed": per_seed,
        "primary": {
            "endpoint": "MASQUERADE.false_rate",
            "CERT_FIXED": m["CERT_FIXED"]["false_rate"],
            "RISK_QUERY_C1": m["RISK_QUERY_C1"]["false_rate"],
            "POST_RANDOM1": m["POST_RANDOM1"]["false_rate"],
            "fisher_p_CERT_FIXED_vs_RISK_QUERY_C1": fisher_p(
                m["CERT_FIXED"]["false_commits"], m["n"],
                m["RISK_QUERY_C1"]["false_commits"], m["n"]),
            "paired_false_tasks": repair_n, "paired_repaired": repair_k,
            "mcnemar_exact_p": mcnemar_p, "new_false_commits": new_false,
        },
        "detection": {
            "instrumented_base_commits": len(inst),
            "false_base_commits": len(inst_false), "sensitivity": round(sens, 6),
            "sensitivity_cp95_lower": round(sens_lb, 6),
            "correct_base_commits": len(inst_true), "specificity": round(spec, 6),
            "specificity_cp95_lower": round(spec_lb, 6),
            "tau": TAU,
        },
        "false_commit_sets": {lab: false_set(rows, lab) for lab in MAIN_LABELS},
        "flags": H, "secondary_flags": {"S1": S1, "S2": S2},
        "verdict": verdict,
        "charged_ops_all_arms": charged,
        "compute_ceiling": COMPUTE_CEILING,
        "external_replications": 0, "model_calls": 0,
        "rows": rows, "secondary_rows": sec_rows,
    }
    (OUT / "CRITIC1_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({"masquerade": m, "in_base": ib, "all": agg["all"]}, indent=1))
    print("detection", res["detection"])
    print("primary", res["primary"])
    print("flags", H, "secondary", S1, S2, "verdict", verdict)
    print("charged ops", charged)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
