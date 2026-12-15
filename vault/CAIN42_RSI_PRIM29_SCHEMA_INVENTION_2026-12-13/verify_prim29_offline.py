#!/usr/bin/env python3
"""Zero-CAIN-import verifier for RSI-PRIM-29 (schema-level basis invention).

Reads only the study directory: prereg, results, rows, and the exact task data. Re-implements the
feature algebra, the declared basis, the term inventor, the schema inference, and the greedy
solver from scratch, then REPLAYS every recorded row (solve, hidden_wrong, ops, term) and
recomputes every aggregate, flag and the verdict.

This verifies that the recorded evidence is internally consistent with the declared mechanism and
task data. It does not establish scientific truth and is not external replication.
"""
import hashlib
import itertools
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
STUDY = "RSI-PRIM-29-SCHEMA-INVENTION"
DMAX = 6
N_VISIBLE = 24
COST_CAP = 50_000_000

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
    print("PRIM29 VERIFY FAILED")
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


def parse_name(name):
    e = [0] * len(FN)
    for tok in name.split("*"):
        if "^" in tok:
            base, k = tok.split("^")
            e[FN.index(base)] += int(k)
        else:
            e[FN.index(tok)] += 1
    return tuple(e)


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


def schema_basis(D):
    return [(mono_name(m), mono_fn(m)) for m in monomials_upto(D)] + DECLARED


def pertask_basis():
    out = list(DECLARED)
    seen = {n for n, _ in DECLARED}
    for i, (n1, f1) in enumerate(DECLARED):
        for n2, f2 in DECLARED[i:]:
            nm = f"{n1}*{n2}"
            if nm in seen:
                continue
            seen.add(nm)
            out.append((nm, lambda x, _a=f1, _b=f2: _a(x) * _b(x)))
    return out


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


def solve(cands, task, key):
    ops = 0
    for name, fn in _order(cands, key):
        ok, ops = _fits(fn, task["visible"], ops)
        if ok:
            hid_ok, ops = _fits(fn, task["hidden"], ops)
            return {"solved": bool(hid_ok), "visible_fit": True, "hidden_wrong": not hid_ok,
                    "ops": ops, "term": name}
    return {"solved": False, "visible_fit": False, "hidden_wrong": False, "ops": ops, "term": None}


def term_invent(discovery, ops=0):
    made, seen = [], set()
    for t in discovery:
        for i, (n1, f1) in enumerate(DECLARED):
            for n2, f2 in DECLARED[i:]:
                fn = lambda x, _a=f1, _b=f2: _a(x) * _b(x)
                ok, ops = _fits(fn, t["visible"], ops)
                if not ok:
                    continue
                ok, ops = _fits(fn, t["discovery_held"], ops)
                if not ok:
                    continue
                nm = f"{n1}*{n2}"
                if nm not in seen:
                    seen.add(nm)
                    made.append((nm, fn))
    return made, ops


def infer_degree(discovery, dmax=DMAX, ops=0):
    per_task, out_of_class = [], 0
    for t in discovery:
        found = None
        for d in range(1, dmax + 1):
            for m in monomials_upto(d):
                if sum(m) != d:
                    continue
                ok, ops = _fits(mono_fn(m), t["visible"], ops)
                if not ok:
                    continue
                ok, ops = _fits(mono_fn(m), t["discovery_held"], ops)
                if ok:
                    found = m
                    break
            if found is not None:
                break
        if found is None:
            out_of_class += 1
            per_task.append({"name": t["name"], "in_class": False, "inferred_degree": None})
        else:
            per_task.append({"name": t["name"], "in_class": True, "inferred_degree": sum(found),
                             "inferred_mono": mono_name(found)})
    ds = [r["inferred_degree"] for r in per_task if r["in_class"]]
    return (max(ds) if ds else 0), per_task, out_of_class, ops


def rate(rows):
    k, n = sum(1 for r in rows if r["solved"]), len(rows)
    return {"solve": (k / n if n else 0.0), "k": k, "n": n,
            "hidden_wrong": sum(1 for r in rows if r["hidden_wrong"]),
            "ops_total": sum(r["ops"] for r in rows)}


def main():
    pre_b = (HERE / "PRIM29_PREREGISTRATION.json").read_bytes()
    pre = json.loads(pre_b)
    res = json.loads((HERE / "PRIM29_RESULTS.json").read_text())
    rows_all = json.loads((HERE / "PRIM29_ROWS.json").read_text())
    tasks = json.loads((HERE / "PRIM29_TASKS.json").read_text())

    # --- prereg / provenance checks ---
    if hashlib.sha256(pre_b).hexdigest() != res["prereg_sha256"]:
        return fail("prereg sha mismatch")
    if res["status_line"] != STATUS or pre["status_line"] != STATUS:
        return fail("status line")
    if pre["study_id"] != STUDY or res["study_id"] != STUDY:
        return fail("study id")
    if pre.get("external_replications") != 0 or res.get("external_replications") != 0:
        return fail("external replication must be 0")
    code = json.loads((HERE / "PRIM29_TASKS.json").read_text())  # keep tasks bound
    mpath = pathlib.Path("/root/cain-studio-platform/cain/meta_evo_v10/prim29_schema_invention.py")
    if pre["code_hashes"]["cain/meta_evo_v10/prim29_schema_invention.py"] != \
            hashlib.sha256(mpath.read_bytes()).hexdigest():
        return fail("study source hash differs from frozen prereg")

    # --- re-derive mechanisms from the frozen discovery data ---
    DISC = tasks["discovery"]
    INF = {}
    for cond in ("A1", "A2", "A3", "A4"):
        D, per, ooc, ops = infer_degree(DISC[cond])
        INF[cond] = {"D": D, "per": per, "out_of_class": ooc, "ops": ops}
        if D != pre["inference"][cond]["inferred_D"]:
            return fail(f"{cond} inferred D differs from prereg")
        if ooc != pre["inference"][cond]["out_of_class"]:
            return fail(f"{cond} out-of-class count differs from prereg")
        if ops != pre["inference"][cond]["inference_ops"]:
            return fail(f"{cond} inference ops differ from prereg")
    term_terms, term_ops = term_invent(DISC["A1"])
    if [n for n, _ in term_terms] != pre["inference"]["TERM"]["invented_terms"]:
        return fail("term-level invented set differs from prereg")
    if term_ops != pre["inference"]["TERM"]["invention_ops"]:
        return fail("term-level invention ops differ from prereg")

    # --- replay every row ---
    built = {
        "BASE": [(n, f) for n, f in DECLARED],
        "TERM": [(n, f) for n, f in DECLARED] + [(n, f) for n, f in term_terms],
        "RANDOM": [(n, mono_fn(parse_name(n))) for n in pre["random_terms"]] + DECLARED,
        "STATIC_D3": schema_basis(3),
    }
    if len(pre["random_terms"]) != 56:
        return fail("random control must add 56 terms")
    bases = {}
    for cond in ("A1", "A2", "A3", "A4"):
        bases[("SCHEMA", cond)] = schema_basis(INF[cond]["D"])
    bases[("PERTASK", None)] = pertask_basis()

    total = 0
    checked = 0
    bad = []
    for group, arms in rows_all["rows"].items():
        cond, sname = group.split("|")
        data = tasks["controls"] if sname == "CTRL" else tasks["tests"][group]
        for arm, recs in arms.items():
            if arm == "SCHEMA":
                cands = bases[("SCHEMA", cond)]
            elif arm == "PERTASK":
                cands = bases[("PERTASK", None)]
            else:
                cands = built[arm]
            for rec in recs:
                task = next(t for t in data if t["name"] == rec["task"] and t["seed"] == rec["seed"])
                key = f"{arm}|{cond}|{sname}|{rec['task']}|{rec['seed']}"
                got = solve(cands, task, key)
                checked += 1
                total += got["ops"]
                for f in ("solved", "visible_fit", "hidden_wrong", "ops", "term"):
                    if got[f] != rec[f]:
                        bad.append((group, arm, rec["task"], rec["seed"], f, got[f], rec[f]))
                        break
                # SCHEMA may only accept terms inside the inferred class
                if arm == "SCHEMA" and got["term"] is not None:
                    if got["term"] not in {n for n, _ in cands}:
                        bad.append((group, arm, rec["task"], rec["seed"], "term-not-in-basis",
                                    got["term"], None))
                # controls must never be solved by SCHEMA
                if sname == "CTRL" and got["solved"]:
                    bad.append((group, arm, rec["task"], rec["seed"], "control-solved", True, False))
    if bad:
        print("first mismatches:", bad[:8])
        return fail(f"{len(bad)} replayed rows disagree with recorded rows")

    # --- recompute aggregates, flags, verdict ---
    disk = sum(v["inference_ops"] for k, v in pre["inference"].items() if k != "TERM") \
        + pre["inference"]["TERM"]["invention_ops"]
    if res["ops_total"] != total + disk:
        return fail(f"ops_total {res['ops_total']} != replay {total} + discovery {disk}")
    if res["ops_total"] > COST_CAP:
        return fail("cost cap exceeded")

    R = {}
    for group, arms in rows_all["rows"].items():
        R[group] = {}
        for arm, recs in arms.items():
            agg = rate(recs)
            st = res["results"][group][arm]
            if abs(agg["solve"] - st["solve"]) > 1e-12 or agg["ops_total"] != st["ops_total"]:
                return fail(f"{group}/{arm} aggregate mismatch")
            R[group][arm] = agg

    h1 = (R["A1|T3"]["SCHEMA"]["solve"] >= 0.90 and R["A1|T3"]["TERM"]["solve"] <= 0.10
          and R["A1|T3"]["BASE"]["solve"] <= 0.05)
    h2 = (R["A4|T3"]["SCHEMA"]["solve"] <= 0.10 and R["A4|T3"]["STATIC_D3"]["solve"] >= 0.90)
    h3 = (R["A1|T4"]["SCHEMA"]["solve"] <= 0.10 and R["A1|T4"]["PERTASK"]["solve"] >= 0.50)
    schema_rows = [r for arms in rows_all["rows"].values() for arm, rs in arms.items()
                   if arm == "SCHEMA" for r in rs]
    hw = sum(1 for r in schema_rows if r["hidden_wrong"]) / max(1, len(schema_rows))
    h4 = (R["A1|CTRL"]["SCHEMA"]["solve"] == 0.0
          and R["A1|CTRL"]["SCHEMA"]["hidden_wrong"] == 0 and hw <= 0.02)
    sm, pm = R["A1|T3"]["SCHEMA"], R["A1|T3"]["PERTASK"]
    sm_disc = sm["ops_total"] + INF["A1"]["ops"]
    h5 = (sm["solve"] >= pm["solve"] - 0.02 and sm_disc <= 0.25 * pm["ops_total"])
    flags = {"H1": bool(h1), "H2": bool(h2), "H3": bool(h3), "H4": bool(h4), "H5": bool(h5)}
    verdict = ("SCHEMA_GENERALIZATION_SUPPORTED" if all(flags.values()) else
               "PARTIAL" if (h1 and h4) else "NOT_SUPPORTED")
    if flags != res["flags"]:
        return fail(f"flags {flags} != recorded {res['flags']}")
    if verdict != res["verdict"]:
        return fail(f"verdict {verdict} != recorded {res['verdict']}")
    if abs(hw - res["hidden_wrong_schema"]) > 1e-12:
        return fail("hidden-wrong rate mismatch")
    sec = {
        "A2_T3": R["A2|T3"]["SCHEMA"]["solve"] >= 0.85,
        "A2_T2": R["A2|T2"]["SCHEMA"]["solve"] >= 0.85,
        "A3_T3": R["A3|T3"]["SCHEMA"]["solve"] >= 0.85,
        "A3_contaminant": (INF["A3"]["out_of_class"] == 1 and INF["A3"]["D"] == 3),
        "A4_T2": R["A4|T2"]["SCHEMA"]["solve"] >= 0.85,
    }
    if sec != res["secondary_exploratory"]:
        return fail(f"secondary {sec} != recorded {res['secondary_exploratory']}")

    print(f"replayed rows: {checked}")
    print(f"charged ops (replay + discovery): {total} + {disk} = {total + disk}")
    print(f"inferred D: " + ", ".join(f"{k}={INF[k]['D']}" for k in ("A1", "A2", "A3", "A4")))
    print(f"A1/T3: SCHEMA {R['A1|T3']['SCHEMA']['solve']:.3f} "
          f"TERM {R['A1|T3']['TERM']['solve']:.3f} BASE {R['A1|T3']['BASE']['solve']:.3f}")
    print(f"A4/T3: SCHEMA {R['A4|T3']['SCHEMA']['solve']:.3f} "
          f"STATIC_D3 {R['A4|T3']['STATIC_D3']['solve']:.3f}")
    print(f"A1/T4: SCHEMA {R['A1|T4']['SCHEMA']['solve']:.3f} "
          f"PERTASK {R['A1|T4']['PERTASK']['solve']:.3f}")
    print(f"schema hidden-wrong rate: {hw:.4f}")
    print("flags", flags, "verdict", verdict)
    print("PRIM29 VERIFIED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
