#!/usr/bin/env python3
"""Re-execute the frozen RSI-HO-10 study into ./reproduced/ without overwriting
the canonical evidence.  The preregistration is copied byte-for-byte and its
code-hash lock remains in force.
"""
from __future__ import annotations

import pathlib
import shutil
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[0]))

from cain.meta_evo_v8 import phase_rsi_ho10 as P  # noqa: E402

REP = HERE / "reproduced"
REP.mkdir(exist_ok=True)
for name in ("RSI_HO10_PREREGISTRATION.json", "RSI_HO10_PREREGISTRATION.tsr"):
    shutil.copy(HERE / name, REP / name)
P.OUT = REP
P.PRE = REP / "RSI_HO10_PREREGISTRATION.json"
P.RES = REP / "RSI_HO10_RESULTS.json"
P.main()
