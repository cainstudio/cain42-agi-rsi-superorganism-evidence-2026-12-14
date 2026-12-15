#!/usr/bin/env python3
"""Standalone reproduction of RSI-RESID-7 (Python 3.10+, standard library only)."""
from __future__ import annotations
import json, pathlib, sys, time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from cain.resid7.budget3 import build_p2, run_seed  # noqa: E402

EXPECT = {
    "static_solve": 0.8529411764705882, "static_ops": 14362.255514705883,
    "budget3_solve": 0.9411764705882353, "budget3_ops": 15178.854779411764,
    "beam_solve": 0.8529411764705882, "ratio": 1.0568573135236137,
    "delta": 0.08823529411764708, "eff_delta": 0.08170250000000004,
}


def main() -> int:
    pre = json.loads((HERE / "RESID7_PREREGISTRATION.json").read_text())
    seeds = pre["confirm_seeds"]
    p2 = build_p2(); t0 = time.time()
    ss = bs = bms = os_ = ob = 0.0
    for seed in seeds:
        a = run_seed(seed, "STATIC", p2)
        b = run_seed(seed, "BUDGET3", p2)
        c = run_seed(seed, "BEAM", p2)
        ss += a["solve"]; os_ += a["ops"]
        bs += b["solve"]; ob += b["ops"]
        bms += c["solve"]
    n = len(seeds)
    out = {"static_solve": ss / n, "static_ops": os_ / n,
           "budget3_solve": bs / n, "budget3_ops": ob / n,
           "beam_solve": bms / n, "ratio": ob / os_,
           "delta": (bs - ss) / n, "eff_delta": (bs - ss) / n - 0.08 * (ob - os_) / n / 10000.0,
           "wall_seconds": time.time() - t0}
    print(json.dumps(out, indent=1))
    bad = [f"{k}: {out[k]} != {v}" for k, v in EXPECT.items() if abs(out[k] - v) > 1e-6]
    if bad:
        print("REPRODUCTION: MISMATCH")
        for b in bad:
            print(" ", b)
        return 1
    print("REPRODUCTION: MATCH")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
