"""Exploratory pilot for RSI-OW-1 (NOT part of the confirmatory sample).

One arbitrary pool (seed 7001), hash-picked atoms, three closed-world arms.
It established that the failure mode is observable and cheap to measure; the
confirmatory study uses fresh drand seeds and the frozen selection rule.

Run from the repository root:
    python3 cain/meta_evo_v9/pilot_ow1.py
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import sys

REPO = pathlib.Path("/root/cain-studio-platform")
sys.path.insert(0, str(REPO))

from cain.meta_evo_v9.phase_rsi_ow1 import (  # noqa: E402
    NAMES,
    NOVEL,
    apply_validation,
    identify,
    make_pool,
    pred_matrix,
    truth_vector,
    CAT,
)

OUT = REPO / "CAIN42_RSI_OW1_OPENWORLD_2026-12-12"
SEED = 7001


def main():
    pool = make_pool(SEED)
    pred = pred_matrix(pool)
    out_atoms = sorted(
        [n for n in NOVEL if signature_distinct(n, pool)],
        key=lambda n: hashlib.sha256(("ow1|" + n).encode()).hexdigest(),
    )[:8]
    in_atoms = sorted(
        NAMES, key=lambda n: hashlib.sha256(("ow1in|" + n).encode()).hexdigest()
    )[:8]
    report = {"seed": SEED, "in_world": in_atoms, "out_world": out_atoms, "arms": {}}
    for world, atoms, truths in (
        ("IN", in_atoms, [truth_vector(CAT[a], pool) for a in in_atoms]),
        ("OUT", out_atoms, [truth_vector(NOVEL[a], pool) for a in out_atoms]),
    ):
        for arm in ("PASSIVE", "RANDOM", "ACTIVE"):
            rows = []
            for atom, tv in zip(atoms, truths):
                st1, candle, used, _ = identify(pred, tv, arm, SEED)
                dec, probes, bad = apply_validation(st1, candle, used, tv, pred,
                                                     SEED, atom, arm)
                rows.append({"atom": atom, "stage1": st1,
                             "candle": NAMES[candle] if candle is not None else None,
                             "decision": dec, "validation_disagreements": bad,
                             "queries": len(used) + len(probes)})
            report["arms"][f"{world}:{arm}"] = {
                "singleton": sum(r["stage1"] == "singleton" for r in rows),
                "empty": sum(r["stage1"] == "empty" for r in rows),
                "cap": sum(r["stage1"] == "cap" for r in rows),
                "mean_queries": round(sum(r["queries"] for r in rows) / len(rows), 3),
                "rows": rows,
            }
    # validation dose on the pilot's OUT:ACTIVE singletons
    val = {}
    for m in (5, 10):
        det = acc = 0
        for atom, tv in zip(out_atoms, truths_out(pool, out_atoms)):
            st1, candle, used, _ = identify(pred, tv, "ACTIVE", SEED)
            dec, probes, bad = apply_validation(st1, candle, used, tv, pred,
                                                 SEED, atom, f"VAL{m}")
            det += dec == "abstain"
            acc += dec == "accept"
        val[f"VAL{m}"] = {"detected": det, "false_accept": acc}
    report["validation_on_out_active"] = val
    (OUT / "PILOT_RAW.json").write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "rows"}
                      for k, v in report["arms"].items()}, indent=1))
    print(json.dumps(report["validation_on_out_active"], indent=1))


def truths_out(pool, atoms):
    return [truth_vector(NOVEL[a], pool) for a in atoms]


def signature_distinct(name, pool):
    s = truth_vector(NOVEL[name], pool)
    return all(not (s == truth_vector(CAT[a], pool)).all() for a in NAMES)


if __name__ == "__main__":
    main()
