#!/usr/bin/env python3
"""RSI-BOUND-4 — cost-aware tier: 4-label exact cover first, witness synthesis on cover silence.

Primary: the tier solves held-out length AND magnitude bands (AUDIT-3) while keeping declared
families at the 4-label cover, refusing out-of-class unions, and preserving head/coincident
boundaries.  This is the integration of BOUND-2/3 and AUDIT-2/3.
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
from cain.meta_evo_v10 import label_bound as L  # noqa: E402
from cain.meta_evo_v10 import multi_axis as M  # noqa: E402
from cain.meta_evo_v10 import observability_limit as O  # noqa: E402
from cain.meta_evo_v10 import tiered_cover as T  # noqa: E402
from cain.meta_evo_v10.prereg_guard import freeze  # noqa: E402

OUT = REPO / "CAIN42_RSI_BOUND4_TIERED_COVER_2026-12-14"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
DEV_SEEDS = (99851, 99852, 99853)
N_TEST = 12
PER = 16
POLS = ("TIER", "COVER", "SYNTH", "REFUSE", "NORMAL")
COMPUTE_CEILING = 200_000_000


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def cells():
    return [("LEN20_38", M.len_band(20, 38), "len"),
            ("MAG20_38", M.mag_band(20, 38), "mag"),
            ("LEN60_72", M.len_band(60, 72), "len"),
            ("MAG60_72", M.mag_band(60, 72), "mag")]


def main():
    OUT.mkdir(exist_ok=True)
    fams_dom, dom, sets = L.candidate_sets()
    pats = L.unique_patterns(sets)
    priorB = L.prior_weights(fams_dom, {"tail": 0.6, "band": 0.2, "coincident": 0.1, "head": 0.1})
    _, polB = L.dp(priorB, pats, R=4)

    DECL = O.get_families()
    AX = cells()
    UNION = ("UNION20_38", M.union_band(20, 38), None)
    COIN = ("COINCIDENT", M.coincident(), None)
    HEAD = ("HEAD_ONLY", M.head_only(), None)
    FAMS = [("DECL", f.name, f, None) for f in DECL] + \
           [("AXIS", n, f, ax) for n, f, ax in AX] + \
           [("UNION", UNION[0], UNION[1], None), ("COINCIDENT", COIN[0], COIN[1], None),
            ("HEAD_ONLY", HEAD[0], HEAD[1], None)]
    DECL_NONEMPTY = [f.name for f in DECL if f.f > 0]

    def run_seed(seed):
        rows = []
        for group, name, fam, ax in FAMS:
            for i in range(PER):
                t = O.build_task(fam, seed * 100 + i)
                tier = T.evaluate_tier(t, polB, pats, true_axis=ax, R=4)
                cover = L.evaluate_dp(t, polB, pats, R=4)
                synth = M.evaluate(t, arm="MULTI", true_axis=ax)
                refuse = M.evaluate(t, arm="REFUSE", true_axis=ax)
                normal = M.evaluate(t, arm="NORMAL", true_axis=ax)
                rows.append({"seed": seed, "group": group, "family": name, "i": i,
                             "arms": {"TIER": tier, "COVER": cover, "SYNTH": synth,
                                      "REFUSE": refuse, "NORMAL": normal}})
        return rows

    pre_path = OUT / "BOUND4_PREREGISTRATION.json"
    if pre_path.exists():
        pre = json.loads(pre_path.read_text()); seeds = pre["test_seeds"]
        psha = sha(pre_path)
        fz = OUT / "BOUND4_FREEZE.json"
        freeze_rec = json.loads(fz.read_text()) if fz.exists() else {"rfc3161_verified": False, "tsa": "unknown"}
        print("RESUMED", psha[:16], flush=True)
    else:
        dev = [r for s in DEV_SEEDS for r in run_seed(s)]
        beacon = get_drand_beacon()
        used = set(DEV_SEEDS)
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
                        if isinstance(v, list) and "seed" in k.lower():
                            used.update(z for z in v if isinstance(z, int))
                        elif isinstance(v, (dict, list)):
                            stack.append(v)
                elif isinstance(x, list):
                    stack.extend(z for z in x if isinstance(z, (dict, list)))
        b = bytes.fromhex(beacon["randomness"])
        seeds, i = [], 0
        while len(seeds) < N_TEST:
            s = int.from_bytes(hashlib.sha256(b + b"|bound4|" + i.to_bytes(4, "big")).digest()[:4],
                               "big") % 80000 + 60000
            if s not in used and s not in seeds:
                seeds.append(s)
            i += 1
        pre = {"schema": "cain42.rsi_bound4.preregistration.v1",
               "organization": "FIRME AI CORPORATION", "status_line": STATUS,
               "study_id": "RSI-BOUND-4-TIERED-COVER",
               "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               "question": ("Can a cost-aware tier use the exact 4-label cover for declared "
                            "families and AUDIT-3 witness synthesis only on cover silence to "
                            "solve held-out length and magnitude bands, refuse unions, and keep "
                            "head/coincident boundaries?"),
               "mechanism": {"cover": "BOUND-1/2 exact DP cover, prior B, 4 labels",
                             "synthesis": "AUDIT-3 MULTI cross-probe + boundary search on cover silence",
                             "tier": "cover -> if detected refit; else MULTI; axis_ambiguous abstains; no_witness commits base"},
               "hypotheses": {
                   "H1": "AXIS TIER solve >= 0.90 and false <= 0.05",
                   "H2": "DECL nonempty TIER detect >= 0.99 and false <= 0.01",
                   "H3": "UNION TIER false <= 0.05 and solve <= 0.10",
                   "H4": "HEAD TIER false <= 0.01 and solve >= 0.99",
                   "H5": "COINCIDENT TIER false >= 0.99 or abstain; no solve",
                   "H6": "AXIS TIER labels <= 40; DECL TIER labels <= 5",
                   "H7": "DECL TIER labels <= COVER labels + 0.1 (no synthesis on declared)",
               },
               "primary_endpoint": "AXIS TIER solve",
               "decision": "TIERED_COVER_SUPPORTED iff H1,H2,H3,H4,H7. H5,H6 descriptive.",
               "sample": {"dev_seeds": list(DEV_SEEDS), "n_test_seeds": N_TEST,
                          "per_family_per_seed": PER, "families": [f[1] for f in FAMS],
                          "test_seeds_derived_from": beacon, "test_seeds": seeds,
                          "excluded_existing_seeds": len(used)},
               "test_seeds": seeds, "compute_ceiling": COMPUTE_CEILING,
               "compute_accounting": "cover probes + labels and synthesis probes + labels are summed; no hidden work",
               "dev_base_rates": {g: {p: {"n": len([r for r in dev if r["group"] == g])} for p in POLS}
                                  for g in ("DECL", "AXIS", "UNION", "COINCIDENT", "HEAD_ONLY")},
               "code_sha256": {"cain/meta_evo_v10/tiered_cover.py": sha(REPO / "cain/meta_evo_v10/tiered_cover.py"),
                               "cain/meta_evo_v10/multi_axis.py": sha(REPO / "cain/meta_evo_v10/multi_axis.py"),
                               "cain/meta_evo_v10/label_bound.py": sha(REPO / "cain/meta_evo_v10/label_bound.py")},
               "external_replications": 0, "model_calls": 0}
        freeze(pre_path, pre)
        ok, tsa = tsr_stamp(pre_path)
        psha = sha(pre_path)
        freeze_rec = {"prereg_sha256": psha, "rfc3161_verified": bool(ok), "tsa": tsa,
                      "frozen_at": pre["frozen_at"]}
        (OUT / "BOUND4_FREEZE.json").write_text(json.dumps(freeze_rec, indent=1) + "\n")
        (OUT / "BOUND4_DEV.json").write_text(json.dumps({"seeds": list(DEV_SEEDS)}, indent=1) + "\n")
        print("PREREG FROZEN", psha[:16], ok, tsa, seeds, flush=True)

    ckpt = OUT / "CHECKPOINT.jsonl"
    done = {}
    if ckpt.exists():
        for line in ckpt.read_text().splitlines():
            if line.strip():
                rec = json.loads(line); done[str(rec["seed"])] = rec
    for s in seeds:
        if str(s) in done:
            continue
        rows = run_seed(s)
        rec = {"seed": s, "rows": rows,
               "charged": sum(r["arms"][a]["ops"] for r in rows for a in POLS)}
        with ckpt.open("a") as fh:
            fh.write(json.dumps(rec) + "\n")
        done[str(s)] = rec
        print("seed", s, "done", flush=True)

    rows = [r for s in seeds for r in done[str(s)]["rows"]]
    charged = sum(done[str(s)]["charged"] for s in seeds)
    if charged > COMPUTE_CEILING:
        raise SystemExit("compute ceiling exceeded")
    def summ(R):
        out = {"n": len(R)}
        for p in POLS:
            rs = [r["arms"][p] for r in R]
            fc = sum(1 for r in rs if r.get("false_commit"))
            ab = sum(1 for r in rs if r.get("abstained"))
            out[p] = {"solve": round(st.fmean(r.get("correct", False) for r in rs), 6),
                      "false_rate": round(fc / max(len(rs), 1), 6),
                      "abstain_rate": round(ab / max(len(rs), 1), 6),
                      "detect_rate": round(st.fmean(r.get("detected", False) for r in rs), 6),
                      "labels": round(st.fmean(r.get("labels", 0) for r in rs), 3),
                      "ops": round(st.fmean(r.get("ops", 0) for r in rs), 1)}
        return out
    groups = {g: summ([r for r in rows if r["group"] == g])
              for g in ("DECL", "AXIS", "UNION", "COINCIDENT", "HEAD_ONLY")}
    dec_rows = [r for r in rows if r["group"] == "DECL" and r["family"] in DECL_NONEMPTY]
    groups["DECL_NONEMPTY"] = summ(dec_rows)
    H = {
        "H1": groups["AXIS"]["TIER"]["solve"] >= 0.90 and groups["AXIS"]["TIER"]["false_rate"] <= 0.05,
        "H2": groups["DECL_NONEMPTY"]["TIER"]["detect_rate"] >= 0.99 and groups["DECL_NONEMPTY"]["TIER"]["false_rate"] <= 0.01,
        "H3": groups["UNION"]["TIER"]["false_rate"] <= 0.05 and groups["UNION"]["TIER"]["solve"] <= 0.10,
        "H4": groups["HEAD_ONLY"]["TIER"]["false_rate"] <= 0.01 and groups["HEAD_ONLY"]["TIER"]["solve"] >= 0.99,
        "H5": groups["COINCIDENT"]["TIER"]["false_rate"] >= 0.99 or groups["COINCIDENT"]["TIER"]["solve"] <= 0.10,
        "H6": groups["AXIS"]["TIER"]["labels"] <= 40 and groups["DECL_NONEMPTY"]["TIER"]["labels"] <= 5,
        "H7": groups["DECL_NONEMPTY"]["TIER"]["labels"] <= groups["DECL_NONEMPTY"]["COVER"]["labels"] + 0.1,
    }
    verdict = ("TIERED_COVER_SUPPORTED" if all(H[k] for k in ("H1", "H2", "H3", "H4", "H7"))
               else "NOT_CONFIRMED")
    res = {"schema": "cain42.rsi_bound4.results.v1", "study_id": "RSI-BOUND-4-TIERED-COVER",
           "status_line": STATUS, "prereg_sha256": psha,
           "rfc3161_verified": bool(freeze_rec["rfc3161_verified"]), "tsa": freeze_rec["tsa"],
           "test_seeds": seeds, "n_tasks": len(rows), "groups": groups, "flags": H,
           "verdict": verdict, "charged_ops_all_arms": charged, "compute_ceiling": COMPUTE_CEILING,
           "external_replications": 0, "model_calls": 0, "rows": rows}
    (OUT / "BOUND4_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({"groups": groups, "flags": H, "verdict": verdict}, indent=1))
    print("charged", charged)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
