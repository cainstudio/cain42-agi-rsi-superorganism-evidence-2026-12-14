#!/usr/bin/env python3
"""RSI-LATTICE-3 driver — declaration coverage as a function of band width.

Bands are sampled over axis, center and width (1, 3, 8, 20). A declaration is a set of probes;
a band is covered if a probe on its axis lies inside it. Greedy max-coverage designs are
compared with the current audit lattice on a simulated distribution, then validated on fresh
test bands with the cost-aware tier.

Primary: coverage/false vs width; point bands cannot be covered by few probes; wide bands can.
"""
from __future__ import annotations

import glob
import hashlib
import json
import pathlib
import random
import statistics as st
import sys
import time

REPO = pathlib.Path("/root/cain-studio-platform")
sys.path.insert(0, str(REPO))
from cain.meta_evo_v3.phase4_rsi_so2 import get_drand_beacon, tsr_stamp  # noqa: E402
from cain.meta_evo_v10 import label_bound as L  # noqa: E402
from cain.meta_evo_v10 import observability_limit as O  # noqa: E402
from cain.meta_evo_v10 import multi_axis as M  # noqa: E402
from cain.meta_evo_v10 import tiered_gate as G  # noqa: E402
from cain.meta_evo_v10 import lattice_extension as X  # noqa: E402
from cain.meta_evo_v10.prereg_guard import freeze, cp_upper  # noqa: E402

OUT = REPO / "CAIN42_RSI_LATTICE3_WIDTH_COVERAGE_2026-12-14"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
STUDY = "RSI-LATTICE-3-WIDTH-COVERAGE"
DEV_SEEDS = (99981, 99982, 99983, 99984)
N_TEST, PER_WIDTH = 12, 8
WIDTHS = (1, 3, 8, 20)
LEN_MAX, MAG_MAX = 128, 1030
LEN_CAND = list(range(1, LEN_MAX + 1))
MAG_CAND = [1, 2, 3, 4, 5, 6, 8, 10, 12, 16, 20, 24, 32, 40, 48, 64, 80, 96, 128,
            160, 192, 256, 320, 384, 512, 640, 768, 896, 1024, 1030]
CAND = [("len", v) for v in LEN_CAND] + [("mag", v) for v in MAG_CAND]
CURRENT = [("len", v) for v in (8, 16, 24, 32, 48, 64, 80, 96, 112, 128)] + \
          [("mag", v) for v in (1, 2, 3, 5, 9, 17, 33, 65, 129, 257, 513)]


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def used_seeds():
    out = set()
    for f in glob.glob(str(REPO / "CAIN42_RSI_*" / "**" / "*PREREGISTRATION.json"),
                       recursive=True):
        try:
            d = json.load(open(f))
            if isinstance(d.get("test_seeds"), list):
                out.update(x for x in d["test_seeds"] if isinstance(x, int))
        except Exception:
            pass
    return out


def sample_band(rng, axis, width):
    hi = LEN_MAX if axis == "len" else MAG_MAX
    c = rng.randint(1, hi)
    a = max(1, c - width // 2)
    b = min(hi, c + width // 2)
    return axis, a, b


def band_family(axis, a, b):
    if axis == "len":
        return M.len_band(a, b)
    return M.mag_band(a, b)


def covered(axis, a, b, probes):
    return any(ax == axis and a <= v <= b for ax, v in probes)


def greedy(bands, m):
    chosen, covered_set = [], set()
    for _ in range(m):
        best, best_new = None, -1
        for cand in CAND:
            new = {i for i, b in enumerate(bands)
                   if i not in covered_set and covered(b[0], b[1], b[2], [cand])}
            if len(new) > best_new:
                best, best_new = cand, len(new)
        if best is None:
            break
        chosen.append(best)
        covered_set |= {i for i, b in enumerate(bands)
                        if i not in covered_set and covered(b[0], b[1], b[2], [best])}
    return chosen


def summarise(rows, arms):
    out = {"n": len(rows)}
    for a in arms:
        rs = [r["arms"][a] for r in rows]
        fc = sum(1 for r in rs if r["false_commit"])
        out[a] = {"solve": round(st.fmean(r["correct"] for r in rs), 6),
                  "false_commits": fc, "false_rate": round(fc / len(rs), 6),
                  "false_cp95": round(cp_upper(fc, len(rs)), 6),
                  "abstain": round(st.fmean(r["abstained"] for r in rs), 6),
                  "detect": round(st.fmean(1.0 if r.get("detected") else 0.0 for r in rs), 6),
                  "labels": round(st.fmean(r["labels"] for r in rs), 3)}
    return out


def setup():
    fams_dom, _, sets = L.candidate_sets()
    pats = L.unique_patterns(sets)
    prior = L.prior_weights(fams_dom, {"tail": 0.6, "band": 0.2,
                                       "coincident": 0.1, "head": 0.1})
    _, pol = L.dp(prior, pats, R=4)
    return pol, pats


def run_seed(seed, pol, pats, orders):
    rng = random.Random(f"lattice3|test|{seed}")
    rows = []
    for width in WIDTHS:
        for i in range(PER_WIDTH):
            axis = "len" if rng.random() < 0.5 else "mag"
            a, b = sample_band(rng, axis, width)[1:]
            t = O.build_task(band_family(axis, a, b), seed * 1000 + width * 10 + i)
            fn = X.oracle_program(t, axis, a, b)
            ok = all(fn(x) == y for x, y in t["hidden"])
            nk = all(sum(x) == y for x, y in t["hidden"])
            arms = {"CURRENT": G.evaluate_tier(t, pol, pats, order=CURRENT, k=len(CURRENT)),
                    "ORACLE": {"identified": True, "correct": ok, "false_commit": not ok,
                               "abstained": False, "detected": True, "labels": 0,
                               "status": "oracle"},
                    "NORMAL": {"identified": True, "correct": nk, "false_commit": not nk,
                               "abstained": False, "detected": False, "labels": 0,
                               "status": "normal"}}
            for m, order in orders.items():
                arms["G%d" % m] = G.evaluate_tier(t, pol, pats, order=order, k=len(order))
            rows.append({"seed": seed, "width": width, "i": i, "axis": axis, "a": a, "b": b,
                         "arms": arms})
    return rows


def main():
    OUT.mkdir(exist_ok=True)
    pre_path = OUT / "LATTICE3_PREREGISTRATION.json"
    pol, pats = setup()
    t0 = time.time()
    if pre_path.exists():
        pre = json.loads(pre_path.read_text())
        seeds = pre["test_seeds"]
        dev = pre["dev_calibration"]
        design = pre["design"]
        print("RESUMED", sha(pre_path)[:16], flush=True)
    else:
        # design on a declared simulated distribution (fixed seed, no test data)
        drng = random.Random("lattice3|design|v1")
        design_bands = []
        for _ in range(3000):
            width = drng.choice(WIDTHS)
            axis = "len" if drng.random() < 0.5 else "mag"
            _a, _lo, _hi = sample_band(drng, axis, width)
            design_bands.append((_a, _lo, _hi, width))
        orders = {m: greedy(design_bands, m) + CURRENT for m in (4, 8, 12)}
        design = {
            "n": len(design_bands),
            "orders": {str(m): [list(p) for p in o[:m]] for m, o in orders.items()},
            "coverage": {str(m): round(st.fmean(
                1.0 if covered(b[0], b[1], b[2], o[:m]) else 0.0 for b in design_bands), 4)
                for m, o in orders.items()},
            "coverage_by_width": {str(w): {str(m): round(st.fmean(
                1.0 if covered(b[0], b[1], b[2], o[:m]) else 0.0 for b in design_bands if b[3] == w), 4)
                for m, o in orders.items()} for w in WIDTHS},
            "current_coverage": round(st.fmean(
                1.0 if covered(b[0], b[1], b[2], CURRENT) else 0.0 for b in design_bands), 4),
            "current_by_width": {str(w): round(st.fmean(
                1.0 if covered(b[0], b[1], b[2], CURRENT) else 0.0 for b in design_bands if b[3] == w), 4)
                for w in WIDTHS},
        }
        print("DESIGN", json.dumps(design["coverage_by_width"]), flush=True)
        used = used_seeds()
        beacon = get_drand_beacon()
        bb = bytes.fromhex(beacon["randomness"])
        seeds, i = [], 0
        while len(seeds) < N_TEST:
            s = int.from_bytes(hashlib.sha256(bb + b"|lattice3|" + i.to_bytes(4, "big")).digest()[:4],
                               "big") % 80000 + 60000
            if s not in seeds and s not in used:
                seeds.append(s)
            i += 1
        pre = {
            "schema": "cain42.rsi_lattice3.preregistration.v1",
            "organization": "FIRME AI CORPORATION", "status_line": STATUS,
            "study_id": STUDY,
            "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "question": ("How does declaration coverage depend on band width, and can a greedy "
                         "m-probe declaration cover wide bands while point bands remain hard?"),
            "prior_generation": ("LATTICE-2: 14/16 interior gaps silent; blanket m=16 repair."),
            "design": design,
            "widths": list(WIDTHS), "arms": ["CURRENT", "G4", "G8", "G12", "ORACLE", "NORMAL"],
            "dev_calibration": {},
            "test_seeds": seeds, "beacon": beacon,
            "sample": {"test_bands": len(seeds) * len(WIDTHS) * PER_WIDTH},
            "hypotheses": {
                "H1": ("CURRENT coverage <= 0.20 on width-1 bands and G8 <= 0.35 (point bands "
                       "need exact probes)"),
                "H2": "G8 coverage >= 0.95 on width-20 bands",
                "H3": ("on cover-silent test bands, G8 false <= 0.10 for width-20 and >= 0.40 "
                       "for width-1"),
                "H4": "ORACLE >= 0.95; NORMAL false >= 0.90 on nonempty bands",
                "H5": "coverage/false curves are monotone in m and width (reported)",
            },
            "decision_rule": "WIDTH_COVERAGE_LAW_SUPPORTED iff H1,H2,H3,H4.",
            "statistics": "Clopper-Pearson bounds; 12 fresh seeds x 8 bands/width.",
            "compute_limits": {"max_wall_seconds": 900, "max_tasks": 1000,
                               "no_external_api": True, "no_model_calls": True},
            "protected": ("Design bands use a fixed declared RNG; test seeds are fresh drand and "
                          "excluded from all prior preregistrations."),
        }
        freeze(pre_path, pre)
        ok, tsa = tsr_stamp(pre_path)
        print("FROZEN", sha(pre_path), tsa, flush=True)
        (OUT / "LATTICE3_PREREGISTRATION_TSA.json").write_text(
            json.dumps({"verified": ok, "url": tsa}, indent=1) + "\n")
        # rebuild orders for the run
        design_bands = []
        drng = random.Random("lattice3|design|v1")
        for _ in range(3000):
            width = drng.choice(WIDTHS)
            axis = "len" if drng.random() < 0.5 else "mag"
            _a, _lo, _hi = sample_band(drng, axis, width)
            design_bands.append((_a, _lo, _hi, width))
        orders = {m: greedy(design_bands, m) + CURRENT for m in (4, 8, 12)}

    # rebuild orders deterministically (resume-safe)
    design_bands = []
    drng = random.Random("lattice3|design|v1")
    for _ in range(3000):
        width = drng.choice(WIDTHS)
        axis = "len" if drng.random() < 0.5 else "mag"
        design_bands.append(sample_band(drng, axis, width))
    orders = {m: greedy(design_bands, m) + CURRENT for m in (4, 8, 12)}

    rows = []
    for s in seeds:
        rows.extend(run_seed(s, pol, pats, orders))
    res = {"schema": "cain42.rsi_lattice3.results.v1", "study_id": STUDY,
           "status_line": STATUS,
           "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "prereg_sha256": sha(pre_path), "test_seeds": seeds,
           "design": design,
           "by_width": {str(w): summarise([r for r in rows if r["width"] == w],
                                          ("CURRENT", "G4", "G8", "G12", "ORACLE", "NORMAL"))
                        for w in WIDTHS},
           "compute": {"wall_seconds": round(time.time() - t0, 1), "task_rows": len(rows),
                       "arm_evaluations": sum(len(r["arms"]) for r in rows),
                       "primitive_applications": int(sum(a.get("ops", 0) for r in rows
                                                         for a in r["arms"].values())),
                       "model_calls": 0, "external_api_calls": 0},
           "raw_rows": rows}
    bw = res["by_width"]
    h1 = res["design"]["current_by_width"]["1"] <= 0.20 and \
        res["design"]["coverage_by_width"]["1"]["8"] <= 0.35
    h2 = res["design"]["coverage_by_width"]["20"]["8"] >= 0.95
    # cover-silent test bands: CURRENT detect <= 0.05
    silent = [r for r in rows if r["arms"]["CURRENT"].get("detected") is False]
    s1 = [r for r in silent if r["width"] == 1]
    s20 = [r for r in silent if r["width"] == 20]
    f1 = st.fmean(r["arms"]["G8"]["false_commit"] for r in s1) if s1 else 0.0
    f20 = st.fmean(r["arms"]["G8"]["false_commit"] for r in s20) if s20 else 0.0
    h3 = f20 <= 0.10 and f1 >= 0.40
    h4 = all(bw[str(w)]["ORACLE"]["solve"] >= 0.95 for w in WIDTHS) and \
        all(bw[str(w)]["NORMAL"]["false_rate"] >= 0.90 for w in WIDTHS)
    verdict = "WIDTH_COVERAGE_LAW_SUPPORTED" if all([h1, h2, h3, h4]) else "NOT_SUPPORTED"
    res["verdicts"] = {"H1": h1, "H2": h2, "H3": h3, "H4": h4,
                       "silent_n": {"w1": len(s1), "w20": len(s20)},
                       "silent_G8_false": {"w1": round(f1, 4), "w20": round(f20, 4)},
                       "VERDICT": verdict}
    (OUT / "LATTICE3_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res["verdicts"], indent=1))
    print("design", json.dumps(res["design"]["coverage_by_width"]), json.dumps(res["design"]["current_by_width"]))
    for w in WIDTHS:
        print(w, {a: (bw[str(w)][a]["solve"], bw[str(w)][a]["false_rate"], bw[str(w)][a]["labels"]) for a in ("CURRENT", "G4", "G8", "G12", "ORACLE", "NORMAL")})
    print("done", res["compute"]["wall_seconds"], "s")


def b_width(b):
    return b[2] - b[1]


if __name__ == "__main__":
    main()
