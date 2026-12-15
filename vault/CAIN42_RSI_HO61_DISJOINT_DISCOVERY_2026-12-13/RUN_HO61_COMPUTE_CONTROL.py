"""Post-hoc, non-sealed falsification of HO-61: is the DSB gain the DISAGREEMENT ranking,
or just the extra compute/version-space pass?

Control DSBM_FITS pays exactly the same selection cost as DSB:
  collect_fits(BUDGET)  ->  dsb_select over the universe (full scoring cost)
  -> discard the ranking, draw k inputs at random with DSB's per-task composition.
Only the top-k ranking is removed. Paired against the recorded HO-61 DSB rows on the
same seeds, tasks, universe, truth set and search RNG.
"""
import json
import pathlib
import random
import statistics as st
import sys
import time
from concurrent.futures import ProcessPoolExecutor

REPO = pathlib.Path("/root/cain-studio-platform")
sys.path.insert(0, str(REPO))
import multiprocessing as mp
mp.set_start_method("fork", force=True)

from cain.ho10_power import phase_ho61_disjoint_discovery as h61
from cain.ho10_power import phase_ho60_disjoint_coverage as d60
from cain.ho10_power import phase_ho55_fresh_transfer as h55
from cain.ho10_power import phase_ho57_headroom_carryover as h57

OUT = REPO / "CAIN42_RSI_HO61_DISJOINT_DISCOVERY_2026-12-13"


def run_stream(args):
    sid, order, tag = args
    cat = h55.FAM["A"]["cat"]()
    rows = []
    for pos, (seed, idx) in enumerate(order):
        task, true_fn, pool, _ = h55._ctx("A", seed, idx)
        key = f"{seed}|{idx}"
        T = {tuple(x) for x in d60.truth_inputs("MIXED_TRUTH", key, set(), tag)}
        univ = h61.task_universe(key, tag, T)
        fits, cops = h61.collect_fits(task, cat, random.Random(f"ho55|A|{seed}|{idx}"), h61.BUDGET)
        sel, sops = h61.dsb_select(fits, univ, h61.K, key)   # pay full DSB selection cost
        need = {"short": sum(1 for _, s in sel if s == "short"),
                "long": sum(1 for _, s in sel if s == "long")}
        rng = random.Random(f"ho61|ctrl|{key}")
        ctrl = []
        for stratum in ("short", "long"):
            cand = [x for x, s in univ if s == stratum]
            ctrl += [(x, stratum) for x in rng.sample(cand, need[stratum])]
        rng.shuffle(ctrl)
        truth = [(x, true_fn(x)) for x in sorted(T)]
        a, ok, viol, ops = h57._run("A", h61.BUDGET, task, [x for x, _ in ctrl],
                                    true_fn, seed, idx, truth, "DSBM_FITS", cat)
        rows.append({"arm": "DSBM_FITS", "stream": sid, "pos": pos, "seed": seed, "idx": idx,
                     "accepted": a, "true_ok": ok, "ops": ops,
                     "select_ops": cops + sops + len(ctrl),
                     "n_fits": len(fits), "battery_size": len(ctrl),
                     "bat_short": need["short"], "bat_long": need["long"]})
    return sid, rows


def main():
    res = json.load(open(OUT / "RSI_HO61_RESULTS.json"))
    pre = json.load(open(OUT / "RSI_HO61_PREREGISTRATION.json"))
    a_seeds = pre["seeds"]["A"]
    tag = pre["battery_tag"]
    streams = {sid: [(a_seeds[2 * sid + j // 6], j % 6) for j in range(h61.STREAM_LEN)]
               for sid in range(h61.N_STREAMS)}
    t0 = time.perf_counter()
    with ProcessPoolExecutor(5) as ex:
        outs = list(ex.map(run_stream, [(sid, streams[sid], tag) for sid in range(h61.N_STREAMS)]))
    wall = round(time.perf_counter() - t0, 2)
    rows = [r for _, rs in outs for r in rs]

    dsb = {(r["stream"], r["pos"]): r for r in res["raw_rows"] if r["arm"] == "DSB"}
    ctl = {(r["stream"], r["pos"]): r for r in rows}
    ks = sorted(ctl)
    W = lambda r: int(r["accepted"] and not r["true_ok"])
    b = sum(1 for k in ks if W(ctl[k]) and not W(dsb[k]))
    c = sum(1 for k in ks if W(dsb[k]) and not W(ctl[k]))
    p = h57.sign_test_p(b, c)
    print(f"wall {wall}s tasks {len(ks)}")
    print("DSB      wrong", sum(W(dsb[k]) for k in ks), "true", sum(dsb[k]["true_ok"] for k in ks))
    print("DSBM_FITS wrong", sum(W(ctl[k]) for k in ks), "true", sum(ctl[k]["true_ok"] for k in ks))
    print(f"paired DSB vs DSBM_FITS: b={b} c={c} p={p:.3g}")
    print("mean total ops DSB", round(st.fmean(dsb[k]['ops'] + dsb[k]['select_ops'] for k in ks)),
          "ctrl", round(st.fmean(ctl[k]['ops'] + ctl[k]['select_ops'] for k in ks)))
    (OUT / "HO61_COMPUTE_CONTROL.json").write_text(json.dumps(
        {"schema": "cain42.ho61.compute_control.exploratory.v1", "sealed": False,
         "note": "post-hoc falsification; not a preregistered arm",
         "wall_seconds": wall, "n_tasks": len(ks),
         "dsb_wrong": sum(W(dsb[k]) for k in ks), "ctl_wrong": sum(W(ctl[k]) for k in ks),
         "dsb_true": sum(dsb[k]["true_ok"] for k in ks),
         "ctl_true": sum(ctl[k]["true_ok"] for k in ks),
         "b": b, "c": c, "p": p, "rows": rows}, indent=1) + "\n")
    print("wrote", OUT / "HO61_COMPUTE_CONTROL.json")


if __name__ == "__main__":
    main()
