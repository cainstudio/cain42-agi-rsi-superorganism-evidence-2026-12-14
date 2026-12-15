#!/bin/sh
# usage: replicate.sh pilot|confirm FIRST LAST [SALT]
set -eu
cd "$(dirname "$0")"
[ $# -ge 3 ] || { echo "usage: $0 pilot|confirm FIRST LAST [SALT]" >&2; exit 2; }
split=$1; first=$2; last=$3; salt=${4:-}
if [ "$split" = confirm ] && [ -z "$salt" ]; then echo "confirm needs a drand salt" >&2; exit 2; fi
out="my_run_$split"; [ ! -e "$out" ] || { echo "$out exists; move it first" >&2; exit 2; }
mkdir "$out"
${CC:-gcc} -O3 -o ignition ignition.c -lm 2>/dev/null
./ignition selftest > "$out/selftest.txt" || { echo "SELFTEST FAILED" >&2; exit 1; }
{ date -u; uname -srm; ${CC:-gcc} --version | head -1; sha256sum ignition.c analyze.py verify.py 2>/dev/null || shasum -a 256 ignition.c analyze.py verify.py; } > "$out/environment.txt"
r=$first
while [ "$r" -le "$last" ]; do
  ./ignition lineage "$r" 60 4 4 "$split" $salt > "$out/rep_$r.jsonl"
  if [ "$split" = pilot ] && [ -f "pilot_rows/rep_$r.jsonl" ]; then
    if cmp -s "$out/rep_$r.jsonl" "pilot_rows/rep_$r.jsonl"; then echo "rep $r: identical to published"; else echo "rep $r: DIFFERS from published (please report)"; fi
  else echo "rep $r: done"; fi
  r=$((r+1))
done
if [ "$((last-first))" -ge 1 ]; then
  python3 -I analyze.py "$out" "$out/results.json" > "$out/analysis.txt"
  python3 -I verify.py check "$out" "$out/results.json" | tail -1
fi
echo "Results in $out/. To report them, use SUBMISSION.md."
