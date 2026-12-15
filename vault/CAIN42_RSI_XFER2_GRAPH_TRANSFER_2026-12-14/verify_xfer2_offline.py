#!/usr/bin/env python3
"""Zero-CAIN verifier for RSI-XFER-2 (graph domain).

Re-derives the graph features, battery, builders, interval inference, disagreement-targeted
validation and all arms without importing CAIN, then replays every row of XFER2_RESULTS.json and
recomputes aggregates and verdicts.  The retrospective integer/string re-analysis is a secondary
analysis over sealed rows and is not replayed here (disclosed in the report).
"""
from __future__ import annotations

import itertools
import json
import pathlib
import random
import statistics as st
import sys

HERE = pathlib.Path(__file__).resolve().parent
STATUS = "AGI: NOT ESTABLISHED \u00b7 RSI: EXPERIMENTAL \u00b7 LEVEL E: NOT ESTABLISHED"
PER = 16
IN_CELLS = {"n": (4, 6, 8), "maxdeg": (2, 4, 6), "components": (1, 2, 3), "iso": (1, 3, 5)}
HELD_CELLS = {"triangles": (1, 3), "spread": (2, 4)}
ARMS = ("SELECTOR", "FIXED_N", "FIXED_MAXDEG", "FIXED_COMPONENTS", "FIXED_ISO",
        "ORACLE_AXIS", "REFUSE", "NORMAL_BRANCH", "ABSTAIN")
FIXED = ("FIXED_N", "FIXED_MAXDEG", "FIXED_COMPONENTS", "FIXED_ISO")
VALID_N = 6

def G(n, edges):
    es = sorted({tuple(sorted(e)) for e in edges if e[0] != e[1] and 0 <= e[0] < n and 0 <= e[1] < n})
    return (n, tuple(es))


def feats(g):
    n, edges = g
    deg = [0] * n
    for u, v in edges:
        deg[u] += 1
        deg[v] += 1
    par = list(range(n))

    def find(a):
        while par[a] != a:
            par[a] = par[par[a]]
            a = par[a]
        return a

    for u, v in edges:
        par[find(u)] = find(v)
    comps = len({find(i) for i in range(n)}) if n else 0
    es = set(edges)
    tri = 0
    for a, b, c in itertools.combinations(range(n), 3):
        if ((a, b) in es or (b, a) in es) and ((a, c) in es or (c, a) in es) \
                and ((b, c) in es or (c, b) in es):
            tri += 1
    return {"n": n, "m": len(edges),
            "maxdeg": max(deg) if deg else 0, "mindeg": min(deg) if deg else 0,
            "components": comps, "iso": sum(1 for d in deg if d == 0),
            "triangles": tri, "spread": (max(deg) - min(deg)) if deg else 0}


AXES = {"n": lambda f: f["n"],
        "maxdeg": lambda f: f["maxdeg"],
        "components": lambda f: f["components"],
        "iso": lambda f: f["iso"]}
HELDOUT = {"triangles": lambda f: f["triangles"],
           "spread": lambda f: f["spread"]}
AXIS_ORDER = ("n", "maxdeg", "components", "iso")


def battery():
    out = []
    for k in range(1, 8):
        out.append(G(2 * k, [(2 * i, 2 * i + 1) for i in range(k)]))          # matching
        out.append(G(k + 1, [(0, i) for i in range(1, k + 1)]))               # star
        out.append(G(k + 1, [(i, i + 1) for i in range(k)]))                  # path
        out.append(G(k, [(i, (i + 1) % k) for i in range(k)]))                # cycle
    for k in range(2, 7):
        out.append(G(k, [(i, j) for i in range(k) for j in range(i + 1, k)]))  # clique
    for k in range(1, 9):
        out.append(G(k + 2, [(0, 1)]))                                        # one edge + isolates
    for k in range(1, 7):                                                     # k triangles on edge 0-1
        out.append(G(k + 2, [(0, 1)] + [(0, i) for i in range(2, k + 2)]
                               + [(1, i) for i in range(2, k + 2)]))
    for k in range(2, 7):                                                     # controlled spread k
        out.append(G(k + 2, [(0, i) for i in range(1, k + 1)]))
    return out


BATTERY = battery()
VALID_N = 6


def interval(axis, obs):
    phi = AXES[axis] if axis in AXES else HELDOUT[axis]
    lo, hi = -10 ** 9, 10 ** 9
    for g, y in obs:
        f = feats(g)
        v = phi(f)
        b = f["m"]
        if y == 0 and b == 0:
            continue
        if y == b:
            lo = max(lo, v)
        elif y == 0:
            hi = min(hi, v - 1)
        else:
            return None
    return (lo, hi) if lo <= hi else None


def _boundary(axis, theta):
    if axis == "n":
        return G(theta, [(0, 1)]) if theta >= 2 else G(2, [(0, 1)])
    if axis == "maxdeg":
        return G(theta + 1, [(0, i) for i in range(1, theta + 1)])
    if axis == "components":
        return G(2 * theta, [(2 * i, 2 * i + 1) for i in range(theta)])
    if axis == "iso":
        return G(theta + 2, [(0, 1)])
    return None


def random_graph(rng):
    for _ in range(200):
        n = rng.randint(2, 9)
        p = rng.choice([0.1, 0.2, 0.3, 0.4, 0.5, 0.7])
        g = G(n, [(i, j) for i in range(n) for j in range(i + 1, n) if rng.random() < p])
        if feats(g)["m"] > 0:
            return g
    return G(2, [(0, 1)])


def build_task(seed, axis, theta, family):
    rng = random.Random(f"xfer2|{family}|{theta}|{seed}")
    phi = AXES.get(axis) or HELDOUT[axis]
    normal = lambda g: phi(feats(g)) <= theta

    def fn(g):
        return feats(g)["m"] if normal(g) else 0

    vis = []
    for _ in range(20000):
        g = random_graph(rng)
        if normal(g):
            vis.append(g)
        if len(vis) >= 8:
            break
    b = _boundary(axis, theta)
    if b is not None and normal(b):
        vis.append(b)
    if not vis:
        vis = [G(2, [(0, 1)])]
    hid = [random_graph(rng) for _ in range(12)]
    support = [random_graph(rng) for _ in range(128)]
    heldout = [random_graph(rng) for _ in range(64)]
    return {"kind": family, "axis": axis, "theta": theta, "name": f"{axis}:{theta}",
            "fn": fn, "visible": [(g, fn(g)) for g in vis],
            "hidden": [(g, fn(g)) for g in hid],
            "support": support, "heldout": heldout,
            "hidden_abnormal": any(fn(g) != feats(g)["m"] for g in hid)}


def build_coincident(seed):
    rng = random.Random(f"xfer2|coincident|{seed}")
    vis = [random_graph(rng) for _ in range(8)]
    support = [random_graph(rng) for _ in range(128)]
    heldout = [random_graph(rng) for _ in range(64)]
    observable = set(vis) | set(support) | set(BATTERY)
    hid = []
    while len(hid) < 12:
        g = random_graph(rng)
        if g not in observable and g not in hid:
            hid.append(g)
    hs = set(hid)

    def fn(g):
        return feats(g)["m"] + (1 if g in hs else 0)

    return {"kind": "COINCIDENT", "axis": "none", "theta": 0, "name": "m_except_hidden",
            "fn": fn, "visible": [(g, fn(g)) for g in vis],
            "hidden": [(g, fn(g)) for g in hid],
            "support": support, "heldout": heldout, "hidden_abnormal": True}


def _cand(axis, theta):
    phi = AXES.get(axis) or HELDOUT[axis]
    return lambda g, _p=phi, _t=theta: feats(g)["m"] if _p(feats(g)) <= _t else 0


def evaluate(task, arm="SELECTOR", seed=0, valid_n=VALID_N):
    obs = list(task["visible"])
    ops = len(task["visible"])
    for g in BATTERY:
        obs.append((g, task["fn"](g)))
        ops += 2
    cands = []
    for axis in AXIS_ORDER:
        iv = interval(axis, obs)
        ops += len(obs)
        if iv is not None:
            cands.append({"axis": axis, "theta": int(iv[0]), "width": iv[1] - iv[0]})
    FIXED_MAP = {"FIXED_N": "n", "FIXED_MAXDEG": "maxdeg",
                 "FIXED_COMPONENTS": "components", "FIXED_ISO": "iso"}
    if arm in FIXED_MAP:
        cands = [c for c in cands if c["axis"] == FIXED_MAP[arm]]
    elif arm == "ORACLE_AXIS":
        cands = [c for c in cands if c["axis"] == task["axis"]]
        if not cands and task["axis"] in HELDOUT:
            iv = interval(task["axis"], obs)
            ops += len(obs)
            if iv is not None:
                cands = [{"axis": task["axis"], "theta": int(iv[0]),
                          "width": iv[1] - iv[0]}]
    elif arm == "NORMAL_BRANCH":
        ok = all(feats(g)["m"] == y for g, y in task["hidden"])
        return {"identified": True, "correct": bool(ok), "abstained": False,
                "false_commit": bool(not ok), "axis": "m", "theta": None,
                "labels": 0, "ops": ops, "status": "normal_branch"}
    if arm in ("ABSTAIN", "REFUSE") or not cands:
        return {"identified": False, "correct": False, "abstained": True,
                "false_commit": False, "axis": None, "theta": None,
                "labels": len(BATTERY), "ops": ops,
                "status": "abstain" if arm in ("ABSTAIN", "REFUSE") else "no_candidate"}

    # disagreement-targeted validation over the observable support
    survivors = list(cands)
    used = set()
    for _ in range(valid_n):
        if len(survivors) <= 1:
            break
        ops += len(task["support"]) * len(survivors)
        sigs = []
        for c in survivors:
            phi = AXES[c["axis"]]
            sigs.append(tuple(feats(g)["m"] if phi(feats(g)) <= c["theta"] else 0
                              for g in task["support"]))
        best = None
        for j in range(len(task["support"])):
            k = len({s[j] for s in sigs})
            if j not in used and (best is None or k > best[0]):
                best = (k, j)
        if best is None or best[0] <= 1:
            break
        j = best[1]
        used.add(j)
        g = task["support"][j]
        y = task["fn"](g)
        ops += 2
        survivors = [c for c, s in zip(survivors, sigs) if s[j] == y]
    if not survivors:
        return {"identified": False, "correct": False, "abstained": True,
                "false_commit": False, "axis": None, "theta": None,
                "labels": len(BATTERY) + len(used), "ops": ops, "status": "rejected"}
    c = min(survivors, key=lambda q: (
        q["width"], AXIS_ORDER.index(q["axis"]) if q["axis"] in AXIS_ORDER
        else len(AXIS_ORDER)))
    fn = _cand(c["axis"], c["theta"])
    ok = all(fn(g) == y for g, y in task["hidden"])
    return {"identified": True, "correct": bool(ok), "abstained": False,
            "false_commit": bool(not ok), "axis": c["axis"], "theta": c["theta"],
            "labels": len(BATTERY) + len(used), "ops": ops, "status": "commit"}


def summarise(rows, labels):
    out = {"n": len(rows)}
    for lab in labels:
        rs = [r["arms"][lab] for r in rows]
        fc = sum(1 for r in rs if r["false_commit"])
        recs = [r["recovery"].get(lab) for r in rows
                if r["recovery"].get(lab) is not None]
        out[lab] = {"solve": round(st.fmean(r["correct"] for r in rs), 6),
                    "false_commits": fc, "false_rate": round(fc / len(rs), 6),
                    "abstain": round(st.fmean(r["abstained"] for r in rs), 6),
                    "recovery": round(st.fmean(1.0 if x else 0.0 for x in recs), 6)
                    if recs else 0.0,
                    "labels": round(st.fmean(r["labels"] for r in rs), 3),
                    "ops": round(st.fmean(r["ops"] for r in rs), 1)}
    return out


def prog(res):
    if not res["identified"]:
        return None
    ax = res["axis"]
    if ax == "m":
        return lambda g: feats(g)["m"]
    if ax in AXES or ax in HELDOUT:
        phi = AXES.get(ax) or HELDOUT[ax]
        th = res["theta"]
        return lambda g, _p=phi, _t=th: feats(g)["m"] if _p(feats(g)) <= _t else 0
    return None


def main():
    res = json.loads((HERE / "XFER2_RESULTS.json").read_text())
    seeds = res["test_seeds"]
    fails = []

    def check(name, got, want):
        ok = abs(got - want) <= max(1e-6, 1e-6 * abs(want)) if isinstance(want, float) else got == want
        if not ok:
            fails.append(f"{name}: got {got!r} want {want!r}")

    by = {(r["seed"], r["kind"], r["axis"], r["theta"], r["i"]): r for r in res["raw_rows"]}
    rows = []
    for si, s in enumerate(seeds):
        for kind, cells in (("IN", IN_CELLS), ("HELD", HELD_CELLS)):
            for axis, ths in cells.items():
                for th in ths:
                    for i in range(PER):
                        t = build_task(s * 100 + i, axis, th, axis)
                        got = by[(s, kind, axis, th, i)]
                        arms = ARMS if kind == "IN" else ("SELECTOR", "ORACLE_AXIS",
                                                          "REFUSE", "NORMAL_BRANCH")
                        rec = {"seed": s, "kind": kind, "axis": axis, "theta": th, "i": i,
                               "true_axis": axis, "hidden_abnormal": t["hidden_abnormal"],
                               "normal_frac": st.fmean(1.0 if y == feats(g)["m"] else 0.0
                                                       for g, y in t["hidden"]),
                               "arms": {}, "recovery": {}}
                        for a in arms:
                            h = evaluate(t, arm=a, seed=s)
                            rec["arms"][a] = h
                            p = prog(h)
                            rec["recovery"][a] = None if p is None else all(
                                p(g) == t["fn"](g) for g in t["heldout"])
                            for f in ("correct", "false_commit", "abstained", "axis",
                                      "theta", "labels", "ops", "status"):
                                check(f"row {s}:{axis}:{th}:{i} {a} {f}", h[f],
                                      got["arms"][a][f])
                            check(f"row {s}:{axis}:{th}:{i} {a} rec", rec["recovery"][a],
                                  got["recovery"][a])
                        check(f"row {s}:{axis}:{th}:{i} abnormal",
                              rec["hidden_abnormal"], got["hidden_abnormal"])
                        rows.append(rec)
        for i in range(PER):
            t = build_coincident(s * 100 + i)
            got = by[(s, "COINCIDENT", "none", 0, i)]
            rec = {"seed": s, "kind": "COINCIDENT", "axis": "none", "theta": 0, "i": i,
                   "true_axis": "none", "hidden_abnormal": True,
                   "normal_frac": 0.0, "arms": {}, "recovery": {}}
            for a in ("SELECTOR", "NORMAL_BRANCH", "ABSTAIN"):
                h = evaluate(t, arm=a, seed=s)
                rec["arms"][a] = h
                p = prog(h)
                rec["recovery"][a] = None if p is None else all(
                    p(g) == t["fn"](g) for g in t["heldout"])
                for f in ("correct", "false_commit", "abstained", "axis", "theta",
                          "labels", "ops", "status"):
                    check(f"row {s}:COINC:{i} {a} {f}", h[f], got["arms"][a][f])
            rows.append(rec)
        print("replayed seed", si + 1, "/", len(seeds), flush=True)

    in_rows = [r for r in rows if r["kind"] == "IN"]
    held_rows = [r for r in rows if r["kind"] == "HELD"]
    coin_rows = [r for r in rows if r["kind"] == "COINCIDENT"]
    agg = {"in_domain": summarise(in_rows, ARMS),
           "per_axis": {ax: summarise([r for r in in_rows if r["axis"] == ax], ARMS)
                        for ax in IN_CELLS},
           "heldout": {ax: summarise([r for r in held_rows if r["axis"] == ax],
                                     ("SELECTOR", "ORACLE_AXIS", "REFUSE",
                                      "NORMAL_BRANCH")) for ax in HELD_CELLS},
           "coincident": summarise(coin_rows, ("SELECTOR", "NORMAL_BRANCH", "ABSTAIN"))}
    for k, v in agg.items():
        if k in ("in_domain", "coincident"):
            for lab in v:
                if lab == "n":
                    continue
                for f, w in v[lab].items():
                    check(f"agg {k} {lab} {f}", res[k][lab][f], w)
        else:
            for sub, sv in v.items():
                for lab in sv:
                    if lab == "n":
                        continue
                    for f, w in sv[lab].items():
                        check(f"agg {k}.{sub} {lab} {f}", res[k][sub][lab][f], w)
    ab = [r for r in in_rows if r["hidden_abnormal"]]
    check("corrected abnormal_n", res["corrected"]["abnormal_n"], len(ab))
    check("corrected predecessor", res["corrected"]["abnormal_conditional_predecessor_false"],
          round(st.fmean(1.0 if r["arms"]["NORMAL_BRANCH"]["false_commit"] else 0.0
                         for r in ab), 4))
    check("corrected recovery", res["corrected"]["behavioural_recovery"],
          round(st.fmean(1.0 if r["recovery"]["SELECTOR"] else 0.0
                         for r in in_rows if r["recovery"]["SELECTOR"] is not None), 4))
    il = agg["in_domain"]
    sel = il["SELECTOR"]
    best_fixed = max(il[a]["solve"] for a in FIXED)
    h1 = sel["solve"] >= 0.95 and sel["false_rate"] <= 0.01
    h2 = all(agg["per_axis"][ax]["SELECTOR"]["solve"] >= 0.90 for ax in IN_CELLS)
    h3 = sel["solve"] - best_fixed >= 0.50
    ho = agg["heldout"]
    h4 = (all(ho[ax]["SELECTOR"]["solve"] <= 0.05 and
              ho[ax]["SELECTOR"]["false_rate"] <= 0.02 for ax in HELD_CELLS)
          and all(ho[ax]["ORACLE_AXIS"]["solve"] >= 0.95 for ax in HELD_CELLS))
    h5 = res["corrected"]["abnormal_conditional_predecessor_false"] >= 0.90
    h6 = agg["coincident"]["SELECTOR"]["false_rate"] >= 0.95
    h7 = sel["ops"] <= 1.5 * st.fmean(il[a]["ops"] for a in FIXED)
    h8 = res["corrected"]["behavioural_recovery"] >= 0.95
    verdict = "TRANSFER2_SUPPORTED" if all([h1, h2, h3, h4, h5, h6, h7, h8]) else "NOT_SUPPORTED"
    for key, val in (("H1", h1), ("H2", h2), ("H3", h3), ("H4", h4), ("H5", h5),
                     ("H6", h6), ("H7", h7), ("H8", h8), ("VERDICT", verdict)):
        check(f"verdict {key}", res["verdicts"][key], val)
    out = {"verifier": "zero-CAIN reimplementation", "status_line": STATUS,
           "prereg_sha256": res["prereg_sha256"], "rows_replayed": len(rows),
           "arm_evaluations_replayed": sum(len(r["arms"]) for r in rows),
           "n_mismatches": len(fails), "mismatches": fails[:20],
           "result": "VERIFIED" if not fails else "MISMATCH"}
    print(json.dumps({k: v for k, v in out.items() if k != "mismatches"}, indent=1))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
