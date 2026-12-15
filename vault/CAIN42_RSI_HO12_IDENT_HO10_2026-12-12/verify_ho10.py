#!/usr/bin/env python3
"""Standalone verifier for RSI-HO-10. Zero CAIN imports; run with python3 -I.

Recomputes A degeneracy, functional-spread ratios, B dev/held/shift means,
dev->held Spearman, the k=12 selector, held and shift tier/regret, the
modality_diag effect, the 1111-vs-1110 paired contrast, and the false-positive
count from the raw rows.  Verifies RFC 3161 against the canonical payload.
"""
from __future__ import annotations

import hashlib
import json
import math
import pathlib
import statistics as st
import subprocess
import sys

PKG = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent
PRE = PKG / "RSI_HO10_PREREGISTRATION.json"
CAN = PKG / "RSI_HO10_PREREGISTRATION_CANONICAL.json"
RES = PKG / "RSI_HO10_RESULTS.json"
FAILS = []


def chk(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (f"  {detail}" if detail else ""))
    if not ok:
        FAILS.append(name)


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def ranks(xs):
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    r = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and abs(xs[order[j + 1]] - xs[order[i]]) <= 1e-12:
            j += 1
        v = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            r[order[k]] = v
        i = j + 1
    return r


def spearman(a, b):
    ra, rb = ranks(a), ranks(b)
    ma, mb = st.fmean(ra), st.fmean(rb)
    num = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    den = math.sqrt(sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb))
    return num / den if den else 0.0


def close(a, b, tol=1e-5):
    return abs(float(a) - float(b)) <= tol


def board(rows, key, seeds):
    out = {}
    for r in rows:
        out.setdefault(r["arm"], {})[r["seed"]] = r[key]
    return {a: st.fmean(v[s] for s in seeds) for a, v in out.items()}


def spread(means):
    vals = sorted(means.values())
    n = len(vals)
    q1 = vals[max(0, int(0.25 * (n - 1)))]
    q3 = vals[min(n - 1, int(0.75 * (n - 1)))]
    return {"min": vals[0], "max": vals[-1], "range": vals[-1] - vals[0],
            "std": st.stdev(vals), "iqr": q3 - q1}


def main():
    pre = json.loads(PRE.read_text())
    can = json.loads(CAN.read_text())
    res = json.loads(RES.read_text())
    dev, held = pre["seeds"]["dev"], pre["seeds"]["held"]
    v = subprocess.run(["openssl", "ts", "-verify", "-data", str(CAN),
                        "-in", str(PRE.with_suffix(".tsr")),
                        "-CAfile", "/etc/ssl/certs/ca-certificates.crt"],
                       capture_output=True, text=True)
    chk("RFC3161 verifies canonical payload", "Verification: OK" in v.stdout + v.stderr)
    chk("enriched = canonical + TSA metadata",
        {k: x for k, x in pre.items() if k not in ("rfc3161_verified", "rfc3161_tsa")} == can)
    chk("prereg sha matches results", res["prereg_sha256"] == sha(PRE))

    rows_a = res["raw_rows"]["A"]
    rows_bd = res["raw_rows"]["B_dev"]
    rows_bh = res["raw_rows"]["B_held_shift"]
    arms_a = sorted({r["arm"] for r in rows_a})
    arms_b = sorted({r["arm"] for r in rows_bd})

    # A modal share + conditional identity
    modal = {}
    for a in arms_a:
        c = {}
        for r in rows_a:
            if r["arm"] == a:
                k = tuple(sorted(r["levers"]))
                c[k] = c.get(k, 0) + 1
        modal[a] = max(c.items(), key=lambda kv: (kv[1], kv[0]))[0]
    groups = {}
    for a, k in modal.items():
        groups.setdefault(k, []).append(a)
    share = max(len(g) for g in groups.values()) / len(arms_a)
    byseed = {(r["arm"], r["seed"]): r for r in rows_a}
    pairs = agree = 0
    for i, a in enumerate(arms_a):
        for b in arms_a[i + 1:]:
            for s in dev:
                ra, rb = byseed[(a, s)], byseed[(b, s)]
                if tuple(sorted(ra["levers"])) != tuple(sorted(rb["levers"])):
                    continue
                pairs += 1
                va = [(t["task_id"], t["solved"], t["ops"]) for t in ra["per_task"]]
                vb = [(t["task_id"], t["solved"], t["ops"]) for t in rb["per_task"]]
                if va == vb:
                    agree += 1
    chk("A modal share", close(share, res["A"]["class_stats"]["largest_group_share"], 1e-9), f"{share:.4f}")
    chk("A conditional identity", agree == pairs, f"{agree}/{pairs}")

    md = board(rows_bd, "solve", dev)
    mh = board(rows_bh, "solve", held)
    ms = board(rows_bh, "shift_solve", held)
    for a in arms_b:
        chk(f"dev {a}", close(md[a], res["B"]["arm_means_dev"][a]))
        chk(f"held {a}", close(mh[a], res["B"]["arm_means_held"][a]))
        chk(f"shift {a}", close(ms[a], res["B"]["arm_means_shift"][a]))
    rho = spearman([md[a] for a in arms_b], [mh[a] for a in arms_b])
    chk("Spearman", close(rho, res["B"]["h3p"]["rho"], 2e-5), f"{rho:.6f}")

    k = pre["definitions"]["selector"].split("first ")[1].split(" dev")[0]
    k = int(k)
    ks = dev[:k]
    dev_k = {a: st.fmean(r["solve"] for r in rows_bd if r["arm"] == a and r["seed"] in ks) for a in arms_b}
    ops_k = {a: st.fmean(r["total_ops"] for r in rows_bd if r["arm"] == a and r["seed"] in ks) for a in arms_b}
    pick = sorted(arms_b, key=lambda a: (-dev_k[a], ops_k[a], a))[0]
    hb, sb = max(mh.values()), max(ms.values())
    hreg, sreg = hb - mh[pick], sb - ms[pick]
    htier = [a for a in arms_b if hb - mh[a] <= 0.05]
    stier = [a for a in arms_b if sb - ms[a] <= 0.05]
    chk("selector pick", pick == res["B"]["h6p"]["pick"], pick)
    chk("held regret", close(hreg, res["B"]["h6p"]["regret_vs_held_oracle"]))
    chk("shift regret", close(sreg, res["B"]["h7p"]["shift_regret"]))
    chk("held tier", htier == res["B"]["h6p"]["held_tier"])
    chk("shift tier", stier == res["B"]["h7p"]["shift_tier"])

    flags = pre["pool_B_flags"]
    pos = [a for a in arms_b if flags[a]["modality_diag"]]
    neg = [a for a in arms_b if not flags[a]["modality_diag"]]
    eff = st.fmean(mh[a] for a in pos) - st.fmean(mh[a] for a in neg)
    chk("modality_diag effect", close(eff, res["B"]["main_effects_held"]["modality_diag"]["effect"]),
        f"{eff:+.6f}")

    # H5 paired
    byarm = {}
    for r in rows_bh:
        byarm.setdefault(r["arm"], {})[r["seed"]] = r["solve"]
    d = [byarm["V8_1111"][s] - byarm["V8_1110"][s] for s in held]
    chk("H5 paired mean", close(st.fmean(d), res["B"]["h5p"]["paired_1111_minus_1110"]["mean"]),
        f"{st.fmean(d):+.6f}")

    # H2 functional spread
    empty = set(res["A"]["empty_mechanism_arms"])
    func = {a: res["A"]["arm_means"][a] for a in res["A"]["arm_means"] if a not in empty}
    sa, sb2 = spread(func), spread(md)
    chk("H2 std ratio", close(sb2["std"] / sa["std"], res["B"]["h2p_ratios"]["std"], 1e-3))
    chk("H2 IQR ratio", close(sb2["iqr"] / sa["iqr"], res["B"]["h2p_ratios"]["iqr"], 1e-3))

    fp = sum(r["false_positives"] for r in rows_a + rows_bd + rows_bh)
    chk("false-positive total", fp == res["false_positives_total"], str(fp))

    payload = {"schema": "cain42.rsi_ho10.verification.v1",
               "prereg_sha256": sha(PRE), "recomputed": {
                   "A_modal_share": round(share, 6),
                   "A_conditional_identity": round(agree / pairs, 6),
                   "spearman": round(rho, 6), "selector_pick": pick,
                   "held_regret": round(hreg, 6), "shift_regret": round(sreg, 6),
                   "held_tier": htier, "shift_tier": stier,
                   "modality_diag_effect": round(eff, 6),
                   "h2_std_ratio": round(sb2["std"] / sa["std"], 4),
                   "h2_iqr_ratio": round(sb2["iqr"] / sa["iqr"], 4),
                   "false_positives_total": fp},
               "integrity": "PASS" if not FAILS else "FAIL", "fails": FAILS}
    (PKG / "RSI_HO10_VERIFICATION.json").write_text(json.dumps(payload, indent=1) + "\n")
    print("INTEGRITY", payload["integrity"])
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
