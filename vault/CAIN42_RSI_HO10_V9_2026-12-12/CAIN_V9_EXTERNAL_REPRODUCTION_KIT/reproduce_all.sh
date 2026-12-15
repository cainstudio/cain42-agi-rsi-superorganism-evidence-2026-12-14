#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
export PYTHONPATH="$ROOT"
python3 "$ROOT/src/cain_meta_evo_v9/phase_rsi_ho10_all_confirmatory.py"
