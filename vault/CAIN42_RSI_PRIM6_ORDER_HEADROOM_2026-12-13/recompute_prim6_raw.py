#!/usr/bin/env python3
"""Regenerate per-task PRIM-6 outcomes for the learned/frozen/human policies.

The first run stored aggregates only. This driver recomputes the same test table from the
frozen seeds and saves per-task outcomes; it does not change any policy, seed or hypothesis.
"""
import json, pathlib, sys, statistics as st
REPO = pathlib.Path("/root/cain-studio-platform"); sys.path.insert(0, str(REPO))
from cain.meta_evo_v10 import prim6_order_headroom as P6, prim5_policy_select as P5
HERE = pathlib.Path(__file__).resolve().parent
res = json.loads((HERE / "PRIM6_RESULTS.json").read_text())
learned = (tuple(res["dev"]["learned"][0]), res["dev"]["learned"][1])
rows = P6.precompute(P6.TEST_SEEDS)
out = []
for r in rows:
    rec = {"family": r["family"], "seed": r["seed"], "vid": r["vid"], "policies": {}}
    for name, pol in (("learned", learned), ("frozen", P6.FROZEN), ("human", P6.HUMAN)):
        s, o, g = P5.simulate(r, pol[0], pol[1])
        rec["policies"][name] = {"solve": 1 if s else 0, "ops": o, "grammar": g}
    out.append(rec)
agg = {}
for name in ("learned", "frozen", "human"):
    agg[name] = {"solve": st.fmean(x["policies"][name]["solve"] for x in out),
                 "ops": st.fmean(x["policies"][name]["ops"] for x in out)}
print("aggregates", (HERE / "PRIM6_RAW.json").write_text(json.dumps({"rows": out, "aggregates": agg}, indent=1)))
print(json.dumps(agg, indent=1))
