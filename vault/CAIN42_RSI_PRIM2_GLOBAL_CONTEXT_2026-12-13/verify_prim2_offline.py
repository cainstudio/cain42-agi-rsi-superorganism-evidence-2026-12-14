#!/usr/bin/env python3
"""Zero-CAIN-import verifier for RSI-PRIM-2 (global-context primitive invention)."""
import hashlib
import json
import math
import pathlib
import statistics as st
import sys

HERE = pathlib.Path(__file__).resolve().parent
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
FAMS = ("A_count_max", "B_count_min", "C_idx_sum_max")
ARMS = ("engine_1x", "engine_8x", "synth", "random", "ablate")


def fail(m):
    print("FAIL:", m); print("PRIM2 VERIFY FAILED"); raise SystemExit(1)


def sp(b, c):
    n = b + c
    return 1.0 if n == 0 else sum(math.comb(n, k) for k in range(b, n + 1)) / 2 ** n


def main():
    pre_b = (HERE / "PRIM2_PREREGISTRATION.json").read_bytes()
    pre = json.loads(pre_b)
    res = json.loads((HERE / "PRIM2_RESULTS.json").read_text())
    if hashlib.sha256(pre_b).hexdigest() != res["prereg_sha256"]:
        fail("prereg sha")
    if res["status_line"] != STATUS:
        fail("status")
    if res["external_replications"] != 0:
        fail("external claim")
    rows = res["raw_rows"]
    if len(rows) != 3 * 16 * 8:
        fail(f"rows {len(rows)}")
    stats = {}
    for fam in FAMS:
        sub = [r for r in rows if r["family"] == fam]
        if len(sub) != 128:
            fail(f"rows {fam}")
        stats[fam] = {a: st.fmean(1.0 if r[a] else 0.0 for r in sub) for a in ARMS}
        stats[fam]["fit_ops"] = st.fmean(r["fit_ops"] for r in sub)
        stats[fam]["engine_ops_8x"] = st.fmean(r["engine_ops_8x"] for r in sub)
        stats[fam]["keys"] = sorted({tuple(r["fit_key"]) for r in sub if r["fit_key"]})
        stats[fam]["novel"] = sum(r["novel_matches"] for r in sub)
        stats[fam]["match_true"] = st.fmean(1.0 if r["match_true"] else 0.0 for r in sub)
        for a in ARMS:
            if abs(stats[fam][a] - res["stats"][fam][a]) > 1e-4:
                fail(f"mean {fam}/{a}")

    def pair(fam):
        d = [int(r["synth"]) - int(r["random"]) for r in rows if r["family"] == fam]
        b, c = sum(1 for x in d if x > 0), sum(1 for x in d if x < 0)
        return {"b": b, "c": c, "p_one_sided": sp(b, c)}
    pr = {f: pair(f) for f in FAMS}
    for f in FAMS:
        if pr[f] != res["contrasts"][f]:
            fail(f"pair {f}")
    keysets = {tuple(stats[f]["keys"]) for f in FAMS}
    H = {
        "H1": all(stats[f]["engine_1x"] <= 0.05 and stats[f]["engine_8x"] <= 0.05 for f in FAMS),
        "H2": all(stats[f]["synth"] >= 0.90 for f in FAMS),
        "H3": all(stats[f]["novel"] == 0 for f in FAMS) and len(keysets) > 1,
        "H4": all(stats[f]["ablate"] <= 0.05 for f in FAMS) and all(pr[f]["p_one_sided"] < 0.05 for f in FAMS),
        "H5": len(keysets) > 1,
        "H6": all(stats[f]["fit_ops"] + 20 <= 2.0 * stats[f]["engine_ops_8x"] for f in FAMS),
    }
    for k in H:
        if res["flags"][k] != H[k]:
            fail(f"flag {k}: {res['flags'][k]} vs {H[k]}")
    v = "SECOND_PRIMITIVE_INVENTED" if all(H.values()) else "NOT_SUPPORTED"
    if v != res["verdict"]:
        fail(f"verdict {res['verdict']} vs {v}")
    for f in FAMS:
        print(f"{f}: engine {stats[f]['engine_1x']:.3f}/{stats[f]['engine_8x']:.3f} "
              f"synth {stats[f]['synth']:.3f} random {stats[f]['random']:.4f} "
              f"ablate {stats[f]['ablate']:.3f} key {stats[f]['keys']} "
              f"novel {stats[f]['novel']} fit {stats[f]['fit_ops']:.1f} vs {stats[f]['engine_ops_8x']:.1f}")
        print(f"   synth vs random b={pr[f]['b']} c={pr[f]['c']} p={pr[f]['p_one_sided']:.3g}")
    print("flags", H, "verdict", v)
    print("PRIM2 VERIFIED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
