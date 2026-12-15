"""RSI-HO-16d — nonlinear inference + calibrated ambiguity (final)."""
from __future__ import annotations

import itertools
import json
import pathlib
import statistics as st
import sys
import time

sys.path.insert(0, "/root/cain-studio-platform")
from cain.meta_evo_v10.nonlinear_family import build_nl_tasks, nstates
from cain.meta_evo_v10.phase_ho16d_nonlinear import aggs, eval_family, solve_task

OUT = pathlib.Path("/root/cain-studio-platform/CAIN42_RSI_HO16D_NONLINEAR_2026-12-12")
OUT.mkdir(exist_ok=True)
TRUE = (2, 1, 1, 11)
DEV = list(range(8001, 8009))
HELD = list(range(8101, 8113))
GRID = [(a, b, c, m) for a in (1, 2, 3) for b in (1, 2, 3) for c in (0, 1, 2) for m in (5, 7, 11, 13)]
OBS = {
    "nl_final": lambda st: st[-1] if st else 0,
    "nl_sum": sum,
    "nl_distinct": lambda st: len(set(st)),
}


def consistent(obs, fn):
    dev = [t for sd in DEV for t in build_nl_tasks(sd, TRUE) if t["task_id"] == obs]
    return [p for p in GRID if all(all(fn(nstates(x[0], *p)) == y for x, y in t["train"]) for t in dev)]


def main():
    t0 = time.perf_counter()
    held = [t for sd in HELD for t in build_nl_tasks(sd, TRUE)]
    out = {"schema": "cain42.rsi_ho16d.nonlinear.v1",
           "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "dev_seeds": DEV, "held_seeds": HELD, "true_params": list(TRUE), "observables": {}}
    for obs, fn in OBS.items():
        cs = consistent(obs, fn)
        rates = {str(p): eval_family(held, p)["rate"] for p in cs}
        out["observables"][obs] = {
            "consistent_set": [list(p) for p in cs], "size": len(cs),
            "true_in_set": TRUE in cs, "member_held_rates": rates,
            "true_rate": rates.get(str(TRUE)), "max_member_rate": max(rates.values()) if rates else None,
        }
    final_ok = (out["observables"]["nl_final"]["consistent_set"] == [list(TRUE)]
                and out["observables"]["nl_final"]["true_rate"] >= 0.9)
    amb = out["observables"]["nl_distinct"]
    amb_ok = (amb["size"] > 1 and amb["true_in_set"]
              and amb["true_rate"] >= 0.9
              and min(amb["member_held_rates"].values()) < amb["true_rate"] - 0.1)
    out["flags"] = {"nonlinear_recovery": final_ok, "calibrated_ambiguity": amb_ok}
    out["verdict"] = ("NONLINEAR_RECOVERY_AND_AMBIGUITY_DEMONSTRATED"
                      if (final_ok and amb_ok) else "NONLINEAR_OR_AMBIGUITY_NOT_SUPPORTED")
    out["wall_seconds"] = round(time.perf_counter() - t0, 2)
    (OUT / "NONLINEAR_RESULTS.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
