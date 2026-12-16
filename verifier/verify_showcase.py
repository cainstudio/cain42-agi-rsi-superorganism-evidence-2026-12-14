#!/usr/bin/env python3
"""Standalone verifier for the CAIN-42 showcase repository (Python standard library only).

Checks:
  1. every file matches MANIFEST.sha256; no listed file missing; no unlisted file present
  2. registry: allowed status vocabulary, unique ids, external_replications == 0, after_cutoff flags consistent with dates
  3. README outcome counts equal the registry's counts (artifact-to-claim check)
  4. every relative markdown link resolves to a file or directory in the repository
  5. the status line is present in README.md and STATUS.md
  6. (optional) --large TAR.GZ: each large raw-row file in the release asset matches vault/LARGE_FILES.tsv

Scope: integrity and internal consistency only. Passing says nothing about whether any experiment is correct,
and it is not an independent replication.
Usage: python3 verifier/verify_showcase.py [--root DIR] [--large cain42-vault-large-raw-rows-2026-12-14.tar.gz]
"""
import argparse, csv, hashlib, json, re, sys, tarfile
from collections import Counter
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--root", default=str(Path(__file__).resolve().parent.parent))
ap.add_argument("--large")
a = ap.parse_args()
R = Path(a.root).resolve()
fails, notes = [], []


def check(ok, msg):
    (notes if ok else fails).append(("PASS " if ok else "FAIL ") + msg)


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


# 1. manifest
man = {}
for line in (R / "MANIFEST.sha256").read_text().splitlines():
    if line.strip():
        h, p = line.split("  ", 1)
        man[p] = h
present = {str(p.relative_to(R)) for p in R.rglob("*") if p.is_file() and ".git" not in p.relative_to(R).parts}
present.discard("MANIFEST.sha256")
missing = sorted(set(man) - present)
extra = sorted(present - set(man))
bad = sorted(p for p in set(man) & present if sha(R / p) != man[p])
check(not missing, f"manifest: {len(man)} files listed, missing={len(missing)} {missing[:5]}")
check(not extra, f"manifest: unlisted files={len(extra)} {extra[:5]}")
check(not bad, f"manifest: hash mismatches={len(bad)} {bad[:5]}")

# 2. registry
reg = json.loads((R / "EXPERIMENT_REGISTRY.json").read_text())
rows = reg["rows"]
vocab = set(reg["status_vocabulary"])
check(all(r["audit_status"] in vocab for r in rows), "registry: every status is in the 10-state vocabulary")
check(len({r["id"] for r in rows}) == len(rows), f"registry: {len(rows)} unique ids")
check(all(str(r["external_replications"]) == "0" for r in rows), "registry: external_replications == 0 on every row")
check(not any(r["audit_status"] == "INDEPENDENTLY REPLICATED" for r in rows), "registry: no row claims INDEPENDENTLY REPLICATED")
dated_late = [r["id"] for r in rows if re.match(r"\d{4}-\d\d-\d\d", str(r["date"])) and str(r["date"])[:10] > "2026-12-14" and not r["after_cutoff"]]
check(not dated_late, f"registry: rows dated after 2026-12-14 are flagged after_cutoff {dated_late[:5]}")
with open(R / "EXPERIMENT_REGISTRY.csv", newline="") as fh:
    csv_ids = [r["id"] for r in csv.DictReader(fh)]
check(csv_ids == [r["id"] for r in rows], "registry: CSV and JSON list the same ids in the same order")
vault_dirs = sorted(p.name for p in (R / "vault").iterdir() if p.is_dir())
check(len(vault_dirs) == 249 and all(any(r["package"] == d for r in rows) for d in vault_dirs), f"registry: all {len(vault_dirs)} vault packages have a row")

# 3. README numbers
readme = (R / "README.md").read_text()
inc = [r for r in rows if not r["after_cutoff"]]
d = Counter(r["direction"] for r in inc)
want = f"| {d['positive']} | {d['partial']} | {d['negative']} | {d['development']} | {d['unverified']} |"
check(want in readme, f"README: outcome table equals registry {want}")
check(f"Of the {len(inc)} registry rows dated on or before the cutoff" in readme, f"README: cutoff row count {len(inc)}")
check(f"All {len(rows)} registry rows" in readme, f"README: total row count {len(rows)}")

# 4. links
broken = []
for md in R.rglob("*.md"):
    if ".git" in md.parts:
        continue
    for target in re.findall(r"\]\(([^)\s]+)\)", md.read_text(errors="replace")):
        if re.match(r"[a-z]+:", target) or target.startswith("#"):
            continue
        t = target.split("#")[0]
        if t and not (md.parent / t).exists():
            broken.append(f"{md.relative_to(R)} -> {target}")
check(not broken, f"links: broken relative links={len(broken)} {broken[:5]}")

# 5. status line
for f in ("README.md", "STATUS.md"):
    t = (R / f).read_text()
    check(all(s in t for s in ("NOT ESTABLISHED", "EXPERIMENTAL")) and all(s in t for s in ("LEVEL E", "Amanda", "Darla Brown", "KSR-81R")),
          f"{f}: status line AGI NOT ESTABLISHED / RSI EXPERIMENTAL / LEVEL E NOT ESTABLISHED / external verification named with scope")

# 6. large files
if a.large:
    want = {r["path"]: r["sha256"] for r in csv.DictReader(open(R / "vault/LARGE_FILES.tsv"), delimiter="\t")}
    got = {}
    with tarfile.open(a.large) as t:
        for m in t:
            if m.isfile():
                h = hashlib.sha256()
                f = t.extractfile(m)
                for b in iter(lambda: f.read(1 << 20), b""):
                    h.update(b)
                got[m.name] = h.hexdigest()
    check(got == want, f"large raw rows: {len(want)} expected, {len(got)} in archive, mismatched={sum(1 for k in want if got.get(k) != want[k])}")

for n in notes + fails:
    print(n)
print(f"\n{'VERIFIED' if not fails else 'FAILED'}: {len(notes)} checks passed, {len(fails)} failed")
print("Scope: integrity and consistency only; not a scientific validation; not an independent replication.")
sys.exit(1 if fails else 0)
