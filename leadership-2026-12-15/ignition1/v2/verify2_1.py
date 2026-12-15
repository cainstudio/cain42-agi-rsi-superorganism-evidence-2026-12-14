#!/usr/bin/env python3
"""IGNITION-1 v2 offline verifier. Python stdlib only; imports nothing from CAIN or from analyze2.py.

usage:
  verify2.py check <data_dir> <results.json>     structure, equal-cost gate, independent recomputation
  verify2.py rerun <data_dir> <engine> <args...> re-executes the first replicate and compares bytes
                                                (args: Bout gens per split [salt])
  verify2.py tamper <data_dir> <results.json>    proves that edits to the raw rows are detected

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
FIXED = ["HUMAN_HC", "HUMAN_SA", "RANDOM_SEARCH", "KEY_REVERTED", "OTHER_REVERTED", "RANDOM_EDIT"]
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
        if len(rows) == 2 + len(LIN) * G + len(drivers) and \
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
            # v2.1: val_gain is saved to 5 decimals, so a real gain below 0.000005 prints as 0.0. Accept it only
            # if the program really changed; a rejected candidate must never show a positive gain.
            old = lin.get((r["arm"], r["gen"] - 1))
            changed = old is None or old["prog"] != r["prog"]
            if r["promoted"] == 1:
                promoted_ok &= r["val_gain"] > 0 or (r["val_gain"] == 0 and changed)
            else:
                # NO_INHERIT restarts from GEN0 every generation, so after a rejection it goes back to GEN0 by design
                promoted_ok &= r["val_gain"] <= 0 and (r["arm"] == "NO_INHERIT" or old is None or not changed)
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

    def promoted(k):
        lin, _ = index(reps[k])
        return [g for g in range(1, G + 1) if lin[("IGNITE", g)]["promoted"]]

    def first_promoted(key):
        out = []
        for k in complete:
            p = promoted(k)
            if len(p) >= 2:
                ign = index(reps[k])[1]
                out.append(ign[last][key] - ign["GEN%d" % p[0]][key])
        return out

    def mechanism():
        out = []
        for k in complete:
            n = [r for r in reps[k] if r["kind"] == "edits"][0]["n"]
            if n >= 2:
                ign = index(reps[k])[1]
                out.append(ign["OTHER_REVERTED"]["val_gain"] - ign["KEY_REVERTED"]["val_gain"])
        return out

    spec = {
        "P1": diff("I", last, "GEN0", "val_gain"), "P2": mechanism(), "P3": diff("I", last, "GEN0", "held_fam"),
        "P4": diff("N", "IGNITE", "FROZEN_G0", "held_fam"), "S1": first_promoted("val_gain"),
        "S1b": first_promoted("held_fam"), "S2": diff("N", "IGNITE", "FROZEN_GEN1", "held_fam"),
        "S3": diff("N", "IGNITE", "NO_INHERIT", "held_fam"), "S4": diff("I", last, "HUMAN_SA", "val_gain"),
        "S4b": diff("I", last, "HUMAN_HC", "val_gain"), "S5": diff("I", last, "RANDOM_SEARCH", "val_gain"),
        "S6": diff("I", last, "RANDOM_EDIT", "val_gain"), "PC": diff("I", "HUMAN_SA", "GEN0", "val_gain"),
        "NC": diff("I", "RANDOM_EDIT", "GEN0", "val_gain"),
    }
    for tag, x in spec.items():
        pub = [v for n, v in res["contrasts"].items() if n.split()[0] == tag]
        if not x:
            ck("recomputed " + tag, len(pub) == 1 and pub[0]["n"] == 0, "no eligible lineage")
            continue
        m = sum(x) / len(x)
        ck("recomputed " + tag, len(pub) == 1 and pub[0]["n"] == len(x) and abs(pub[0]["mean"] - m) < 6e-5, "%+.4f n=%d" % (m, len(x)))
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
