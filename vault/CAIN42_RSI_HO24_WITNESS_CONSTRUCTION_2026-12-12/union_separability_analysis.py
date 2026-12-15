#!/usr/bin/env python3
"""POST-HOC addendum for RSI-HO-24: is the residual separable by the UNION space?

HO-24's frozen result was negative: neither the 48-input pool nor the constructed
short-input space broke the ~3% over-report floor on their own.

This addendum asks the diagnostic question: for every task whose accepted set
contains a wrong candidate, does *some* input in pool ∪ short separate that
candidate from the true function?  If yes, the floor is a single-space coverage
artifact and a union witness policy should close it.

Exploratory, not preregistered. Deterministic.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import pathlib
import random
import sys

REPO = pathlib.Path("/root/cain-studio-platform")
sys.path.insert(0, str(REPO))

from cain.meta_evo_v9.atom_dsl import BASE_OPS, REDUCERS, build_atom_catalog  # noqa: E402
from cain.ho10_power.depth_closure import build_tasks_from_specs, compose_atom, extend  # noqa: E402
from cain.ho10_power.phase_ho22_witness_repair import (  # noqa: E402
    BASE_NAMES, _ground, _matches, _probe_pool,
)

P = REPO / "CAIN42_RSI_HO24_WITNESS_CONSTRUCTION_2026-12-12"


def main():
    d = json.loads((P / "RSI_HO24_RESULTS.json").read_text())
    seeds = d["seeds"]
    l1 = build_atom_catalog(depth=2)
    l2, _ = extend(l1, BASE_OPS)
    cat = extend(l2, BASE_OPS)[0]
    atoms = list(cat.items())
    short = [list(t) for n in (1, 2, 3) for t in itertools.product([-3, 0, 1, 2, 3], repeat=n)]

    n_tasks = 0
    tasks_with_wrong = 0
    all_separable = 0
    detail = []
    for seed in seeds:
        for k_i in range(2):
            n_tasks += 1
            rng = random.Random(f"ho22|ho22|{seed + 1000 * k_i}")
            names = [rng.choice(BASE_NAMES) for _ in range(4)]
            red = rng.choice(list(REDUCERS))
            atom = compose_atom(names)
            true_fn = lambda xs, _a=atom, _r=REDUCERS[red]: _r(_a(xs))
            task = build_tasks_from_specs(seed + 1000 * k_i, [(names, red)], "ho22")[0]
            vis = task["train"] + task["adv"] + task["test"]
            hid = task["hidden_eval"]
            C = []
            for an, af in atoms:
                f = lambda xs, _a=af, _r=REDUCERS[red]: _r(_a(xs))
                if _matches(f, vis) and _matches(f, hid):
                    C.append((an, f))
            ground = _ground(random.Random(f"ho24|g|{seed}|{k_i}"), true_fn)
            wrong = [(an, f) for an, f in C if not _matches(f, ground)]
            if not wrong:
                continue
            tasks_with_wrong += 1
            inputs = _probe_pool(random.Random(f"ho24|p|{seed}|{k_i}")) + short
            ok = True
            for an, f in wrong:
                sep = False
                for x in inputs:
                    try:
                        if f(x) != true_fn(x):
                            sep = True
                            break
                    except Exception:
                        sep = True
                        break
                if not sep:
                    ok = False
                    break
            all_separable += 1 if ok else 0
            detail.append({"seed": seed, "k_i": k_i, "n_wrong": len(wrong),
                           "all_separable_by_union": ok})

    out = {
        "schema": "cain42.rsi_ho24.addendum.union_separability.v1",
        "class": "POST-HOC exploratory",
        "question": "Is the residual wrong candidate separable by pool UNION short space?",
        "tasks": n_tasks,
        "tasks_with_wrong_candidates": tasks_with_wrong,
        "all_separable_by_union": all_separable,
        "separable_rate": round(all_separable / max(1, tasks_with_wrong), 4),
        "interpretation": "If high, the HO-24 floor is a single-space coverage artifact, "
                          "not an information-theoretic limit.",
        "detail": detail,
        "code_sha256": hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),
    }
    (P / "RSI_HO24_ADDENDUM_UNION.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "detail"}, indent=1))


if __name__ == "__main__":
    main()
