#!/usr/bin/env bash
# Re-execute the two strongest confirmations into a sandbox directory, then
# compare the reproduced metrics against the frozen evidence.
# Never writes into the frozen evidence directory.
set -euo pipefail
KIT="$(cd "$(dirname "$0")" && pwd)"
PKG="$(cd "$KIT/.." && pwd)"
ROOT="$(cd "$PKG/.." && pwd)"
OUT="${CAIN_EVIDENCE_OUT:-/tmp/cain42_reproduction_$(date -u +%Y%m%dT%H%M%SZ)}"
mkdir -p "$OUT"
echo "Reproduction output: $OUT"
export PYTHONPATH="$ROOT"
export CAIN_EVIDENCE_OUT="$OUT"
export CAIN_REUSE_FROZEN_SEEDS=1
export CAIN_FROZEN_DIR="$PKG"
python3 "$ROOT/cain/meta_evo_v5/phase_rsi_ho5_e4_adaptbudget_confirm.py"
python3 "$ROOT/cain/meta_evo_v5/phase_rsi_ho7_m2_adaptbudget.py"
python3 "$KIT/compare_reproduction.py" "$OUT" "$PKG"
