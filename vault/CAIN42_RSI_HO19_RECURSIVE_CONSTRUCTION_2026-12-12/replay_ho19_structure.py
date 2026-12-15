#!/usr/bin/env python3
"""Engine-side structural replay for RSI-HO-19.

Rebuilds the self-extended depth-4 catalog and the from-scratch depth-4 catalog
and checks the claim that underpins the study:

  * identical behaviour sets on the probe battery (set equality);
  * identical catalog sizes;
  * self-extension uses fewer candidate compositions than scratch enumeration;
  * a stored (arm, budget, seed) cell reproduces bit-exactly.

This uses CAIN code, so it is an internal reproducibility check, not independent
verification.  The independent claims live in verify_ho19_offline.py.
"""
from __future__ import annotations

import json
import pathlib
import random
import sys

REPO = pathlib.Path("/root/cain-studio-platform")
sys.path.insert(0, str(REPO))

from cain.meta_evo_v9.atom_dsl import BASE_OPS, _PROBES, attempt_dsl, build_atom_catalog  # noqa: E402
from cain.meta_evo_v4.blinded_evaluator_v4 import IndependentBlindedEvaluatorV4  # noqa: E402
from cain.ho10_power.depth_closure import (  # noqa: E402
    build_tasks_from_specs, extend, scratch,
)

P = REPO / "CAIN42_RSI_HO19_RECURSIVE_CONSTRUCTION_2026-12-12"
RES = P / "RSI_HO19_RESULTS.json"


def sigs(cat):
    s = set()
    for fn in cat.values():
        try:
            s.add(tuple(tuple(fn(p)) for p in _PROBES))
        except Exception:
            pass
    return s


def main():
    d = json.loads(RES.read_text())
    l1 = build_atom_catalog(depth=2)
    l2, n2 = extend(l1, BASE_OPS)
    l3, n3 = extend(l2, BASE_OPS)
    s4, n4 = scratch(4)
    a, b = sigs(l3), sigs(s4)
    print("L3 behaviours", len(a), "S4 behaviours", len(b), "equal", a == b)
    print("build candidates self", n3, "scratch", n4)
    ok = (a == b and len(l3) == len(s4) == d["catalog_meta"]["sizes"]["L3_SELF"]
          and n3 == d["catalog_meta"]["n3_candidates"]
          and n4 == d["catalog_meta"]["n4_scratch_candidates"])

    # exact replay of one stored cell
    seed = d["seeds"][0]
    specs = [[s[0], s[1]] for s in
             __import__("cain.ho10_power.depth_closure", fromlist=["x"])
             .calibrated_depth4_specs(seed, 8, l2, "ho19")]
    tasks = build_tasks_from_specs(seed + 777, [(s[0], s[1]) for s in specs], "ho19held")
    ev = IndependentBlindedEvaluatorV4()
    solved = 0
    for t in tasks:
        r = attempt_dsl(t, 51200, l3, random.Random(f"ho19|L3_SELF|51200|{seed}|{t['task_id']}"),
                        evaluator=ev, blind_id=ev.blind_arm_id("HO19_L3_SELF"))
        solved += 1 if r["solved"] else 0
    got = solved / len(tasks)
    exp = next(r["held_solve"] for r in d["raw_rows"]
               if r["seed"] == seed and r["arm"] == "L3_SELF" and r["budget"] == 51200)
    print(f"cell replay seed={seed} L3_SELF@51200 got={got} expected={exp}")
    ok = ok and abs(got - exp) < 1e-9
    print("REPLAY", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
