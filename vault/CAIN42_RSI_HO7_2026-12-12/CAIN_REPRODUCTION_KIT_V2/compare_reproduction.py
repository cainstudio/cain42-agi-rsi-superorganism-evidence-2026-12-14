#!/usr/bin/env python3
"""Compare a reproduced evidence directory against the frozen expected numbers.

Usage:
    python3 compare_reproduction.py <reproduced_dir> [<frozen_dir>]

Fails (exit 1) if the reproduced key metrics deviate beyond tolerance, or if
the reproduced verdicts differ from the frozen ones. This checks scientific
reproduction of the headline metrics, not just file integrity.
"""
from __future__ import annotations

import json
import pathlib
import sys

FROZEN = pathlib.Path(__file__).resolve().parents[2] / "CAIN42_RSI_HO7_2026-12-12"


def load(d: pathlib.Path, name: str) -> dict:
    return json.loads((d / name).read_text())


def close(a: float, b: float, tol: float) -> bool:
    return abs(a - b) <= tol


def main() -> int:
    rep = pathlib.Path(sys.argv[1])
    frz = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else FROZEN
    checks: list[tuple[str, bool, str]] = []

    e4_r = load(rep, "RSI_HO5_E4_ADAPTBUDGET_RESULTS.json")
    e4_f = load(frz, "RSI_HO5_E4_ADAPTBUDGET_RESULTS.json")
    checks.append(("E4 verdict", e4_r["verdict"] == e4_f["verdict"], f"{e4_r['verdict']} vs {e4_f['verdict']}"))
    checks.append(("E4 effect", close(e4_r["mean_diff"], e4_f["mean_diff"], 0.05),
                   f"{e4_r['mean_diff']:.4f} vs {e4_f['mean_diff']:.4f}"))
    checks.append(("E4 ops ratio", close(e4_r["ops_ratio"], e4_f["ops_ratio"], 0.03),
                   f"{e4_r['ops_ratio']:.4f} vs {e4_f['ops_ratio']:.4f}"))
    checks.append(("E4 zero FP", e4_r["fp"] == 0, f"fp={e4_r['fp']}"))

    m2_r = load(rep, "RSI_HO7_M2_AB600_RESULTS.json")
    m2_f = load(frz, "RSI_HO7_M2_AB600_RESULTS.json")
    checks.append(("M2 verdict", m2_r["verdict"] == m2_f["verdict"], f"{m2_r['verdict']} vs {m2_f['verdict']}"))
    checks.append(("M2 effect", close(m2_r["P1_vs_CM"]["mean"], m2_f["P1_vs_CM"]["mean"], 0.06),
                   f"{m2_r['P1_vs_CM']['mean']:.4f} vs {m2_f['P1_vs_CM']['mean']:.4f}"))
    checks.append(("M2 ops ratio", close(m2_r["ops_ratio_vs_CM"], m2_f["ops_ratio_vs_CM"], 0.03),
                   f"{m2_r['ops_ratio_vs_CM']:.4f} vs {m2_f['ops_ratio_vs_CM']:.4f}"))
    checks.append(("M2 zero FP", m2_r["fp"] == 0, f"fp={m2_r['fp']}"))

    ok = True
    for name, passed, detail in checks:
        print(("PASS " if passed else "FAIL ") + f"{name} ({detail})")
        ok &= passed
    print("REPRODUCTION", "MATCH" if ok else "MISMATCH")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
