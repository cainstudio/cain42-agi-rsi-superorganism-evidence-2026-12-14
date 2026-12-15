#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
export PYTHONPATH="$ROOT"
python3 "$ROOT/src/cain_meta_evo_v6/phase0_ho6_forensics.py"
python3 "$ROOT/src/cain_meta_evo_v6/phase_rsi_ho7_confirmatory.py"
python3 "$ROOT/src/cain_meta_evo_v6/phase_v6_successor_6gen_confirmatory.py"
