#!/usr/bin/env python3
"""Freeze CAIN-RSI-Bench v1 and the G0 baseline stack.

The frozen benchmark has five tier labels, family-disjoint train/validation/protected-test
splits, fixed seeds, fixed task counts, fixed operation ceilings, and no protected evaluation.
Tier 5 (string/graph domain) is declared as a held-out domain slot; the current list-domain
mechanisms do not claim competence there.
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import sys
import time

REPO = pathlib.Path("/root/cain-studio-platform")
sys.path.insert(0, str(REPO))

from cain.meta_evo_v3.phase4_rsi_so2 import get_drand_beacon, tsr_stamp  # noqa: E402
from cain.meta_evo_v10 import label_bound as L  # noqa: E402
from cain.rsi_bench_v1 import bench as B  # noqa: E402

OUT = REPO / "CAIN42_RSI_BENCH1_2026-12-14"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
TRAIN_SEEDS = tuple(range(81001, 81009))
VALID_SEEDS = tuple(range(82001, 82009))
PER = 8
CEILINGS = {"labels_per_task_max": 200, "policy_evals_per_generation": 16,
            "selection_ops_max": 5_000_000, "test_tasks_max": 64,
            "external_calls": 0, "model_calls": 0}


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def main():
    OUT.mkdir(exist_ok=True)
    spec_path = OUT / "BENCH1_SPEC.json"
    if spec_path.exists():
        spec = json.loads(spec_path.read_text())
        print("RESUMED", spec["bench_sha256"][:16], flush=True)
    else:
        beacon = get_drand_beacon()
        b = bytes.fromhex(beacon["randomness"])
        seeds, i = [], 0
        while len(seeds) < 8:
            s = int.from_bytes(hashlib.sha256(b + b"|bench1|" + i.to_bytes(4, "big")).digest()[:4],
                               "big") % 80000 + 100000
            if s not in seeds and s not in TRAIN_SEEDS and s not in VALID_SEEDS:
                seeds.append(s)
            i += 1
        spec = {
            "schema": "cain42.rsi_bench1.spec.v1",
            "organization": "FIRME AI CORPORATION",
            "status_line": STATUS,
            "benchmark": "CAIN-RSI-Bench v1",
            "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "tiers": B.TIERS,
            "splits": {
                "train": {"families": list(B.TRAIN), "seeds": list(TRAIN_SEEDS), "per_family": PER},
                "validation": {"families": list(B.VALID), "seeds": list(VALID_SEEDS), "per_family": PER},
                "test": {"families": list(B.TEST), "seeds": seeds, "per_family": PER,
                         "protected": True, "evaluated_in_freeze": False},
            },
            "task_counts": {"train": len(B.TRAIN) * len(TRAIN_SEEDS) * PER,
                            "validation": len(B.VALID) * len(VALID_SEEDS) * PER,
                            "test": len(B.TEST) * len(seeds) * PER},
            "mechanisms": {
                "B7": "BOUND-7 core multi-axis synthesis (M2, hybrid ladder)",
                "C": "COMPOSE axis-aligned union/intersection",
                "R1": "REL-1 monotone relational version space",
                "REL2": "REL-2 non-monotone relational version space",
                "REFUSE": "abstain after the axis audit",
            },
            "guard_probes": [list(z) for z in B.GUARD],
            "guard_budgets": list(B.GUARD_N),
            "candidate_policy_space": {
                "orders": "all nonempty tuples of length <=4 over (B7,C,R1,REL2)",
                "guard_n": list(B.GUARD_N),
                "n_candidates": len(B.candidate_policies()),
            },
            "g0_stack": {"name": "G0_BASELINE", "order": ["REL2"], "guard_n": 0,
                          "definition": "frozen strongest static stack from REL-2"},
            "compute_ceilings": CEILINGS,
            "test_seed_derivation": {"beacon": beacon, "stream": "bench1"},
            "code_sha256": {
                "cain/rsi_bench_v1/bench.py": sha(REPO / "cain/rsi_bench_v1/bench.py"),
                "cain/meta_evo_v10/nonmonotone_synth.py": sha(REPO / "cain/meta_evo_v10/nonmonotone_synth.py"),
                "cain/meta_evo_v10/relational_synth.py": sha(REPO / "cain/meta_evo_v10/relational_synth.py"),
                "cain/meta_evo_v10/compositional_synth.py": sha(REPO / "cain/meta_evo_v10/compositional_synth.py"),
                "cain/meta_evo_v10/multi_axis_v2.py": sha(REPO / "cain/meta_evo_v10/multi_axis_v2.py"),
                "cain/meta_evo_v10/label_bound.py": sha(REPO / "cain/meta_evo_v10/label_bound.py"),
                "cain/meta_evo_v10/observability_limit.py": sha(REPO / "cain/meta_evo_v10/observability_limit.py"),
            },
            "external_replications": 0, "model_calls": 0,
        }
        spec_path.write_text(json.dumps(spec, indent=1) + "\n")
        ok, tsa = tsr_stamp(spec_path)
        spec["bench_sha256"] = sha(spec_path)
        spec_path.write_text(json.dumps(spec, indent=1) + "\n")
        # The hash changes after inserting it; freeze the final file separately.
        spec["bench_sha256"] = sha(spec_path)
        spec_path.write_text(json.dumps(spec, indent=1) + "\n")
        ok, tsa = tsr_stamp(spec_path)
        (OUT / "BENCH1_FREEZE.json").write_text(json.dumps(
            {"bench_sha256": sha(spec_path), "rfc3161_verified": bool(ok), "tsa": tsa,
             "test_seeds_committed": seeds, "test_evaluated": False}, indent=1) + "\n")
        print("FROZEN", sha(spec_path)[:16], bool(ok), seeds, flush=True)

    spec = json.loads(spec_path.read_text())
    fams, dom, sets = L.candidate_sets()
    pats = L.unique_patterns(sets)
    prior = L.prior_weights(fams, {"tail": 0.6, "band": 0.2, "coincident": 0.1, "head": 0.1})
    _, pol = L.dp(prior, pats, R=4)
    allf = B.all_families()
    train = B.split_records({n: allf[n] for n in B.TRAIN}, TRAIN_SEEDS, PER, pol, pats)
    valid = B.split_records({n: allf[n] for n in B.VALID}, VALID_SEEDS, PER, pol, pats)
    dev = train + valid
    g0 = B.Policy("G0_BASELINE", ("REL2",), 0)
    base = {}
    for p in (g0, B.Policy("B7", ("B7",), 0), B.Policy("C", ("C",), 0),
              B.Policy("R1", ("R1",), 0), B.Policy("REL2", ("REL2",), 0)):
        base[p.name] = {"train": B.metrics(p, train), "validation": B.metrics(p, valid),
                        "dev": B.metrics(p, dev)}
    out = {"schema": "cain42.rsi_bench1.g0.v1", "bench_sha256": sha(spec_path),
           "status_line": STATUS, "g0": {"name": "G0_BASELINE", "order": ["REL2"], "guard_n": 0},
           "baselines": base, "excluded_tier5": "T5_STRUCTURALLY_DISTINCT is a declared held-out domain slot; no list-domain solver is claimed.",
           "protected_evaluated": False}
    (OUT / "G0_STACK.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: {"dev": round(v["dev"]["solve"], 4), "labels": round(v["dev"]["labels"], 2)}
                      for k, v in base.items()}, indent=1))


if __name__ == "__main__":
    main()
