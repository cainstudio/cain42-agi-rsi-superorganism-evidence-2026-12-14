#!/usr/bin/env bash
# Offline, zero-CAIN-import integrity verification of every shipped result.
set -uo pipefail
KIT="$(cd "$(dirname "$0")" && pwd)"
PKG="$(cd "$KIT/.." && pwd)"
PY="${PYTHON:-python3}"
FAIL=0
for v in "$PKG"/verify_ho5_e4_adaptbudget.py \
         "$PKG"/verify_ho5_l5_adaptbudget.py \
         "$PKG"/verify_ho7_lowmeta.py \
         "$PKG"/verify_ho7_m2_adaptbudget.py \
         "$PKG"/verify_ho7_r2g_compose.py \
         "$PKG"/verify_ho7_r2g.py \
         "$PKG"/verify_ho7_final.py \
         "$PKG"/verify_ho7_placebo.py \
         "$PKG"/verify_ho7_transfer.py \
         "$PKG"/verify_ho7_cascade.py \
         "$PKG"/verify_rsi_ho7_offline.py; do
  [ -f "$v" ] || { echo "MISSING $v"; FAIL=1; continue; }
  echo "=== $(basename "$v")"
  if [ "$(basename "$v")" = "verify_rsi_ho7_offline.py" ]; then
    if ! "$PY" -I "$v" "$PKG"; then FAIL=1; fi
  else
    if ! "$PY" -I "$v"; then FAIL=1; fi
  fi
done
echo
if [ "$FAIL" -eq 0 ]; then echo "ALL VERIFIERS PASS"; else echo "VERIFIER FAILURES PRESENT"; fi
exit "$FAIL"
