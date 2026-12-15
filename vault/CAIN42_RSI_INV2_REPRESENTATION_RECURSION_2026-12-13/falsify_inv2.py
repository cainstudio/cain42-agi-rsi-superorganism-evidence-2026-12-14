#!/usr/bin/env python3
"""Post-hoc falsification controls for RSI-INV-2 (exploratory, not preregistered).

1. RAND1 pipeline: replace the three validated round-1 terms with three random one-shot terms.
   If the specific selection is causal, the pipeline must lose H8 and H12 capability.
2. Label shuffle: permute the visible outputs of H8/H12; a genuine mechanism should not fit.
3. Pool-order shuffle: reverse the retained pool; capability should survive (cost may change).

These are reported as exploratory controls; they do not enter the preregistered verdict.
"""
import json
import pathlib
import random
import sys

REPO = pathlib.Path("/root/cain-studio-platform")
sys.path.insert(0, str(REPO))
from cain.meta_evo_v10 import inv2_representation_recursion as M  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent


def main():
    pre = json.loads((HERE / "INV2_PREREGISTRATION.json").read_text())
    beacon = pre["randomness_beacon"]
    dev1 = pre["seeds"]["dev1"]
    dev2 = pre["seeds"]["dev2"]
    seeds = pre["seeds"]["confirmatory"][:6]
    S = M.build_study(beacon, dev1, dev2)
    print("round1", [t["name"] for t in S["s1"]], "round2", [t["name"] for t in S["s2"]])

    # ---------------- 1. RAND1 pipeline ----------------
    rng = random.Random("inv2|falsify|rand1|" + beacon["randomness"])
    s1_concepts = {t["concept"] for t in S["s1"]}
    candidates = [c for c in S["flat"][len(S["dpool"]):] if c[2] not in s1_concepts]
    rng.shuffle(candidates)
    rand1 = [{"name": c[0], "fn": c[1], "concept": c[2]} for c in candidates[:len(S["s1"])]]
    p1r = S["dpool"] + [(t["name"], t["fn"], t["concept"]) for t in rand1]
    g2 = [[M.build_task(M.FAMILIES[t], s, t) for s in dev2] for t in ("G1", "G2")]
    s2r, ops2r = M.invent(p1r, g2)
    p2r = p1r + [(t["name"], t["fn"], t["concept"]) for t in s2r]
    rand1_rows = []
    for seed in seeds:
        for fam in ("H8", "H12"):
            task = M.build_task(M.FAMILIES[fam], seed, fam)
            a = M.product_search(p1r, task, 2)
            b = M.product_search(p2r, task, 2)
            rand1_rows.append({"seed": seed, "family": fam,
                               "ITER1_rand": a["solved"], "ITER2_rand": b["solved"],
                               "ops1": a["ops"], "ops2": b["ops"], "term2": b["term"]})

    # ---------------- 2. label shuffle ----------------
    label_rows = []
    for seed in seeds:
        for fam in ("H8", "H12"):
            task = M.build_task(M.FAMILIES[fam], seed, fam)
            vis = M.visible(task)
            ys = [y for _, y in vis]
            r = random.Random(f"inv2|shuffle|{fam}|{seed}")
            r.shuffle(ys)
            st = dict(task)
            st["train"] = list(zip([x for x, _ in task["train"]], ys[:12]))
            st["test"] = list(zip([x for x, _ in task["test"]], ys[12:]))
            a = M.product_search(S["p1"], st, 2)
            b = M.product_search(S["p2"], st, 2)
            label_rows.append({"seed": seed, "family": fam,
                               "ITER1_shuffled": a["solved"], "ITER2_shuffled": b["solved"],
                               "fp1": a["fp"], "fp2": b["fp"], "ops1": a["ops"], "ops2": b["ops"]})

    # ---------------- 3. pool-order shuffle ----------------
    order_rows = []
    r = random.Random("inv2|falsify|order|" + beacon["randomness"])
    p1s = list(S["p1"])
    p2s = list(S["p2"])
    r.shuffle(p1s)
    r.shuffle(p2s)
    for seed in seeds:
        for fam in ("H8", "H12"):
            task = M.build_task(M.FAMILIES[fam], seed, fam)
            a = M.product_search(p1s if fam == "H8" else p2s, task, 2)
            order_rows.append({"seed": seed, "family": fam, "solved": a["solved"],
                               "ops": a["ops"], "term": a["term"]})

    out = {
        "schema": "cain42.rsi_inv2.falsification.v1",
        "status_line": M.STATUS,
        "study_id": M.STUDY,
        "prereg_sha256": pre.get("prereg_sha256"),
        "note": "Exploratory post-hoc controls. Not part of the preregistered verdict.",
        "rand1": {"selected": [{"name": t["name"], "concept": list(t["concept"])} for t in rand1],
                  "round2_found": [t["name"] for t in s2r], "round2_ops": ops2r,
                  "rows": rand1_rows,
                  "solve_iter1": sum(1 for x in rand1_rows if x["ITER1_rand"]) / len(rand1_rows),
                  "solve_iter2": sum(1 for x in rand1_rows if x["ITER2_rand"]) / len(rand1_rows)},
        "label_shuffle": {"rows": label_rows,
                          "solve_iter1": sum(1 for x in label_rows if x["ITER1_shuffled"]) / len(label_rows),
                          "solve_iter2": sum(1 for x in label_rows if x["ITER2_shuffled"]) / len(label_rows),
                          "fp": sum(x["fp1"] + x["fp2"] for x in label_rows)},
        "pool_order": {"rows": order_rows,
                       "solve": sum(1 for x in order_rows if x["solved"]) / len(order_rows)},
    }
    (HERE / "INV2_FALSIFICATION.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: (v if k != "rows" else len(v)) for k, v in out.items()
                      if k in ("rand1", "label_shuffle", "pool_order")}, indent=1))
    print("rand1 solve ITER1/ITER2", out["rand1"]["solve_iter1"], out["rand1"]["solve_iter2"])
    print("label shuffle solve ITER1/ITER2", out["label_shuffle"]["solve_iter1"],
          out["label_shuffle"]["solve_iter2"], "fp", out["label_shuffle"]["fp"])
    print("pool order solve", out["pool_order"]["solve"])


if __name__ == "__main__":
    main()
