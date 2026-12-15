#!/usr/bin/env python3
"""Standalone verifier for RSI-HO-9. Zero CAIN imports; run with python3 -I.

Recomputes every reported endpoint directly from the raw per-seed rows:
A degeneracy (modal class share, conditional per-task identity), B dev/held
means, Spearman, the k=12 selector (including the ops tie-break), held tier and
regret, the modality_diag main effect, and the total false-positive count.
Also verifies the RFC 3161 timestamp and the preregistration hash.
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
PRE = PKG / "RSI_HO9_PREREGISTRATION.json"
CAN = PKG / "RSI_HO9_PREREGISTRATION_CANONICAL.json"
RES = PKG / "RSI_HO9_RESULTS.json"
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


def means(rows, seeds, arms):
    by = {}
    for r in rows:
        by.setdefault(r["arm"], {})[r["seed"]] = r["solve"]
    return {a: st.fmean(by[a][s] for s in seeds) for a in arms}


def close(a, b, tol=1e-5):
    return abs(float(a) - float(b)) <= tol


def main():
    pre = json.loads(PRE.read_text())
    can = json.loads(CAN.read_text())
    res = json.loads(RES.read_text())
    dev = pre["seeds"]["dev"]
    held = pre["seeds"]["held"]

    v = subprocess.run(["openssl", "ts", "-verify", "-data", str(CAN),
                        "-in", str(PRE.with_suffix(".tsr")),
                        "-CAfile", "/etc/ssl/certs/ca-certificates.crt"],
                       capture_output=True, text=True)
    chk("RFC3161 timestamp verifies the canonical payload",
        "Verification: OK" in v.stdout + v.stderr)
    stripped = {k: val for k, val in pre.items()
                if k not in ("rfc3161_verified", "rfc3161_tsa")}
    chk("enriched prereg = canonical + TSA metadata only", stripped == can)
    chk("prereg sha matches results", res["prereg_sha256"] == sha(PRE))

    rows_a = res["raw_rows"]["A"]
    rows_bd = res["raw_rows"]["B_dev"]
    rows_bh = res["raw_rows"]["B_held"]
    arms_a = sorted({r["arm"] for r in rows_a})
    arms_b = sorted({r["arm"] for r in rows_bd})

    # A: modal share + conditional identity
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
    chk("A modal share recomputes", close(share, res["A"]["class_stats"]["largest_group_share"], 1e-9),
        f"{share:.4f}")
    ma = means(rows_a, dev, arms_a)
    for a in arms_a:
        chk(f"A mean {a}", close(ma[a], res["A"]["arm_means"][a]))
    chk("A spread recomputes",
        close(max(ma.values()) - min(ma.values()), res["A"]["spread"]), f"{max(ma.values())-min(ma.values()):.6f}")
    add = PKG / "RSI_HO9_POSTHOC_ADDENDUM.json"
    reported_cond = None
    if add.exists():
        reported_cond = json.loads(add.read_text())["H1_conditional_identity"]["A"]["rate"]
    chk("A conditional identity recomputes",
        agree == pairs and (reported_cond is None or close(agree / pairs, reported_cond, 1e-9)),
        f"{agree}/{pairs}")

    # B boards
    md = means(rows_bd, dev, arms_b)
    mh = means(rows_bh, held, arms_b)
    for a in arms_b:
        chk(f"dev mean {a}", close(md[a], res["B"]["arm_means_dev"][a]))
        chk(f"held mean {a}", close(mh[a], res["B"]["arm_means_held"][a]))
    rho = spearman([md[a] for a in arms_b], [mh[a] for a in arms_b])
    chk("dev->held Spearman recomputes", close(rho, res["B"]["h3"]["rho"], 2e-5), f"{rho:.6f}")

    k = pre["selector_rule"]["k_dev_seeds"]
    ks = dev[:k]
    dev_k = {a: st.fmean(r["solve"] for r in rows_bd if r["arm"] == a and r["seed"] in ks) for a in arms_b}
    ops_k = {a: st.fmean(r["total_ops"] for r in rows_bd if r["arm"] == a and r["seed"] in ks) for a in arms_b}
    pick = sorted(arms_b, key=lambda a: (-dev_k[a], ops_k[a], a))[0]
    best = max(mh.values())
    regret = best - mh[pick]
    tier = [a for a in arms_b if best - mh[a] <= 0.05]
    chk("selector pick recomputes", pick == res["B"]["h6"]["pick"], pick)
    chk("selector regret recomputes", close(regret, res["B"]["h6"]["regret_vs_held_oracle"]))
    chk("selector held mean recomputes", close(mh[pick], res["B"]["h6"]["held_mean"]))

    # modality_diag main effect
    flags = pre["pool_B_flags"]
    pos = [a for a in arms_b if flags[a]["modality_diag"]]
    neg = [a for a in arms_b if not flags[a]["modality_diag"]]
    eff = st.fmean(mh[a] for a in pos) - st.fmean(mh[a] for a in neg)
    chk("modality_diag effect recomputes",
        close(eff, res["B"]["main_effects_held"]["modality_diag"]["effect"]), f"{eff:+.6f}")

    fp = sum(r["false_positives"] for r in rows_a + rows_bd + rows_bh)
    chk("false-positive total recomputes", fp == res["false_positives_total"], str(fp))

    payload = {"schema": "cain42.rsi_ho9.verification.v1",
               "prereg_sha256": sha(PRE), "recomputed": {
                   "A_modal_share": round(share, 6),
                   "A_conditional_identity": round(agree / pairs, 6),
                   "spearman": round(rho, 6), "selector_pick": pick,
                   "selector_regret": round(regret, 6), "selector_tier": tier,
                   "modality_diag_effect": round(eff, 6),
                   "false_positives_total": fp},
               "integrity": "PASS" if not FAILS else "FAIL", "fails": FAILS}
    (PKG / "RSI_HO9_VERIFICATION.json").write_text(json.dumps(payload, indent=1) + "\n")
    print("INTEGRITY", payload["integrity"])
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
