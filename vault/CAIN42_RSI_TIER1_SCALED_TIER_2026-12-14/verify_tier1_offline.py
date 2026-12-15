#!/usr/bin/env python3
"""Replay verifier for RSI-TIER-1.

The new object is the tier composition. This verifier reimplements the tier status mapping and
recomputes both tiers from the frozen components (exact cover, AUDIT-3 synthesis, AUDIT-4 scaled
synthesis), then replays every row and recomputes aggregates/verdicts. Components are sealed
modules imported read-only; the composition is independent. Internal replay, not external
replication.
"""
from __future__ import annotations

import json
import pathlib
import statistics as st
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(REPO))
from cain.meta_evo_v10 import label_bound as L  # noqa: E402
from cain.meta_evo_v10 import observability_limit as O  # noqa: E402
from cain.meta_evo_v10 import multi_axis as M  # noqa: E402
from cain.meta_evo_v10 import scaled_axis as S  # noqa: E402
from cain.meta_evo_v10 import tiered_cover as T  # noqa: E402

STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
PER = 16
ARMS = ("TIER_FIXED", "TIER_SCALED", "COVER", "SYNTH_FIXED", "SYNTH_SCALED", "NORMAL")
AX_CELLS = (("LEN20_38", M.len_band(20, 38), "len"),
            ("MAG20_38", M.mag_band(20, 38), "mag"),
            ("LEN60_72", M.len_band(60, 72), "len"),
            ("MAG60_72", M.mag_band(60, 72), "mag"))


def tier_scaled(t, pol, pats):
    cover = L.evaluate_dp(t, pol, pats, R=4)
    if cover["detected"]:
        return {"identified": cover["identified"], "correct": cover["correct"],
                "false_commit": cover["false_commit"], "abstained": cover["abstained"],
                "detected": True, "labels": cover["labels"], "ops": cover["ops"],
                "status": "cover", "axis": None}
    synth = S.evaluate(t, arm="SCALED", truth=None)
    labels, ops = cover["labels"] + synth["labels"], cover["ops"] + synth["ops"]
    if synth["status"] == "commit_inferred":
        return {"identified": True, "correct": synth["correct"],
                "false_commit": not synth["correct"], "abstained": False, "detected": True,
                "labels": labels, "ops": ops, "status": "synthesized", "axis": synth["axis"]}
    if synth["status"] in ("axis_ambiguous", "refuse", "base_failed", "no_axis"):
        return {"identified": False, "correct": False, "false_commit": False,
                "abstained": True, "detected": False, "labels": labels, "ops": ops,
                "status": synth["status"], "axis": None}
    return {"identified": bool(synth["identified"]), "correct": bool(synth["correct"]),
            "false_commit": bool(synth["false_commit"]),
            "abstained": not synth["identified"], "detected": False,
            "labels": labels, "ops": ops, "status": synth["status"], "axis": None}


def summ(rows, arms):
    out = {"n": len(rows)}
    for a in arms:
        rs = [r["arms"][a] for r in rows]
        fc = sum(1 for r in rs if r["false_commit"])
        out[a] = {"solve": round(st.fmean(r["correct"] for r in rs), 6),
                  "false_commits": fc, "false_rate": round(fc / len(rs), 6),
                  "abstain": round(st.fmean(r["abstained"] for r in rs), 6),
                  "detect": round(st.fmean(1.0 if r.get("detected") else 0.0 for r in rs), 6),
                  "labels": round(st.fmean(r["labels"] for r in rs), 3),
                  "ops": round(st.fmean(r["ops"] for r in rs), 1)}
    return out


def main():
    res = json.loads((HERE / "TIER1_RESULTS.json").read_text())
    seeds = res["test_seeds"]
    fails = []

    def check(name, got, want):
        ok = abs(got - want) <= max(1e-6, 1e-6 * abs(want)) if isinstance(want, float) else got == want
        if not ok:
            fails.append(f"{name}: got {got!r} want {want!r}")

    fams_dom, dom, sets = L.candidate_sets()
    pats = L.unique_patterns(sets)
    prior = L.prior_weights(fams_dom, {"tail": 0.6, "band": 0.2,
                                       "coincident": 0.1, "head": 0.1})
    _, pol = L.dp(prior, pats, R=4)

    by = {(r["seed"], r["group"], r["family"], r["i"]): r for r in res["raw_rows"]}
    rows = []
    for si, s in enumerate(seeds):
        decl = O.get_families()
        fams = [("DECL", f.name, f, None) for f in decl] + \
               [("AXIS", n, f, ax) for n, f, ax in AX_CELLS] + \
               [("UNION", "UNION20_38", M.union_band(20, 38), None),
                ("COINCIDENT", "COINCIDENT", M.coincident(), None),
                ("HEAD_ONLY", "HEAD_ONLY", M.head_only(), None)]
        for group, name, fam, ax in fams:
            for i in range(PER):
                t = O.build_task(fam, s * 100 + i)
                got = by[(s, group, name, i)]
                rec = {"seed": s, "group": group, "family": name, "i": i, "f": fam.f, "arms": {}}
                arms = {
                    "TIER_FIXED": T.evaluate_tier(t, pol, pats, true_axis=ax, R=4),
                    "TIER_SCALED": tier_scaled(t, pol, pats),
                    "COVER": L.evaluate_dp(t, pol, pats, R=4),
                    "SYNTH_FIXED": M.evaluate(t, arm="MULTI", true_axis=ax),
                    "SYNTH_SCALED": S.evaluate(t, arm="SCALED", truth=None),
                    "NORMAL": M.evaluate(t, arm="NORMAL", true_axis=ax)}
                for a in ARMS:
                    h = arms[a]
                    rec["arms"][a] = h
                    for f in ("correct", "false_commit", "abstained", "labels", "ops",
                              "status", "detected"):
                        if f in h or f in got["arms"][a]:
                            check(f"row {s}:{name}:{i} {a} {f}",
                                  h.get(f), got["arms"][a].get(f))
                rows.append(rec)
        print("replayed seed", si + 1, "/", len(seeds), flush=True)

    axis = [r for r in rows if r["group"] == "AXIS"]
    mag = [r for r in axis if r["family"].startswith("MAG")]
    decl = [r for r in rows if r["group"] == "DECL" and r["f"] > 0]
    union = [r for r in rows if r["group"] == "UNION"]
    coin = [r for r in rows if r["group"] == "COINCIDENT"]
    head = [r for r in rows if r["group"] == "HEAD_ONLY"]
    agg = {"axis": summ(axis, ARMS),
           "per_cell": {k: summ([r for r in axis if r["family"] == k], ARMS)
                        for k, _, _ in AX_CELLS},
           "decl_nonempty": summ(decl, ARMS), "union": summ(union, ARMS),
           "coincident": summ(coin, ARMS), "head": summ(head, ARMS)}
    for k, v in agg.items():
        if k == "per_cell":
            for sub, sv in v.items():
                for a in sv:
                    if a == "n":
                        continue
                    for f, w in sv[a].items():
                        check(f"agg {k}.{sub} {a} {f}", res[k][sub][a][f], w)
        else:
            for a in v:
                if a == "n":
                    continue
                for f, w in v[a].items():
                    check(f"agg {k} {a} {f}", res[k][a][f], w)
    diffs = [r["arms"]["TIER_FIXED"]["labels"] - r["arms"]["TIER_SCALED"]["labels"] for r in mag]
    check("paired mean", res["mag_paired"]["mean_reduction"], round(st.fmean(diffs), 4))
    check("paired strict", res["mag_paired"]["strict_rate"],
          round(st.fmean(1.0 if d > 0 else 0.0 for d in diffs), 6))
    pc = agg["per_cell"]
    h1 = (agg["axis"]["TIER_SCALED"]["solve"] >= 0.95
          and agg["axis"]["TIER_SCALED"]["false_rate"] <= 0.05)
    h2 = res["mag_paired"]["mean_reduction"] >= 2.5 and res["mag_paired"]["strict_rate"] >= 0.90
    h3 = (agg["decl_nonempty"]["TIER_SCALED"]["detect"] >= 0.99
          and agg["decl_nonempty"]["TIER_SCALED"]["labels"]
          == agg["decl_nonempty"]["COVER"]["labels"]
          and agg["decl_nonempty"]["TIER_SCALED"]["solve"] <= 0.05)
    h4 = (agg["union"]["TIER_SCALED"]["false_rate"] <= 0.05
          and agg["union"]["TIER_SCALED"]["solve"] <= 0.10)
    h5 = agg["coincident"]["TIER_SCALED"]["false_rate"] >= 0.95
    h6 = (agg["head"]["TIER_SCALED"]["solve"] >= 0.95
          and agg["head"]["TIER_SCALED"]["false_rate"] <= 0.01)
    h7 = (agg["axis"]["TIER_SCALED"]["labels"] <= 32
          and agg["head"]["TIER_SCALED"]["labels"] <= 26)
    verdict = "TIER_SCALED_SUPPORTED" if all([h1, h2, h3, h4, h5, h6]) else "NOT_SUPPORTED"
    for key, val in (("H1", h1), ("H2", h2), ("H3", h3), ("H4", h4), ("H5", h5),
                     ("H6", h6), ("H7", h7), ("VERDICT", verdict)):
        check(f"verdict {key}", res["verdicts"][key], val)
    out = {"verifier": "independent tier-composition replay (sealed components imported)",
           "status_line": STATUS, "prereg_sha256": res["prereg_sha256"],
           "rows_replayed": len(rows),
           "arm_evaluations_replayed": sum(len(r["arms"]) for r in rows),
           "n_mismatches": len(fails), "mismatches": fails[:20],
           "result": "VERIFIED" if not fails else "MISMATCH"}
    print(json.dumps({k: v for k, v in out.items() if k != "mismatches"}, indent=1))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
