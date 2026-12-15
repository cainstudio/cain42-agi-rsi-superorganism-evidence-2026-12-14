#!/usr/bin/env python3
"""Zero-CAIN-import verifier for RSI-PRIM-30 (shift certification).

Re-implements the feature algebra, candidate basis, greedy solver and probe logic from scratch,
reads the exact dumped task data, and replays every recorded row: accepted term, OOD result,
same-distribution acceptance, decoy flag and exact ops. Then recomputes aggregates, attribution,
flags and the verdict.

This establishes internal consistency of the recorded evidence with the declared mechanism. It is
not external replication and not a proof that the scientific claims are true.
"""
import hashlib
import itertools
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
STUDY = "RSI-PRIM-30-SHIFT-CERTIFICATION"

FEATS = {
    "max": lambda x: max(x) if x else 0,
    "len": lambda x: len(x),
    "min": lambda x: min(x) if x else 0,
    "range": lambda x: (max(x) - min(x)) if x else 0,
    "sum": lambda x: sum(x),
    "sum_sq": lambda x: sum(v * v for v in x),
}
FN = sorted(FEATS)


def fail(m):
    print("FAIL:", m)
    print("PRIM30 VERIFY FAILED")
    return 1


def _div(a, b):
    return int(a) // int(b) if b else 0


def declared():
    out = []
    for n in FN:
        out.append((n, FEATS[n]))
        out.append((f"{n}*{n}", lambda x, _f=FEATS[n]: _f(x) * _f(x)))
    for i in range(len(FN)):
        for j in range(i + 1, len(FN)):
            a, b = FN[i], FN[j]
            out.append((f"{a}*{b}", lambda x, _a=FEATS[a], _b=FEATS[b]: _a(x) * _b(x)))
    for i in range(len(FN)):
        for j in range(len(FN)):
            if i == j:
                continue
            a, b = FN[i], FN[j]
            out.append((f"{a}//{b}", lambda x, _a=FEATS[a], _b=FEATS[b]: _div(_a(x), _b(x))))
    return out


DECLARED = declared()


def canon(mono):
    e = [0] * len(FN)
    for i in mono:
        e[i] += 1
    return tuple(e)


def mono_name(m):
    parts = []
    for i, k in enumerate(m):
        if k:
            parts.append(FN[i] if k == 1 else f"{FN[i]}^{k}")
    return "*".join(parts)


def mono_fn(m):
    def f(x):
        v = 1
        for i, k in enumerate(m):
            if k:
                v *= FEATS[FN[i]](x) ** k
        return v
    return f


def monomials_upto(d):
    out = []
    for deg in range(1, d + 1):
        seen = set()
        for combo in itertools.combinations_with_replacement(range(len(FN)), deg):
            c = canon(combo)
            if c not in seen:
                seen.add(c)
                out.append(c)
    return sorted(out, key=lambda m: (sum(m), mono_name(m)))


def basis(D):
    return [(mono_name(m), mono_fn(m)) for m in monomials_upto(D)] + DECLARED


def _fits(fn, examples, ops):
    for x, y in examples:
        ops += 1
        try:
            if fn(x) != y:
                return False, ops
        except Exception:
            return False, ops
    return True, ops


def _order(cands, key):
    return sorted(cands, key=lambda c: hashlib.sha256(f"{key}|{c[0]}".encode()).hexdigest())


def solve(cands, task, key, probe=False):
    ops = 0
    for name, fn in _order(cands, key):
        ok, ops = _fits(fn, task["visible"], ops)
        if not ok:
            continue
        ok, ops = _fits(fn, task["held"], ops)
        if not ok:
            continue
        if probe:
            ok = True
            for x, y in task["probes"]:
                ops += 1
                try:
                    bad = fn(x) != y
                except Exception:
                    bad = True
                ops += 1
                if bad:
                    ok = False
                    break
            if not ok:
                continue
        hid_ok, ops = _fits(fn, task["ood"], ops)
        return {"term": name, "solved_ood": bool(hid_ok), "ops": ops,
                "decoy": name != task["true"]}
    return {"term": None, "solved_ood": False, "ops": ops, "decoy": None}


def agg(rows):
    n = len(rows)
    return {"n": n,
            "solve": sum(1 for r in rows if r["solved_ood"]) / n if n else 0.0,
            "ops_total": sum(r["ops"] for r in rows),
            "decoy_accepted": sum(1 for r in rows if r["decoy"]),
            "null_accepted": sum(1 for r in rows if r["term"] is None),
            "same_dist_solve": sum(1 for r in rows if r["term"] is not None) / n if n else 0.0}


def main():
    pre_b = (HERE / "PRIM30_PREREGISTRATION.json").read_bytes()
    pre = json.loads(pre_b)
    res = json.loads((HERE / "PRIM30_RESULTS.json").read_text())
    rows = json.loads((HERE / "PRIM30_ROWS.json").read_text())["rows"]
    tasks = json.loads((HERE / "PRIM30_TASKS.json").read_text())
    if hashlib.sha256(pre_b).hexdigest() != res["prereg_sha256"]:
        return fail("prereg sha")
    if pre["status_line"] != STATUS or res["status_line"] != STATUS:
        return fail("status")
    if pre["study_id"] != STUDY or res["study_id"] != STUDY:
        return fail("study id")
    if pre.get("external_replications") != 0 or res.get("external_replications") != 0:
        return fail("external replication must be 0")
    mpath = pathlib.Path("/root/cain-studio-platform/cain/meta_evo_v10/prim30_shift_certification.py")
    if pre["code_hashes"]["cain/meta_evo_v10/prim30_shift_certification.py"] != \
            hashlib.sha256(mpath.read_bytes()).hexdigest():
        return fail("study source hash differs from frozen prereg")
    if pre["inference"]["A"]["D"] != 2 or pre["inference"]["B"]["D"] != 2:
        return fail("inferred degree not 2")

    D = {"A": 2, "B": 2}
    checked = 0
    total = 0
    bad = []
    for group, arms in rows.items():
        data = tasks["amb"] if group == "AMB" else tasks["ctl"]
        for arm, recs in arms.items():
            for r in recs:
                t = next(x for x in data if x["tag"] == r["tag"] and x["seed"] == r["seed"])
                fam = "A" if "range" in t["true"] else "B"
                key = f"{arm}|{group}|{t['tag']}|{t['seed']}"
                got = solve(basis(D[fam]), t, key, probe=(arm == "PROBE"))
                checked += 1
                total += got["ops"]
                for f in ("term", "solved_ood", "ops", "decoy"):
                    if got[f] != r[f]:
                        bad.append((group, arm, r["tag"], f, got[f], r[f]))
                        break
                if got["term"] is not None and got["term"] not in {n for n, _ in basis(D[fam])}:
                    bad.append((group, arm, r["tag"], "term-not-in-basis", got["term"], None))
    if bad:
        print("first mismatches:", bad[:8])
        return fail(f"{len(bad)} replayed rows disagree")

    # probe separation diagnostics: how many probes distinguish the decoy on each ambiguous task
    sep = []
    for t in tasks["amb"]:
        decoy = {"len*range": "len*max", "len*sum": "len*sum_sq"}[t["true"]]
        dfn = {"len*max": lambda x: FEATS["len"](x) * FEATS["max"](x),
               "len*sum_sq": lambda x: FEATS["len"](x) * FEATS["sum_sq"](x)}[decoy]
        sep.append(sum(1 for x, y in t["probes"] if dfn(x) != y))

    A = {g: {a: agg(rs) for a, rs in arms.items()} for g, arms in rows.items()}
    for g in A:
        for a in A[g]:
            st = res["results"][g][a]
            for k in ("n", "solve", "ops_total", "decoy_accepted", "null_accepted",
                      "same_dist_solve"):
                if abs(A[g][a][k] - st[k]) > 1e-12:
                    return fail(f"{g}/{a}/{k} aggregate mismatch")
    decoy_rows = [r for r in rows["AMB"]["STD"] if r["decoy"]]
    true_rows = [r for r in rows["AMB"]["STD"] if r["decoy"] is False]
    g1 = (A["AMB"]["STD"]["same_dist_solve"] >= 0.95 and A["AMB"]["STD"]["solve"] <= 0.70)
    g2 = (A["AMB"]["PROBE"]["solve"] >= 0.90
          and A["AMB"]["PROBE"]["same_dist_solve"] >= 0.95)
    g3 = (A["CTL"]["PROBE"]["solve"] >= A["CTL"]["STD"]["solve"] - 0.02
          and A["CTL"]["PROBE"]["ops_total"] <= 1.5 * A["CTL"]["STD"]["ops_total"])
    g4 = ((sum(1 for r in decoy_rows if not r["solved_ood"]) / max(1, len(decoy_rows)) >= 0.95)
          and (sum(1 for r in true_rows if r["solved_ood"]) / max(1, len(true_rows)) >= 0.95))
    flags = {"G1": bool(g1), "G2": bool(g2), "G3": bool(g3), "G4": bool(g4)}
    verdict = ("SHIFT_CERTIFICATION_GAP_CONFIRMED_AND_REPAIRED" if all(flags.values()) else
               "GAP_CONFIRMED_REPAIR_FAILED" if g1 else "NO_GAP_UNDER_CONSTRUCTION")
    if flags != res["flags"]:
        return fail(f"flags {flags} != {res['flags']}")
    if verdict != res["verdict"]:
        return fail(f"verdict {verdict} != {res['verdict']}")
    if res["ops_total"] != total + sum(v["ops"] for v in pre["inference"].values()):
        return fail("ops_total mismatch")
    attr = {"decoy_accepted": len(decoy_rows),
            "decoy_ood_fail": sum(1 for r in decoy_rows if not r["solved_ood"]),
            "true_accepted": len(true_rows),
            "true_ood_solve": sum(1 for r in true_rows if r["solved_ood"])}
    if attr != res["attribution"]:
        return fail(f"attribution {attr} != {res['attribution']}")

    print(f"replayed rows: {checked}")
    print(f"charged ops (rows + inference): {total} + "
          f"{sum(v['ops'] for v in pre['inference'].values())} = "
          f"{total + sum(v['ops'] for v in pre['inference'].values())}")
    print(f"AMB STD: same-dist {A['AMB']['STD']['same_dist_solve']:.3f} "
          f"OOD {A['AMB']['STD']['solve']:.3f} decoy {len(decoy_rows)}/{A['AMB']['STD']['n']}")
    print(f"AMB PROBE: same-dist {A['AMB']['PROBE']['same_dist_solve']:.3f} "
          f"OOD {A['AMB']['PROBE']['solve']:.3f} decoy {A['AMB']['PROBE']['decoy_accepted']}")
    print(f"CTL STD/PROBE ops: {A['CTL']['STD']['ops_total']} / "
          f"{A['CTL']['PROBE']['ops_total']} "
          f"({A['CTL']['PROBE']['ops_total']/A['CTL']['STD']['ops_total']:.2f}x)")
    print(f"probe separation per ambiguous task: min {min(sep)}, max {max(sep)}, "
          f"n_with_zero {sum(1 for s in sep if s == 0)}")
    print("flags", flags, "verdict", verdict)
    print("PRIM30 VERIFIED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
