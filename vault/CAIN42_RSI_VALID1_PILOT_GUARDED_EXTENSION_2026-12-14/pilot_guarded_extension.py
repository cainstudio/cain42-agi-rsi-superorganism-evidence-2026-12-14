#!/usr/bin/env python3
"""UNSEALED PILOT — not a confirmatory result.

Question: after RSI-VALID-1's gate falsifies the base class, can the directed residual (a
labelled input the class cannot explain) be turned into a class extension rather than an
abstention?

Grammar (declared, deliberately small): g(x) = base(x) if max|x| <= theta else const,
base in {id:sum, id:max, id:last, id:abs_max}, theta in 0..64, const in {0, 1, -1}.
Selection: consistent with visible + the falsifying example; minimal theta, then simplest base.

Dev seeds only (99601-99603, previously used elsewhere). n = 96. This exists to estimate
feasibility and effect size for the next preregistration; it must not be cited as evidence.
"""
from __future__ import annotations

import json
import pathlib
import random
import statistics as st
import sys

REPO = pathlib.Path("/root/cain-studio-platform")
sys.path.insert(0, str(REPO))
from cain.meta_evo_v10 import query_or_invent as D  # noqa: E402
from cain.meta_evo_v10 import validity_gate as V  # noqa: E402

OUT = pathlib.Path(__file__).resolve().parent
SP = dict(D.BASE + D.INV)
BASES = ["id:sum", "id:max", "id:last", "id:abs_max"]


def build_gap(seed, M):
    rng = random.Random(f"valid1|gap|{M}|{seed}")

    def fn(x):
        return sum(x) if (not x or max(abs(v) for v in x) <= M) else 0

    vis = [[rng.randint(-M, M) for _ in range(rng.randint(2, 14))] for _ in range(8)]
    hid = [[rng.randint(-9, 9) for _ in range(rng.randint(1, 14))] for _ in range(12)]
    pool = [[rng.randint(-9, 9) for _ in range(L)] for L in range(1, 18) for _ in range(5)]
    return {"kind": f"GAP{M}", "name": f"gap{M}", "fn": fn,
            "visible": [(x, fn(x)) for x in vis], "hidden": [(x, fn(x)) for x in hid],
            "pool": pool, "check": pool[:20]}


def guarded(base, theta, const):
    def f(x):
        return base(x) if (not x or max(abs(v) for v in x) <= theta) else const
    return f


def synthesize(data):
    cons = []
    for bi, bn in enumerate(BASES):
        b = SP[bn]
        for th in range(0, 65):
            for ci, c in enumerate((0, 1, -1)):
                f = guarded(b, th, c)
                if all(D.safe(f, x) == y for x, y in data):
                    cons.append((th, bi, ci, bn, c, f))
    if not cons:
        return None, 0
    cons.sort(key=lambda t: (t[0], t[1], t[2]))
    th, bi, ci, bn, c, f = cons[0]
    return {"name": f"guard({bn},max<={th},{c})", "fn": f}, len(cons)


def main():
    dom = V.declared_domain()
    bank = V.ext_bank(dom)
    rows = []
    for s in (99601, 99602, 99603):
        for M in (3, 5):
            for i in range(16):
                t = build_gap(s * 100 + i, M)
                b = V.evaluate(t, policy="BASE", seed=s, dom=dom)
                ext, committed = None, b["committed"]
                if b["identified"]:
                    x = bank[committed]
                    y = t["fn"](x)
                    if D.safe(SP[committed], x) != y:
                        ext = (x, y)
                if ext is None:
                    rows.append({"seed": s, "M": M, "i": i, "falsified": False,
                                 "solve": 0, "false": 0, "abstain": 1, "cands": 0})
                    continue
                prog, nc = synthesize(t["visible"] + [ext])
                if prog is None:
                    rows.append({"seed": s, "M": M, "i": i, "falsified": True,
                                 "solve": 0, "false": 0, "abstain": 1, "cands": nc})
                    continue
                solve = all(D.safe(prog["fn"], x) == y for x, y in t["hidden"])
                rows.append({"seed": s, "M": M, "i": i, "falsified": True,
                             "solve": int(solve), "false": int(not solve), "abstain": 0,
                             "cands": nc, "program": prog["name"]})
    out = {"label": "UNSEALED PILOT - exploratory only", "n": len(rows),
           "falsified": sum(r["falsified"] for r in rows),
           "solve": round(st.fmean(r["solve"] for r in rows), 4),
           "false_commit": round(st.fmean(r["false"] for r in rows), 4),
           "abstain": round(st.fmean(r["abstain"] for r in rows), 4),
           "mean_consistent_candidates": round(st.fmean(r["cands"] for r in rows), 2),
           "comparison": ("RSI-VALID-1 GATE_EXT on the same family: solve 0.000, "
                          "false 0.000, abstain 1.000"),
           "rows": rows}
    (OUT / "PILOT_RESULTS.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "rows"}, indent=1))


if __name__ == "__main__":
    main()
