#!/usr/bin/env python3
"""EXPLORATORY, NOT PREREGISTERED — boundary probe for RSI-PRIM-29.

The confirmatory study declares the grammar (monomials) and infers only the degree. This probe
asks what the same inference does when the true family is *outside* that grammar. It is not part
of the frozen hypotheses and is reported as exploratory only.

For each shifted family: 4 discovery tasks (24 visible + 16 held) and 8 held-out tasks. We record
whether any monomial of degree <=6 fits the discovery data (in-class), the inferred degree if so,
and the solve rate on held-out tasks under the class rule.

A clean refusal (0/4 in-class) means the mechanism does not manufacture a class where none exists.
A false accept (in-class on a shifted family, or held-out solves > 0) is a real defect and must be
reported as such.
"""
import json
import pathlib
import random
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, "/root/cain-studio-platform")
from cain.meta_evo_v10 import prim29_schema_invention as P  # noqa: E402

FAMILIES = {
    "affine_2m_plus_1": lambda x: 2 * (P.FEATS["len"](x) * P.FEATS["range"](x)) + 1,
    "sum_of_two_monomials": lambda x: (P.FEATS["sum"](x) * P.FEATS["len"](x)
                                       + P.FEATS["max"](x) * P.FEATS["range"](x)),
    "product_of_ratios": lambda x: (P.FEATS["sum"](x) // max(1, P.FEATS["len"](x))) *
                                   (P.FEATS["range"](x) // max(1, P.FEATS["sum_sq"](x) % 7 + 1)),
    "max_of_two_monomials": lambda x: max(P.FEATS["sum_sq"](x) * P.FEATS["len"](x),
                                          P.FEATS["max"](x) * P.FEATS["min"](x)),
}


def main():
    beacon = P.get_drand_beacon()
    bb = bytes.fromhex(beacon["randomness"])

    def seed(tag, i):
        import hashlib
        return int.from_bytes(hashlib.sha256(bb + f"|probe29|{tag}|{i}".encode()).digest()[:4],
                              "big") % 90000 + 38000

    out = {"schema": "cain42.rsi_prim29.shift_probe.v1", "label": "EXPLORATORY_NOT_PREREGISTERED",
           "status_line": P.STATUS, "beacon": beacon, "families": {}}
    for name, fn in FAMILIES.items():
        disc = []
        for i in range(4):
            t = P.build_plain(fn, seed(f"disc|{name}", i), f"probe|{name}|disc")
            t["discovery_held"] = t["hidden"]
            disc.append(t)
        D, per, ooc, ops = P.infer_degree(disc)
        holds = [P.build_plain(fn, seed(f"held|{name}", i), f"probe|{name}|held")
                 for i in range(8)]
        cands = P.schema_basis(D) if D > 0 else list(P.DECLARED)
        rs = [P.solve(cands, t, f"probe|{name}|{t['seed']}|{i}") for i, t in enumerate(holds)]
        out["families"][name] = {
            "inferred_D": D, "in_class_tasks": 4 - ooc, "out_of_class": ooc,
            "inference_ops": ops, "inferred": per,
            "held_solve": sum(1 for r in rs if r["solved"]) / len(rs),
            "held_hidden_wrong": sum(1 for r in rs if r["hidden_wrong"]),
            "examples": rs[:3],
        }
    (HERE / "PRIM29_SHIFT_PROBE.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    for k, v in out["families"].items():
        print(k, "D", v["inferred_D"], "in_class", v["in_class_tasks"], "/4",
              "held_solve", v["held_solve"], "hidden_wrong", v["held_hidden_wrong"])
    print("wrote PRIM29_SHIFT_PROBE.json")


if __name__ == "__main__":
    main()
