#!/usr/bin/env python3
"""POST-HOC analysis for RSI-LFS-2: how much room is there for any selection mechanism?

Two quantities:
 1. AMBIGUITY: for sampled tasks, count catalog candidates that reproduce the true
    function on all 155 length-1-3 inputs ("short-consistent"), and among those how
    many also reproduce it on the 60-input protected set P. A short battery can only
    reject programs that are NOT short-consistent, so this bounds what coverage can do.
 2. RESIDUAL HEADROOM: from the frozen results, the exploratory random-short arm still
    made 5/192 protected wrong accepts, i.e. <=2.6% of tasks produce an error that a
    86-input short battery cannot see. That is the maximum population any better
    selection rule (including the harvest) could win on this family.

Not preregistered. Writes RSI_LFS2_POSTHOC_AMBIGUITY.json next to this script.
"""
import json
import pathlib
import random
import statistics as st
import sys

REPO = pathlib.Path("/root/cain-studio-platform")
sys.path.insert(0, str(REPO))

from cain.ho10_power import phase_ho55_fresh_transfer as h55  # noqa: E402
from cain.ho10_power import family_a as fa  # noqa: E402
from cain.ho10_power import phase_lfs2_protected_selfrepair as lfs2  # noqa: E402
from cain.meta_evo_v9.atom_dsl import REDUCERS  # noqa: E402

OUT = lfs2.OUT
SEEDS = [63077829, 63084582, 63080794, 63050832, 63000988, 63066816]


def ambiguity(fam, cat_fn, short_fn):
    cat, short = cat_fn(), short_fn()
    reds = list(REDUCERS.items())
    amb_s, amb_p = [], []
    for seed in SEEDS:
        task, fn = h55.FAM[fam]["build"](seed)
        _, _, pool, truth = h55._ctx(fam, seed, 0)
        P = lfs2.protected(seed, 0, fn, pool, truth)
        cs = cp = 0
        for atom in cat.values():
            for _, red in reds:
                try:
                    f = lambda xs, _a=atom, _r=red: _r(_a(xs))
                    if all(f(x) == fn(x) for x in short):
                        cs += 1
                        if all(f(x) == y for x, y in P):
                            cp += 1
                except Exception:
                    pass
        amb_s.append(cs)
        amb_p.append(cp)
    return {"catalog_atoms": len(cat), "reducers": len(reds),
            "tasks": SEEDS, "short_consistent": amb_s, "short_and_P_consistent": amb_p,
            "short_consistent_mean": round(st.fmean(amb_s), 2)}


def main():
    res = json.loads((OUT / "RSI_LFS2_RESULTS.json").read_text())
    ex = json.loads((OUT / "RSI_LFS2_EXPLORATORY_SHORT_CONTROL.json").read_text())
    n = lfs2.N_TASKS
    short_residual = ex["P_wrong"]["RANDACC_SHORT"]
    out = {
        "schema": "cain42.rsi_lfs2.posthoc_ambiguity.v1",
        "organization": "FIRME AI CORPORATION", "status_line": lfs2.STATUS,
        "label": "POST_HOC_NOT_PREREGISTERED",
        "parent_prereg_sha256": res["prereg_sha256"],
        "question": "How much room is there for any battery-selection mechanism to beat "
                    "mere short-input coverage on these families?",
        "ambiguity": {"A": ambiguity("A", fa.catalog_a, fa.short_inputs_a),
                      "B": ambiguity("B", h55.FAM["B"]["cat"], h55.FAM["B"]["short"])},
        "residual_headroom": {
            "n_tasks": n,
            "wrong_after_random_short_battery": short_residual,
            "short_insufficient_prevalence": round(short_residual / n, 4),
            "max_tasks_any_selector_could_win": short_residual,
            "note": "A program that passes a random 86-input short battery and still fails "
                    "P is an error the short space cannot see; only an error of this kind "
                    "can distinguish selection from coverage.",
        },
        "external_replications": 0,
    }
    (OUT / "RSI_LFS2_POSTHOC_AMBIGUITY.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out["ambiguity"], indent=1))
    print("residual headroom", out["residual_headroom"])


if __name__ == "__main__":
    main()
