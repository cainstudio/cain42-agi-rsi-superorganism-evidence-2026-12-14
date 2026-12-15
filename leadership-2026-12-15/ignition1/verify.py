#!/usr/bin/env python3
"""IGNITION-1 offline verifier. Python stdlib only; imports nothing from CAIN or from analyze.py.

usage:
  verify.py check <data_dir> <results.json>     structure, equal-cost gate, independent recomputation
  verify.py rerun <data_dir> <engine> <args...> re-executes the first replicate and compares bytes
                                                (args: Bout gens per split [salt])
  verify.py tamper <data_dir> <results.json>    proves that edits to the raw rows are detected

A PASS means the published numbers follow from the published rows. It does NOT mean the
science is right, and it is NOT an independent replication.
"""
import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile

LIN = ["IGNITE", "FROZEN_G0", "HUMAN_HC", "HUMAN_SA", "PLACEBO_SHUFFLED",
       "RANDOM_SEARCH", "NO_INHERIT", "FROZEN_GEN1"]
FIXED = ["HUMAN_HC", "HUMAN_SA", "RANDOM_SEARCH", "GENLAST_SHUFFLED"]
COST_TOLERANCE = 0.05


def load(d):
    reps = {}
    for f in sorted(glob.glob(os.path.join(d, "rep_*.jsonl"))):
        with open(f) as fh:
            for line in fh:
                r = json.loads(line)
                reps.setdefault(r["rep"], []).append(r)
    return reps


def index(rows):
    lin = {(r["arm"], r["gen"]): r for r in rows if r["kind"] == "lineage"}
    ign = {r["driver"]: r for r in rows if r["kind"] == "ignition"}
    return lin, ign


def check(d, res, quiet=False):
    fails = []

    def ck(name, ok, detail=""):
        if not ok:
            fails.append(name)
        if not quiet:
            print(("PASS " if ok else "FAIL ") + name + (" " + detail if detail else ""))

    reps = load(d)
    res = json.load(open(res))
    G = res["G"]
    drivers = ["GEN%d" % g for g in range(G + 1)] + FIXED
    complete = []
    for k, rows in sorted(reps.items()):
        lin, ign = index(rows)
        if len(rows) == 1 + len(LIN) * G + len(drivers) and \
           set(lin) == {(a, g) for a in LIN for g in range(1, G + 1)} and set(ign) == set(drivers):
            complete.append(k)
    ck("replicate count matches", len(complete) == res["reps_complete"], "%d" % len(complete))
    ck("incomplete replicates are disclosed", sorted(set(reps) - set(complete)) == res["reps_incomplete"])
    if not complete:
        return fails + ["no complete replicates"]

    worst = {"lineage": (0.0, ""), "ignition test": (0.0, "")}
    same_start = promoted_ok = True
    for k in complete:
        lin, ign = index(reps[k])
        for g in range(1, G + 1):
            c = {a: lin[(a, g)]["cost"] for a in LIN}
            worst["lineage"] = max(worst["lineage"], (max(c.values()) / min(c.values()) - 1, "cheapest: " + min(c, key=c.get)))
        c = {x: ign[x]["cost"] for x in drivers}
        worst["ignition test"] = max(worst["ignition test"], (max(c.values()) / min(c.values()) - 1, "cheapest: " + min(c, key=c.get)))
        # generation 1: IGNITE, FROZEN_G0, NO_INHERIT and FROZEN_GEN1 are the same computation
        first = {lin[(a, 1)]["prog"] for a in ("IGNITE", "FROZEN_G0", "NO_INHERIT", "FROZEN_GEN1")}
        same_start &= len(first) == 1
        for r in lin.values():
            promoted_ok &= (r["promoted"] == 1) == (r["val_gain"] > 0)
    for part, (w, who) in worst.items():
        ck("equal-cost gate, %s (max spread <= 5%%)" % part, w <= COST_TOLERANCE, "worst %.2f%%, %s" % (100 * w, who))
    ck("arms are identical before they can differ", same_start)
    ck("promotion rule was followed", promoted_ok)

    def diff(kind, a, b, key):
        out = []
        for k in complete:
            lin, ign = index(reps[k])
            t = ign if kind == "I" else {x[0]: v for x, v in lin.items() if x[1] == G}
            out.append(t[a][key] - t[b][key])
        return out

    last = "GEN%d" % G
    spec = {
        "H1 ": ("I", last, "GEN0", "val_gain"), "H1b": ("I", last, "GEN0", "held_fam"),
        "H2 ": ("N", "IGNITE", "FROZEN_G0", "held_fam"), "H3 ": ("I", last, "GEN1", "val_gain"),
        "H3b": ("I", last, "GEN1", "held_fam"), "H4 ": ("I", last, "GENLAST_SHUFFLED", "val_gain"),
        "H5 ": ("I", last, "HUMAN_HC", "val_gain"), "H6 ": ("I", last, "HUMAN_SA", "val_gain"),
        "H7 ": ("N", "IGNITE", "HUMAN_HC", "held_fam"), "H8 ": ("I", last, "RANDOM_SEARCH", "val_gain"),
        "H8b": ("I", last, "RANDOM_SEARCH", "held_fam"), "H9 ": ("N", "IGNITE", "NO_INHERIT", "held_fam"),
        "H10": ("N", "IGNITE", "FROZEN_GEN1", "held_fam"), "PC ": ("I", "HUMAN_SA", "GEN0", "val_gain"),
        "NC ": ("I", "GENLAST_SHUFFLED", "RANDOM_SEARCH", "val_gain"),
    }
    for tag, (kind, a, b, key) in spec.items():
        pub = [v for n, v in res["contrasts"].items() if n[:3] == tag]
        x = diff(kind, a, b, key)
        m = sum(x) / len(x)
        ok = len(pub) == 1 and abs(pub[0]["mean"] - m) < 6e-5 and pub[0]["wins"] == sum(v > 0 for v in x)
        ck("recomputed " + tag.strip(), ok, "%+.4f" % m)
    return fails


def tamper(d, res):
    """Each edit must cause a failure that the untouched data does not have."""
    before = set(check(d, res, quiet=True))
    files = sorted(glob.glob(os.path.join(d, "rep_*.jsonl")))
    last = "GEN%d" % json.load(open(res))["G"]

    def inflate(rows):
        for r in rows:
            if r.get("driver") == last:
                r["val_gain"] += 0.05

    def cost(rows):
        for r in rows:
            if r.get("driver") == last:
                r["cost"] *= 2

    def drop(rows):
        del rows[-1]

    def promote(rows):
        r = next(r for r in rows if r["kind"] == "lineage")
        r["promoted"] ^= 1

    bad = 0
    for name, fn in (("inflated score", inflate), ("hidden extra compute", cost),
                     ("deleted row", drop), ("forged promotion", promote)):
        t = tempfile.mkdtemp()
        for f in files:
            shutil.copy(f, t)
        p = os.path.join(t, os.path.basename(files[0]))
        rows = [json.loads(x) for x in open(p)]
        fn(rows)
        with open(p, "w") as fh:
            fh.writelines(json.dumps(r) + "\n" for r in rows)
        caught = bool(set(check(t, res, quiet=True)) - before)
        print(("PASS " if caught else "FAIL ") + "tamper detected: " + name)
        bad += not caught
        shutil.rmtree(t)
    return bad


def rerun(d, engine, args):
    f = sorted(glob.glob(os.path.join(d, "rep_*.jsonl")))[0]
    rep = os.path.basename(f)[4:-6]
    out = subprocess.run([engine, "lineage", rep] + args, capture_output=True).stdout
    ok = out == open(f, "rb").read()
    print(("PASS " if ok else "FAIL ") + "replicate %s re-executed byte-identically" % rep)
    return not ok


if __name__ == "__main__":
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    if sys.argv[1] == "check":
        bad = check(sys.argv[2], sys.argv[3])
        print("OVERALL", "FAIL" if bad else "PASS")
    elif sys.argv[1] == "tamper":
        bad = tamper(sys.argv[2], sys.argv[3])
    elif sys.argv[1] == "rerun":
        bad = rerun(sys.argv[2], sys.argv[3], sys.argv[4:])
    else:
        sys.exit(__doc__)
    sys.exit(1 if bad else 0)
