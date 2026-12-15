#!/usr/bin/env python3
"""Independent verifier for RSI-COMPOSE-1."""
from __future__ import annotations
import hashlib, json, pathlib, statistics as st, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parent; REPO = HERE.parent
sys.path.insert(0, str(REPO))
from cain.meta_evo_v10 import compositional_synth as C  # noqa: E402
from cain.meta_evo_v10 import label_bound as L  # noqa: E402
from cain.meta_evo_v10 import multi_axis as M  # noqa: E402
from cain.meta_evo_v10 import multi_axis_v2 as M2  # noqa: E402
from cain.meta_evo_v10 import observability_limit as O  # noqa: E402
from cain.meta_evo_v10 import tiered_cover_v2 as T2  # noqa: E402

STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
POLS = ("BOUND7", "COMPOSE", "REFUSE", "COVER")
HYBRID = (1, 3, 9, 27, 65, 81, 243, 729, 2187)
FAILS = []; CHECKS = 0


def check(c, m):
    global CHECKS
    CHECKS += 1
    if not c:
        FAILS.append(m); print("FAIL:", m)


def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def cells():
    return [("LEN20_38", M.len_band(20, 38), "len"), ("MAG20_38", M.mag_band(20, 38), "mag"),
            ("LEN60_72", M.len_band(60, 72), "len"), ("MAG60_72", M.mag_band(60, 72), "mag")]


def main():
    res = json.loads((HERE / "COMPOSE1_RESULTS.json").read_text())
    pre = json.loads((HERE / "COMPOSE1_PREREGISTRATION.json").read_text())
    stats = json.loads((HERE / "COMPOSE1_STATS.json").read_text())
    rows = res["rows"]
    print("study", res["study_id"], "verdict", res["verdict"])
    check(res.get("status_line") == STATUS, "status")
    check(res["prereg_sha256"] == sha(HERE / "COMPOSE1_PREREGISTRATION.json"), "prereg")
    for p, w in pre.get("code_sha256", {}).items():
        check(sha(REPO / p) == w, f"code {p}")
    seeds = pre["test_seeds"]
    DECL = O.get_families(); AX = cells(); COMP = C.families()
    UNION_NAMES = [f.name for f in COMP if f.axis == "union"]
    INTER_NAMES = [f.name for f in COMP if f.axis == "inter"]
    FAMS = [("DECL", f.name, f, None) for f in DECL] + \
        [("AXIS", n, f, ax) for n, f, ax in AX] + [("COMP", f.name, f, None) for f in COMP]
    expected = len(seeds) * len(FAMS) * pre["sample"]["per_family_per_seed"]
    check(len(rows) == expected, f"rows {len(rows)} != {expected}")
    check(len(rows) == len({(r["seed"], r["family"], r["i"]) for r in rows}), "dupes")
    for r in rows:
        check(set(r["arms"]) == set(POLS), f"arms {r['seed']} {r['family']}")
        for a, v in r["arms"].items():
            check(v["abstained"] == (not v["identified"]), f"abst {r['seed']} {r['family']} {a}")
            check(v["false_commit"] == (v["identified"] and not v["correct"]), f"fc {r['seed']} {r['family']} {a}")

    fams_dom, dom, sets = L.candidate_sets(); pats = L.unique_patterns(sets)
    priorB = L.prior_weights(fams_dom, {"tail": 0.6, "band": 0.2, "coincident": 0.1, "head": 0.1})
    _, polB = L.dp(priorB, pats, R=4)
    lookup = {name: (f, ax) for _g, name, f, ax in FAMS}

    def replay(t, arm, ax):
        if arm == "BOUND7":
            return T2.evaluate_detect_synth(t, polB, pats, true_axis=ax, ladder_v=HYBRID,
                                            bracket=True, edge_test=True, R=4)
        if arm == "COMPOSE":
            return C.evaluate_compose(t, polB, pats, true_axis=ax, R=4)
        if arm == "REFUSE":
            return M2.evaluate(t, arm="REFUSE", ladder_v=HYBRID)
        return L.evaluate_dp(t, polB, pats, R=4)

    fail = 0
    for r in rows:
        fam, ax = lookup[r["family"]]; t = O.build_task(fam, r["seed"] * 100 + r["i"])
        for a in POLS:
            got = replay(t, a, ax); want = r["arms"][a]
            same = all(got.get(k) == want.get(k) for k in
                       ("identified", "correct", "false_commit", "abstained", "labels", "ops",
                        "status", "composition"))
            if not same:
                fail += 1
                if fail <= 5:
                    print("mismatch", r["seed"], r["family"], r["i"], a,
                          {k: (got.get(k), want.get(k)) for k in
                           ("identified", "correct", "false_commit", "abstained", "labels", "ops",
                            "status", "composition") if got.get(k) != want.get(k)})
    check(fail == 0, f"replay {fail}")

    DECL_NONEMPTY = [f.name for f in DECL if f.f > 0]; AXNAMES = [n for n, _f, _ax in AX]

    def rate(names, arm, field):
        R = [r for r in rows if r["family"] in names]
        return sum(1 for r in R if r["arms"][arm][field]) / max(len(R), 1)

    def lab(names, arm):
        R = [r for r in rows if r["family"] in names]
        return st.fmean(r["arms"][arm]["labels"] for r in R) if R else 0

    Rc = [r for r in rows if r["family"] in UNION_NAMES + INTER_NAMES]
    diag = sum(1 for r in Rc if r["arms"]["COMPOSE"].get("composition") ==
               ("union" if r["family"] in UNION_NAMES else "intersection")) / max(len(Rc), 1)
    H = {
        "H1": rate(UNION_NAMES, "COMPOSE", "correct") >= 0.90
              and rate(UNION_NAMES, "COMPOSE", "false_commit") <= 0.01
              and rate(UNION_NAMES, "BOUND7", "correct") <= 0.10,
        "H2": rate(INTER_NAMES, "COMPOSE", "correct") >= 0.50
              and rate(INTER_NAMES, "COMPOSE", "false_commit") <= 0.01
              and rate(INTER_NAMES, "BOUND7", "correct") <= 0.05,
        "H3": rate(DECL_NONEMPTY, "COMPOSE", "correct") >= 0.95
              and rate(DECL_NONEMPTY, "COMPOSE", "false_commit") <= 0.01,
        "H4": rate(AXNAMES, "COMPOSE", "correct") >= 0.90
              and rate(["HEAD_ONLY"], "COMPOSE", "correct") >= 0.99
              and rate(["HEAD_ONLY"], "COMPOSE", "false_commit") <= 0.01
              and rate(["COINCIDENT"], "COMPOSE", "false_commit") >= 0.99,
        "H5": diag >= 0.95,
        "H6": lab(UNION_NAMES, "COMPOSE") <= 60 and lab(INTER_NAMES, "COMPOSE") <= 80,
    }
    check(H == stats["flags"], "flags"); check(H == res["flags"], "res flags")
    verdict = ("COMPOSITION_SYNTH_SUPPORTED" if all(H[k] for k in ("H1", "H2", "H3", "H4", "H5"))
               else ("PARTIAL" if all(H[k] for k in ("H1", "H3", "H4")) else "NOT_SUPPORTED"))
    check(verdict == res["verdict"], "verdict")
    check(abs(diag - stats["diagnosis_accuracy"]) < 1e-9, "diagnosis")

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
            check(v.returncode == 0 and "Signature Verified Successfully" in (v.stdout + v.stderr), "sig")
        else:
            check(False, "manifest without signature")
    print("checks", CHECKS, "failures", len(FAILS))
    if FAILS:
        print("COMPOSE1 NOT VERIFIED")
        for f in FAILS[:20]: print(" -", f)
        return 1
    print("COMPOSE1 VERIFIED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
