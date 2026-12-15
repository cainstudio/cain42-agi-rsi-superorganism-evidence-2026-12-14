#!/usr/bin/env bash
# Fetches the public study repositories at pinned commits, assembles one code tree and runs the control.
# Needs git and Python 3 (standard library only). Usage: ./run.sh <new empty work dir>
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); mkdir -p "$1"; W=$(cd "$1" && pwd); mkdir -p "$W/src" "$W/tree/cain" "$W/results"
get(){ git init -q "$W/src/$1"; git -C "$W/src/$1" fetch -q --depth 1 "https://github.com/cainstudio/$1" "$2"; git -C "$W/src/$1" checkout -q FETCH_HEAD; }
get cain42-meta-evolution-rsi-so2-so3 44a2cc191cf7217d36fe63c5e9b72f5d85ea5beb
get cain42-superorganism-v4-compounding-rsi 603c85feac2f3ad3096142621e4303fc5fde3e66
get cain42-superorganism-v5-supreme-rsi 5af909fc0037b829ad52eab15c4857bf5109f143
get cain42-rsi-ho7-predictive-meta-v6 3545a52e17f6f15d6a5d9d331c93c6d686aae3bc
get cain42-rsi-ho8-v7-multimodal-rsi e04e64aa0b1c88cf87a6b4f2fbe6e17d62b21276
get cain42-rsi-ho9-v8-compositional-rsi afbc77d7b360c02612e1881e1bf96028fa18dd81
get cain42-rsi-ho10-v9-continuous-ood-rsi aee32dda4cc0513c160749853f05b758929b19fc
get cain42-hda1-stream-v2-rsi-evidence 5a1a3d43417c0b7a04091e5f3f50e5ae7df6e5a5
get cain-43-independent-reproduction 0dbb568920a7474f5bd6dd97d2b8266186f60d6c
S="$W/src"; C="$W/tree/cain"; touch "$C/__init__.py"
cp -r "$S"/cain42-hda1-stream-v2-rsi-evidence/src/cain_hda2_rsi "$C/hda2_rsi"
cp -r "$S"/cain-43-independent-reproduction/cain/ksr81r "$C/ksr81r"
for v in 3:cain42-meta-evolution-rsi-so2-so3 4:cain42-superorganism-v4-compounding-rsi 5:cain42-superorganism-v5-supreme-rsi 6:cain42-rsi-ho7-predictive-meta-v6 7:cain42-rsi-ho8-v7-multimodal-rsi 8:cain42-rsi-ho9-v8-compositional-rsi 9:cain42-rsi-ho10-v9-continuous-ood-rsi; do
  cp -r "$S/${v#*:}/src/cain_meta_evo_v${v%%:*}" "$C/meta_evo_v${v%%:*}"; done
cd "$W/tree"; for s in ho5 ho7 all_lines; do python3 "$here/$s.py" "$W/tree" "$W"; done
for f in ho5 ho7 all_lines; do cmp "$W/results/$f.json" "$here/results/$f.json" && echo "$f: identical to the published result"; done
