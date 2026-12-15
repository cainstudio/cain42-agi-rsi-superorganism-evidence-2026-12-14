#!/usr/bin/env python3
"""Tamper test: copy the repository to a temp dir, apply four tamperings, and require verify_showcase.py to FAIL each.
Standard library only. Never modifies the original. Usage: python3 verifier/tamper_test.py [--root DIR]"""
import argparse, json, shutil, subprocess, sys, tempfile
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--root", default=str(Path(__file__).resolve().parent.parent))
R = Path(ap.parse_args().root).resolve()
V = "verifier/verify_showcase.py"


def run(root):
    return subprocess.run([sys.executable, "-I", "-B", str(root / V), "--root", str(root)], capture_output=True, text=True).returncode


def edit_registry(root):
    p = root / "EXPERIMENT_REGISTRY.json"
    d = json.loads(p.read_text())
    d["rows"][0]["audit_status"] = "INDEPENDENTLY REPLICATED"
    p.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n")


def edit_report(root):
    p = next((root / "vault").glob("*/*_REPORT.md"))
    p.write_text(p.read_text().replace("NOT_SUPPORTED", "SUPPORTED", 1) + "\n")


def delete_file(root):
    next((root / "vault").glob("*/SHA256SUMS.txt")).unlink()


def add_file(root):
    (root / "vault" / "INJECTED.txt").write_text("not part of the release\n")


cases = {"modified registry row": edit_registry, "modified study report": edit_report, "deleted file": delete_file, "added file": add_file}
results = {}
with tempfile.TemporaryDirectory() as td:
    base = Path(td) / "clean"
    shutil.copytree(R, base, ignore=shutil.ignore_patterns(".git"))
    results["clean copy verifies"] = run(base) == 0
    for name, fn in cases.items():
        c = Path(td) / name.replace(" ", "_")
        shutil.copytree(base, c)
        fn(c)
        results[f"{name} detected"] = run(c) != 0
for k, v in results.items():
    print(("PASS " if v else "FAIL ") + k)
ok = all(results.values())
print(f"\nTAMPER TEST {'PASSED' if ok else 'FAILED'}: {sum(results.values())}/{len(results)}")
sys.exit(0 if ok else 1)
