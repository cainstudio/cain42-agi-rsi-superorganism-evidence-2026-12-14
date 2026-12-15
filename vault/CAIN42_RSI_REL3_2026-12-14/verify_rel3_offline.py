#!/usr/bin/env python3
"""Independent verifier for RSI-REL-3."""
from __future__ import annotations

import hashlib, json, pathlib, statistics as st, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(REPO))

from cain.meta_evo_v10 import compositional_synth as C  # noqa: E402
from cain.meta_evo_v10 import label_bound as L  # noqa: E402
from cain.meta_evo_v10 import multi_axis as M  # noqa: E402
from cain.meta_evo_v10 import multi_axis_v2 as M2  # noqa: E402
from cain.meta_evo_v10 import nonmonotone_synth as N  # noqa: E402
from cain.meta_evo_v10 import observability_limit as O  # noqa: E402
from cain.meta_evo_v10 import piecewise_synth as P  # noqa: E402
from cain.meta_evo_v10 import relational_synth as R1  # noqa: E402
from cain.meta_evo_v10 import tiered_cover_v2 as T2  # noqa: E402

STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
HYBRID = (1, 3, 9, 27, 65, 81, 243, 729, 2187)
POLS = ("PW", "PW_FIXED", "REL2", "COMPOSE", "BOUND7", "REFUSE")
PW_EXPECT = {
    "PW_RING_SUM": str(("len", 24, ("ring", (400, 1600)), ("sum", (40, 80)))),
    "PW_SUM_RING": str(("len", 32, ("sum", (40, 80)), ("ring", (1600, 6400)))),
    "PW_DIAG_SUM": str(("len", 32, ("diff", (8,)), ("sum", (96, 160)))),
    "PW_RATIO_SUM": str(("v", 48, ("ratio", (2, 4)), ("sum", (40, 80)))),
    "PW_XOR_RING": str(("v", 32, ("xor", (20, 20)), ("ring", (400, 1600)))),
}
FAILS = []
CHECKS = 0


def check(c, m):
    global CHECKS
    CHECKS += 1
    if not c:
        FAILS.append(m); print("FAIL:", m)


def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def cells():
    return [("LEN20_38", M.len_band(20, 38), "len"), ("MAG20_38", M.mag_band(20, 38), "mag"),
            ("LEN60_72", M.len_band(60, 72), "len"), ("MAG60_72", M.mag_band(60, 72), "mag")]


def same(a, b):
    keys = ("identified", "correct", "false_commit", "abstained", "labels", "ops", "status",
            "piecewise", "relation", "relation_params", "composition")
    return all(a.get(k) == b.get(k) for k in keys)


def main():
    res = json.loads((HERE / "REL3_RESULTS.json").read_text())
    pre = json.loads((HERE / "REL3_PREREGISTRATION.json").read_text())
    stats = json.loads((HERE / "REL3_STATS.json").read_text())
    rows = res["rows"]
    print("study", res["study_id"], "verdict", res["verdict"])
    check(res.get("status_line") == STATUS, "status")
    check(res["prereg_sha256"] == sha(HERE / "REL3_PREREGISTRATION.json"), "prereg")
    for p, w in pre.get("code_sha256", {}).items():
        check(sha(REPO / p) == w, f"code {p}")
    fams_dom, dom, sets = L.candidate_sets()
    pats = L.unique_patterns(sets)
    priorB = L.prior_weights(fams_dom, {"tail": 0.6, "band": 0.2, "coincident": 0.1, "head": 0.1})
    _, polB = L.dp(priorB, pats, R=4)
    PW = P.families(); NM = N.families()
    DECL = [f for f in O.get_families() if f.name != "COINCIDENT"]
    REL1 = [f for f in R1.families() if f.name not in ("COINCIDENT_WIDE", "OFF_CIRCLE")]
    AX = cells(); COMP = C.families(); WIDE = N.coincident_wide(); OFF = N.off_checker()
    FAMS = [("PW", f.name, f, None) for f in PW] + [("REL2", f.name, f, None) for f in NM] + \
        [("REL1", f.name, f, None) for f in REL1] + [("DECL", f.name, f, None) for f in DECL] + \
        [("AXIS", n, f, ax) for n, f, ax in AX] + [("COMP", f.name, f, None) for f in COMP] + \
        [("WIDE", WIDE.name, WIDE, None), ("OFF", OFF.name, OFF, None)]
    lookup = {name: (f, ax) for _g, name, f, ax in FAMS}
    expected = len(pre["test_seeds"]) * len(FAMS) * pre["sample"]["per_family_per_seed"]
    check(len(rows) == expected, f"rows {len(rows)} != {expected}")
    check(len(rows) == len({(r["seed"], r["family"], r["i"]) for r in rows}), "dupes")
    for r in rows:
        check(set(r["arms"]) == set(POLS), f"arms {r['seed']} {r['family']}")
        for a, v in r["arms"].items():
            check(v["abstained"] == (not v["identified"]), f"abst {r['seed']} {r['family']} {a}")
            check(v["false_commit"] == (v["identified"] and not v["correct"]),
                  f"fc {r['seed']} {r['family']} {a}")
    failures = 0
    for r in rows:
        fam, ax = lookup[r["family"]]
        t = O.build_task(fam, r["seed"] * 100 + r["i"])
        got = {
            "PW": P.evaluate_pw(t, polB, pats, true_axis=ax, R=4, active=True),
            "PW_FIXED": P.evaluate_pw(t, polB, pats, true_axis=ax, R=4, active=False),
            "REL2": N.evaluate_rel2(t, polB, pats, true_axis=ax, R=4, active=True),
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
                            "status", "piecewise", "relation", "relation_params", "composition")
                           if got[a].get(k) != r["arms"][a].get(k)})
    check(failures == 0, f"replay {failures}")

    PW_NAMES = [f.name for f in PW]
    REL2_NAMES = [f.name for f in NM]
    REL1_NAMES = [f.name for f in REL1]
    DECL_NAMES = [f.name for f in DECL]
    AX_NAMES = [n for n, _f, _ax in AX]
    COMP_NAMES = [f.name for f in COMP]

    def names(g):
        return {"PW": PW_NAMES, "REL2": REL2_NAMES, "REL1": REL1_NAMES, "DECL": DECL_NAMES,
                "AXIS": AX_NAMES, "COMP": COMP_NAMES, "HEAD": ["HEAD_ONLY"],
                "WIDE": ["COINCIDENT_WIDE"], "OFF": ["OFF_CHECKER"]}[g]

    def rate(g, arm, field):
        R_ = [r for r in rows if r["family"] in names(g)]
        return sum(1 for r in R_ if r["arms"][arm][field]) / max(len(R_), 1)

    def lab(g, arm):
        R_ = [r for r in rows if r["family"] in names(g)]
        return st.fmean(r["arms"][arm]["labels"] for r in R_) if R_ else 0.0

    def exact(g, arm):
        R_ = [r for r in rows if r["family"] in names(g)]
        ok = 0
        for r in R_:
            want = PW_EXPECT.get(r["family"])
            got = r["arms"][arm].get("piecewise")
            if want is not None and got is not None and got[0] == want:
                ok += 1
        return ok / max(len(R_), 1)

    check({"PW": {"PW": exact("PW", "PW"), "PW_FIXED": exact("PW", "PW_FIXED")}} == stats["exact"],
          "exact")
    for g in ("PW", "REL2", "REL1", "DECL", "AXIS", "COMP", "HEAD", "WIDE", "OFF"):
        for arm in POLS:
            got = {"solve": rate(g, arm, "correct"), "false": rate(g, arm, "false_commit"),
                   "abstain": rate(g, arm, "abstained"), "labels": lab(g, arm)}
            check(got == stats["groups"][g][arm], f"stats {g} {arm}")
    H = {
        "H1": rate("PW", "PW", "correct") >= 0.90 and rate("PW", "PW", "false_commit") <= 0.01
              and exact("PW", "PW") >= 0.95 and rate("PW", "REL2", "correct") <= 0.10,
        "H2": exact("PW", "PW") >= 0.95
              and rate("PW", "PW", "correct") >= rate("PW", "PW_FIXED", "correct") + 0.20,
        "H3": rate("REL2", "PW", "correct") >= 0.95 and rate("REL2", "PW", "false_commit") <= 0.01
              and rate("REL1", "PW", "correct") >= 0.95 and rate("REL1", "PW", "false_commit") <= 0.01
              and rate("DECL", "PW", "correct") >= 0.95 and rate("DECL", "PW", "false_commit") <= 0.01
              and rate("AXIS", "PW", "correct") >= 0.95 and rate("AXIS", "PW", "false_commit") <= 0.01
              and rate("COMP", "PW", "correct") >= 0.95 and rate("COMP", "PW", "false_commit") <= 0.01
              and rate("HEAD", "PW", "correct") >= 0.95 and rate("HEAD", "PW", "false_commit") <= 0.01,
        "H4": rate("WIDE", "PW", "false_commit") >= 0.99 and rate("WIDE", "PW", "correct") <= 0.01
              and rate("OFF", "PW", "abstained") >= 0.99 and rate("OFF", "PW", "false_commit") <= 0.01,
        "H5": lab("PW", "PW") <= 140 and lab("PW", "PW") <= lab("PW", "REL2") + 70,
        "H6": exact("PW", "PW") >= 0.95,
    }
    check(H == stats["flags"], "flags"); check(H == res["flags"], "res flags")
    verdict = ("PIECEWISE_SYNTH_SUPPORTED" if all(H.values())
               else ("PARTIAL" if (H["H1"] and H["H3"]) else "NOT_SUPPORTED"))
    check(verdict == res["verdict"], "verdict")
    check(sum(r["arms"][a]["ops"] for r in rows for a in POLS) == res["charged_ops_all_arms"], "ops")
    mp = HERE / "MERKLE_MANIFEST.json"
    if mp.exists():
        man = json.loads(mp.read_text())
        for e in man["files"]:
            check(sha(HERE / e["path"]) == e["sha256"], f"merkle {e['path']}")
            check((HERE / e["path"]).stat().st_size == e["bytes"], f"size {e['path']}")
        lv = [hashlib.sha256(b"\x00" + bytes.fromhex(e["sha256"])).digest() for e in man["files"]]
        while len(lv) > 1:
            lv = [hashlib.sha256(b"\x01" + lv[i] + lv[i + 1]).digest()
                  if i + 1 < len(lv) else lv[i] for i in range(0, len(lv), 2)]
        check(lv[0].hex() == man["merkle_root"], "merkle root")
        sig = HERE / "MERKLE_MANIFEST.json.sig"; pub = HERE / "SIGNING_PUBLIC_KEY.pem"
        if sig.exists() and pub.exists():
            v = subprocess.run(["openssl", "pkeyutl", "-verify", "-pubin", "-inkey", str(pub),
                                "-rawin", "-in", str(mp), "-sigfile", str(sig)],
                               capture_output=True, text=True)
            check(v.returncode == 0 and "Signature Verified Successfully" in (v.stdout + v.stderr),
                  "signature")
    print("checks", CHECKS, "failures", len(FAILS))
    if FAILS:
        print("REL3 NOT VERIFIED")
        for f in FAILS[:20]: print(" -", f)
        return 1
    print("REL3 VERIFIED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
