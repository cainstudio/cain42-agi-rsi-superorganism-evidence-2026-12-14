#!/usr/bin/env python3
"""Zero-CAIN-import verifier for RSI-COMP-4 (composition of an invented primitive).

Recomputes per-family arm means, the composed-vs-random sign test, fit cost, selected
pairs and flags/verdict from the 256 raw rows; checks the prereg SHA and no external claim.
"""
import hashlib
import json
import math
import pathlib
import statistics as st
import sys

HERE = pathlib.Path(__file__).resolve().parent
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
ARMS = ("engine_1x", "engine_8x", "composed", "oracle", "ablate", "ablate_pre", "random_comp")
FAMS = ("X", "Y")


def fail(m):
    print("FAIL:", m); print("COMP4 VERIFY FAILED"); raise SystemExit(1)


def sp(b, c):
    n = b + c
    return 1.0 if n == 0 else sum(math.comb(n, k) for k in range(b, n + 1)) / 2 ** n


def main():
    pre_b = (HERE / "COMP4_PREREGISTRATION.json").read_bytes()
    pre = json.loads(pre_b)
    res = json.loads((HERE / "COMP4_RESULTS.json").read_text())
    if hashlib.sha256(pre_b).hexdigest() != res["prereg_sha256"]:
        fail("prereg sha")
    if res["status_line"] != STATUS:
        fail("status")
    if res["external_replications"] != 0:
        fail("external claim")
    rows = res["raw_rows"]
    if len(rows) != 2 * 16 * 8:
        fail(f"rows {len(rows)}")

    stats = {}
    for fam in FAMS:
        sub = [r for r in rows if r["family"] == fam]
        if len(sub) != 128:
            fail(f"rows {fam}")
        stats[fam] = {a: st.fmean(1.0 if r[a] else 0.0 for r in sub) for a in ARMS}
        stats[fam]["fit_ops"] = st.fmean(r["fit_ops"] for r in sub)
        stats[fam]["engine_ops_8x"] = st.fmean(r["engine_ops_8x"] for r in sub)
        stats[fam]["selected_matches"] = st.fmean(1.0 if r["selected_matches"] else 0.0 for r in sub)
        stats[fam]["pairs"] = sorted({(r["fit_pre"], r["fit_recipe"]) for r in sub})
        for a in ARMS:
            if abs(stats[fam][a] - res["stats"][fam][a]) > 1e-4:
                fail(f"mean {fam}/{a}")

    def pair(fam):
        d = [int(r["composed"]) - int(r["random_comp"]) for r in rows if r["family"] == fam]
        b, c = sum(1 for x in d if x > 0), sum(1 for x in d if x < 0)
        return {"b": b, "c": c, "p_one_sided": sp(b, c)}
    pr = {f: pair(f) for f in FAMS}
    for f in FAMS:
        if pr[f] != res["contrasts"][f]["composed_vs_random"]:
            fail(f"pair {f}")

    H = {
        "H1": all(res["stats"][f]["engine_1x"] <= 0.05 and res["stats"][f]["engine_8x"] <= 0.05 for f in FAMS),
        "H2": all(res["stats"][f]["composed"] >= 0.90 for f in FAMS),
        "H3": all(stats[f]["selected_matches"] >= 0.90 for f in FAMS),
        "H4": all(res["stats"][f]["ablate"] <= 0.10 and res["stats"][f]["ablate_pre"] <= 0.10 for f in FAMS),
        "H5": all(pr[f]["p_one_sided"] < 0.05 for f in FAMS),
        "H6": len({tuple(sorted(stats[f]["pairs"])) for f in FAMS}) > 1,
        "H7": all(stats[f]["fit_ops"] + 20 <= 2.0 * stats[f]["engine_ops_8x"] for f in FAMS),
    }
    for k in H:
        if res["flags"][k] != H[k]:
            fail(f"flag {k}: {res['flags'][k]} vs {H[k]}")
    v = "INVENTED_COMPOSITION_SUPPORTED" if all(H[k] for k in ("H1", "H2", "H4", "H5", "H6")) else "NOT_SUPPORTED"
    if v != res["verdict"]:
        fail(f"verdict {res['verdict']} vs {v}")

    for f in FAMS:
        print(f"{f}: engine_1x {stats[f]['engine_1x']:.3f} engine_8x {stats[f]['engine_8x']:.3f} "
              f"composed {stats[f]['composed']:.3f} ablate {stats[f]['ablate']:.3f}/"
              f"{stats[f]['ablate_pre']:.3f} random {stats[f]['random_comp']:.4f} "
              f"fit_ops {stats[f]['fit_ops']:.1f} pairs {stats[f]['pairs']}")
        print(f"   composed vs random b={pr[f]['b']} c={pr[f]['c']} p={pr[f]['p_one_sided']:.3g}")
    print("flags", H, "verdict", v)
    print("COMP4 VERIFIED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
