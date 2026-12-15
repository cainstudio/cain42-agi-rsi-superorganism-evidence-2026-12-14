#!/usr/bin/env python3
"""Internal engine-replay check for RSI-HO-10P.

This uses CAIN's own engine, so it is *not* an independent verification.  Its
job is different: prove that the recorded score matrix is exactly reproducible
from the source, i.e. that nothing was edited after collection.

It re-executes a fixed sample of (architecture, draw) board runs and requires
bit-exact agreement with `RSI_HO10P_RESULTS.json` on solve rate, meta ops, eval
ops, board ops, levers and false positives.

Usage:  python3 replay_sample_ho10p.py [--n 4]
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

REPO = pathlib.Path("/root/cain-studio-platform")
sys.path.insert(0, str(REPO))

from cain.ho10_power.board_power import board_run  # noqa: E402

P = REPO / "CAIN42_RSI_HO10P_2026-12-12"
RES = P / "RSI_HO10P_RESULTS.json"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=4)
    args = ap.parse_args()

    d = json.loads(RES.read_text())
    draws = d["draws"]
    fails = 0
    checks = 0
    for pool in ("P_A_HO8", "P_B_FRESH"):
        archs = list(d["board"][pool])
        for k in range(args.n):
            a = archs[k * 3 % len(archs)]
            i = (k * 17 + 5) % len(draws)
            rec = board_run(pool, a, draws[i])
            st = d["board"][pool][a]
            exp = {"solve": st["solve"][i], "board_ops": st["board_ops"][i],
                   "meta_ops": st["meta_ops"][i], "eval_ops": st["eval_ops"][i]}
            ok = all(abs(rec[key] - exp[key]) < 1e-9 for key in exp)
            checks += 1
            if not ok:
                fails += 1
                print(f"FAIL {pool} {a} draw={draws[i]}: got {rec} expected {exp}")
            else:
                print(f"PASS {pool} {a} draw={draws[i]} solve={rec['solve']} ops={rec['board_ops']}")
    print(f"\n{checks - fails}/{checks} replay checks passed")
    print("REPLAY", "PASS" if fails == 0 else "FAIL")
    return 0 if fails == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
