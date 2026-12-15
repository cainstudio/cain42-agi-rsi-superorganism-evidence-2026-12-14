"""RESID-7: budgeted depth-3. Cap the failure-triggered search at a small multiple of the
static spend. The RESID-6 pilot showed the 5.27x average was failure waste on P2 traps,
not the cost of solving B-lineage tasks.

Arms:
  STATIC  = exact -> noise-robust (RESID-3 STATIC_NOISE).
  BUDGET3 = STATIC; on failure, depth-3 over P2 with a hard ops cap = MULT * static_ops.
  BEAM    = STATIC; on failure, generic beam composition over declared terms with the same cap.
"""
from __future__ import annotations

from cain.resid2.core import (DECLARED_BASIS, ComputeLedger, eval_alg_program,
                              eval_term_raw, multiply_terms, prog_of_term)
from cain.resid2.noise_residual import build_promoted_pools_ab
from cain.resid3.static_gap import build_stream, solve_exact, solve_noise

EFF_COST = 0.08
MULT = 1.2


def build_p2() -> list:
    seen = {}
    for i, t1 in enumerate(DECLARED_BASIS):
        for j in range(i, len(DECLARED_BASIS)):
            t = multiply_terms(t1, DECLARED_BASIS[j], round_id=2)
            seen.setdefault(t.factors, t)
    return list(seen.values())


def depth3_budget(view, p2, lg: ComputeLedger, budget: int, max_verify: int = 20000):
    vis = view.visible
    verified = 0
    for x0, y0 in vis:
        if y0 == 0:
            continue
        vals = [eval_term_raw(t, x0) for t in p2]
        lg.charge_eval(len(p2))
        if lg.ops > budget:
            return None
        by: dict[int, list[int]] = {}
        for i, v in enumerate(vals):
            if v:
                by.setdefault(v, []).append(i)
        for i, p in enumerate(vals):
            if lg.ops > budget:
                return None
            if p == 0 or y0 % p:
                continue
            q = y0 // p
            for j in by.get(q, ()):
                if j < i:
                    continue
                verified += 1
                if verified > max_verify:
                    return None
                prog = {"kind": "prod", "a": prog_of_term(p2[i]), "b": prog_of_term(p2[j])}
                ok = True
                for x, y in vis:
                    lg.charge_eval(2)
                    if eval_term_raw(p2[i], x) * eval_term_raw(p2[j], x) != y:
                        ok = False
                        break
                if ok:
                    return prog
            for ri, r in enumerate(vals):
                lg.charge_eval(1)
                if lg.ops > budget:
                    return None
                if r == 0 or q % r:
                    continue
                s = q // r
                for k in by.get(s, ()):
                    verified += 1
                    if verified > max_verify:
                        return None
                    prog = {"kind": "prod", "a": prog_of_term(p2[i]),
                            "b": {"kind": "prod", "a": prog_of_term(p2[ri]),
                                  "b": prog_of_term(p2[k])}}
                    ok = True
                    for x, y in vis:
                        lg.charge_eval(3)
                        if eval_alg_program(prog, x) != y:
                            ok = False
                            break
                    if ok:
                        return prog
    return None


def beam_budget(view, lg: ComputeLedger, budget: int, beam: int = 16,
                max_factors: int = 10, max_cand: int = 40000):
    vis = view.visible
    atoms = list(DECLARED_BASIS)
    frontier = list(atoms)
    seen = set()
    n = 0
    for _depth in range(1, max_factors + 1):
        scored = []
        for t in frontier:
            if t.factors in seen:
                continue
            seen.add(t.factors)
            n += 1
            lg.charge_eval(len(vis))
            if lg.ops > budget or n > max_cand:
                return None
            score = sum(1 for x, y in vis if eval_term_raw(t, x) == y)
            if score == len(vis):
                return {"kind": "term", "term": t}
            scored.append((score, t))
        scored.sort(key=lambda s: (-s[0], s[1].weight))
        frontier = [t for _, t in scored[:beam]]
        if not frontier:
            break
        nxt = []
        for t in frontier:
            for a in atoms:
                if n > max_cand:
                    return None
                nxt.append(multiply_terms(t, a, round_id=3))
        frontier = nxt
    return None


def run_seed(seed: int, arm: str, p2=None, mult: float = MULT):
    if p2 is None:
        p2 = build_p2()
    steps = build_stream(seed)
    pool, _ = build_promoted_pools_ab(seed + 11)
    pool = list(pool)
    rows = []
    for st in steps:
        task = st["task"]
        view = task.strip_hidden()
        lg = ComputeLedger()
        prog = solve_exact(view, pool, lg)
        if prog is None:
            prog = solve_noise(view, pool, lg)
        if prog is None and arm == "BUDGET3":
            prog = depth3_budget(view, p2, lg, int(mult * max(lg.ops, 1)))
        elif prog is None and arm == "BEAM":
            prog = beam_budget(view, lg, int(mult * max(lg.ops, 1)))
        ok = bool(prog is not None and all(eval_alg_program(prog, x) == y for x, y in task.hidden_eval))
        rows.append({"seed": seed, "phase": st["phase"], "family": task.family,
                     "solved": ok, "ops": lg.ops})
    n = len(rows)
    solve = sum(r["solved"] for r in rows) / n
    ops = sum(r["ops"] for r in rows) / n
    return {"seed": seed, "arm": arm, "n": n, "solve": solve, "ops": ops,
            "efficiency": solve - EFF_COST * (ops / 10000.0), "rows": rows}
