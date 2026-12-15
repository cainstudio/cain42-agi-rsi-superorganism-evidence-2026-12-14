#!/usr/bin/env bash
set -euo pipefail
PKG="$(cd "$(dirname "$0")/.." && pwd)"
python3 -I "$PKG/verify_rsi_ho7_offline.py" "$PKG"
