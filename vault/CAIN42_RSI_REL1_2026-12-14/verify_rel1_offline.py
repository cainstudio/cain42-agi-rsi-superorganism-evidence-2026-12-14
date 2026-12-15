#!/usr/bin/env python3
"""Independent verifier for RSI-REL-1.

Replays all five arms on every task, recomputes every reported rate and every hypothesis flag, and
checks code hashes, row structure, compute accounting, and (after sealing) the Merkle root and
Ed25519 signature.  It does not trust the recorded statistics.
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import statistics as st
import subprocess
import sys


HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(REPO))

from cain.meta_evo_v10 import compositional_synth as C  # noqa: E402
from cain.meta_evo_v10 import label_bound as L  # noqa: E402
from cain.meta_evo_v10 import multi_axis as M  # noqa: E402
from cain.meta_evo_v10 import multi_axis_v2 as M2  # noqa: E402
from cain.meta_evo_v10 import observability_limit as O  # noqa: E402
from cain.meta_evo_v10 import relational_synth as R  # noqa: E402
from cain.meta_evo_v10 import tiered_cover_v2 as T2  # noqa: E402

STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
HYBRID = (1, 3, 9, 27, 65, 81, 243, 729, 2187)
POLS = ("REL", "REL_FIXED", "COMPOSE", "BOUND7", "REFUSE")
PRIMARY = ("DIFF_LINE_8", "DIFF_BAND_8_2", "SUM_BAND_40_80", "SUM_BAND_96_160",
           "SUM_GT_48", "PROD_GT_512", "RATIO_BAND_2_4")
SECONDARY = ("RATIO_GT_3",)
EXPECT = {
    "DIFF_LINE_8": ("diff_line", ["8"]),
    "DIFF_BAND_8_2": ("diff_band", ["8", "2"]),
    "SUM_BAND_40_80": ("sum_band", ["40", "80"]),
    "SUM_BAND_96_160": ("sum_band", ["96", "160"]),
    "SUM_GT_48": ("sum_gt", ["48"]),
    "PROD_GT_512": ("prod_gt", ["512"]),
    "RATIO_BAND_2_4": ("ratio_band", ["2", "4"]),
    "RATIO_GT_3": ("ratio_gt", ["3"]),
}
FAILS = []
CHECKS = 0


def check(c, m):
    global CHECKS
    CHECKS += 1
    if not c:
        FAILS.append(m)
        print("FAIL:", m)


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def cells():
    return [("LEN20_38", M.len_band(20, 38), "len"),
            ("MAG20_38", M.mag_band(20, 38), "mag"),
            ("LEN60_72", M.len_band(60, 72), "len"),
            ("MAG60_72", M.mag_band(60, 72), "mag")]


def same(a, b):
    keys = ("identified", "correct", "false_commit", "abstained", "labels", "ops", "status",
            "relation", "relation_params", "composition")
    return all(a.get(k) == b.get(k) for k in keys)


def main():
    res = json.loads((HERE / "REL1_RESULTS.json").read_text())
    pre = json.loads((HERE / "REL1_PREREGISTRATION.json").read_text())
    stats = json.loads((HERE / "REL1_STATS.json").read_text())
    rows = res["rows"]
    print("study", res["study_id"], "verdict", res["verdict"])
    check(res.get("status_line") == STATUS, "status line")
    check(res["prereg_sha256"] == sha(HERE / "REL1_PREREGISTRATION.json"), "prereg hash")
    for p, w in pre.get("code_sha256", {}).items():
        check(sha(REPO / p) == w, f"code hash {p}")

    fams_dom, dom, sets = L.candidate_sets()
    pats = L.unique_patterns(sets)
    priorB = L.prior_weights(fams_dom, {"tail": 0.6, "band": 0.2,
                                        "coincident": 0.1, "head": 0.1})
    _, polB = L.dp(priorB, pats, R=4)
    REL = R.families()
    DECL = [f for f in O.get_families() if f.name != "COINCIDENT"]
    AX = cells()
    COMP = C.families()
    FAMS = [("REL", f.name, f, None) for f in REL] + \
        [("DECL", f.name, f, None) for f in DECL] + \
        [("AXIS", n, f, ax) for n, f, ax in AX] + \
        [("COMP", f.name, f, None) for f in COMP]
    lookup = {name: (f, ax) for _g, name, f, ax in FAMS}
    expected = len(pre["test_seeds"]) * len(FAMS) * pre["sample"]["per_family_per_seed"]
    check(len(rows) == expected, f"row count {len(rows)} != {expected}")
    check(len(rows) == len({(r["seed"], r["family"], r["i"]) for r in rows}), "duplicate rows")
    check(set(r["family"] for r in rows) == set(lookup), "family coverage")

    for r in rows:
        check(set(r["arms"]) == set(POLS), f"arms {r['seed']} {r['family']}")
        for a, v in r["arms"].items():
            check(v["abstained"] == (not v["identified"]), f"abstain {r['seed']} {r['family']} {a}")
            check(v["false_commit"] == (v["identified"] and not v["correct"]),
                  f"false commit {r['seed']} {r['family']} {a}")

    failures = 0
    for r in rows:
        fam, ax = lookup[r["family"]]
        t = O.build_task(fam, r["seed"] * 100 + r["i"])
        got = {
            "REL": R.evaluate_rel(t, polB, pats, true_axis=ax, R=4, active=True),
            "REL_FIXED": R.evaluate_rel(t, polB, pats, true_axis=ax, R=4, active=False),
            "COMPOSE": C.evaluate_compose(t, polB, pats, true_axis=ax, R=4),
            "BOUND7": T2.evaluate_detect_synth(t, polB, pats, true_axis=ax, ladder_v=HYBRID,
                                               bracket=True, edge_test=True, R=4),
            "REFUSE": M2.evaluate(t, arm="REFUSE", ladder_v=HYBRID),
        }
        for a in POLS:
            if not same(got[a], r["arms"][a]):
                failures += 1
                if failures <= 5:
                    print("mismatch", r["seed"], r["family"], r["i"], a,
                          {k: (got[a].get(k), r["arms"][a].get(k)) for k in
                           ("identified", "correct", "false_commit", "abstained", "labels", "ops",
                            "status", "relation", "relation_params", "composition")
                           if got[a].get(k) != r["arms"][a].get(k)})
    check(failures == 0, f"replay mismatches {failures}")

    DECL_NAMES = [f.name for f in DECL]
    AX_NAMES = [n for n, _f, _ax in AX]
    COMP_NAMES = [f.name for f in COMP]

    def names(group):
        return {"PRIMARY": list(PRIMARY), "SECONDARY": list(SECONDARY),
                "DECL": DECL_NAMES, "AXIS": AX_NAMES, "COMP": COMP_NAMES,
                "HEAD": ["HEAD_ONLY"], "WIDE": ["COINCIDENT_WIDE"],
                "OFF": ["OFF_CIRCLE"]}[group]

    def rate(group, arm, field):
        R_ = [r for r in rows if r["family"] in names(group)]
        return sum(1 for r in R_ if r["arms"][arm][field]) / max(len(R_), 1)

    def lab(group, arm):
        R_ = [r for r in rows if r["family"] in names(group)]
        return st.fmean(r["arms"][arm]["labels"] for r in R_) if R_ else 0.0

    def exact(group, arm="REL"):
        R_ = [r for r in rows if r["family"] in names(group)]
        ok = 0
        for r in R_:
            want = EXPECT.get(r["family"])
            if want is not None and (r["arms"][arm].get("relation"),
                                     r["arms"][arm].get("relation_params")) == (want[0], want[1]):
                ok += 1
        return ok / max(len(R_), 1)

    recomputed = {"PRIMARY": exact("PRIMARY"), "SECONDARY": exact("SECONDARY"),
                  "PRIMARY_FIXED": exact("PRIMARY", "REL_FIXED")}
    check(recomputed == stats["diagnosis"], "diagnosis")
    for g in ("PRIMARY", "SECONDARY", "DECL", "AXIS", "COMP", "WIDE", "OFF"):
        for arm in POLS:
            want = stats["groups"][g][arm]
            got = {"solve": rate(g, arm, "correct"), "false": rate(g, arm, "false_commit"),
                   "abstain": rate(g, arm, "abstained"), "labels": lab(g, arm)}
            check(got == want, f"stats {g} {arm}")

    H = {
        "H1": rate("PRIMARY", "REL", "correct") >= 0.90
              and rate("PRIMARY", "REL", "false_commit") <= 0.01
              and rate("PRIMARY", "COMPOSE", "correct") <= 0.10
              and rate("PRIMARY", "BOUND7", "correct") <= 0.10,
        "H2": exact("PRIMARY") >= 0.95
              and rate("PRIMARY", "REL_FIXED", "correct") <= 0.20
              and rate("PRIMARY", "REL", "correct") >= rate("PRIMARY", "REL_FIXED", "correct") + 0.30,
        "H3": rate("DECL", "REL", "correct") >= 0.95
              and rate("DECL", "REL", "false_commit") <= 0.01
              and rate("AXIS", "REL", "correct") >= 0.95
              and rate("AXIS", "REL", "false_commit") <= 0.01
              and rate("COMP", "REL", "correct") >= 0.95
              and rate("COMP", "REL", "false_commit") <= 0.01
              and rate("HEAD", "REL", "correct") >= 0.99
              and rate("HEAD", "REL", "false_commit") <= 0.01,
        "H4": rate("WIDE", "REL", "false_commit") >= 0.99
              and rate("WIDE", "REL", "correct") <= 0.01
              and rate("OFF", "REL", "false_commit") <= 0.05,
        "H5": lab("PRIMARY", "REL") <= 70
              and lab("PRIMARY", "REL") <= lab("PRIMARY", "COMPOSE") + 40,
        "H6": rate("SECONDARY", "REL", "correct") >= 0.90 and exact("SECONDARY") >= 0.95,
    }
    check(H == stats["flags"], "flags")
    check(H == res["flags"], "result flags")
    verdict = ("RELATIONAL_SYNTH_SUPPORTED" if all(H[k] for k in ("H1", "H2", "H3", "H4", "H5"))
               else ("PARTIAL" if (H["H1"] and H["H3"]) else "NOT_SUPPORTED"))
    check(verdict == res["verdict"], "verdict")
    charged = sum(r["arms"][a]["ops"] for r in rows for a in POLS)
    check(charged == res["charged_ops_all_arms"], "charged ops")

    mp = HERE / "MERKLE_MANIFEST.json"
    if mp.exists():
        man = json.loads(mp.read_text())
        for e in man["files"]:
            check(sha(HERE / e["path"]) == e["sha256"], f"merkle file {e['path']}")
            check((HERE / e["path"]).stat().st_size == e["bytes"], f"merkle size {e['path']}")
        lv = [hashlib.sha256(b"\x00" + bytes.fromhex(e["sha256"])).digest() for e in man["files"]]
        while len(lv) > 1:
            lv = [hashlib.sha256(b"\x01" + lv[i] + lv[i + 1]).digest()
                  if i + 1 < len(lv) else lv[i] for i in range(0, len(lv), 2)]
        check(lv[0].hex() == man["merkle_root"], "merkle root")
        sig = HERE / "MERKLE_MANIFEST.json.sig"
        pub = HERE / "SIGNING_PUBLIC_KEY.pem"
        if sig.exists() and pub.exists():
            v = subprocess.run(["openssl", "pkeyutl", "-verify", "-pubin", "-inkey", str(pub),
                                "-rawin", "-in", str(mp), "-sigfile", str(sig)],
                               capture_output=True, text=True)
            check(v.returncode == 0 and "Signature Verified Successfully" in (v.stdout + v.stderr),
                  "signature")
        else:
            check(False, "manifest without signature")
    print("checks", CHECKS, "failures", len(FAILS))
    if FAILS:
        print("REL1 NOT VERIFIED")
        for f in FAILS[:20]:
            print(" -", f)
        return 1
    print("REL1 VERIFIED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
