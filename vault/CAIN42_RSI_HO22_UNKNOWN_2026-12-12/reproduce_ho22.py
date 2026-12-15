#!/usr/bin/env python3
"""Re-execute frozen RSI-HO-22 into ./reproduced/ without overwriting evidence."""
from __future__ import annotations
import pathlib, shutil, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[0]))
from cain.meta_evo_v9 import phase_rsi_ho22 as P  # noqa: E402
REP = HERE / "reproduced"; REP.mkdir(exist_ok=True)
for name in ("RSI_HO22_PREREGISTRATION.json", "RSI_HO22_PREREGISTRATION.tsr", "RSI_HO22_TSA.json"):
    shutil.copy(HERE / name, REP / name)
P.OUT = REP; P.PRE = REP / "RSI_HO22_PREREGISTRATION.json"
P.TSA = REP / "RSI_HO22_TSA.json"; P.RES = REP / "RSI_HO22_RESULTS.json"
P.main()
