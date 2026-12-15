#!/usr/bin/env python3
"""Independent offline verifier for RSI-POL-1 (attempt 2).

Recomputes row invariants, per-family and weighted metrics, H flags; independently checks
`correct` from the committed program's hidden behaviour; validates the coincident/head-only
constructions; deterministically replays all 37,632 arm-task evaluations; and checks the Merkle
manifest and signature when present.

Internal consistency and replay determinism are not external replication or scientific truth.
"""
from __future__ import annotations

import hashlib
import json
import math
import pathlib
import statistics as st
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(REPO))

from cain.meta_evo_v10 import observability_limit as O  # noqa: E402
from cain.meta_evo_v10 import probe_policy as P  # noqa: E402
from cain.meta_evo_v10 import query_or_invent as D  # noqa: E402
from cain.meta_evo_v10 import separating_certificate as S  # noqa: E402

STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
FAILS = []
CHECKS = 0


def check(cond, msg):
    global CHECKS
    CHECKS += 1
    if not cond:
        FAILS.append(msg)
        print("FAIL:", msg)


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def summarise(rows, fam):
    R = [r for r in rows if r["family"] == fam]
    out = {"n": len(R)}
    for pol in P.POLICIES:
        det = sum(1 for r in R if r["arms"][pol]["detected"])
        fc = sum(1 for r in R if r["arms"][pol]["false_commit"])
        cor = sum(1 for r in R if r["arms"][pol]["correct"])
        out[pol] = {
            "detect_rate": det / max(len(R), 1),
            "false_rate": fc / max(len(R), 1),
            "solve": cor / max(len(R), 1),
            "labels": st.fmean(r["arms"][pol]["labels"] for r in R) if R else 0.0,
            "ops": st.fmean(r["arms"][pol]["ops"] for r in R) if R else 0.0,
        }
    return out


def combine(per_fam, div_weights, cost_weights, groups):
    out = {}
    for pol in P.POLICIES:
        det = sum(w * st.fmean(per_fam[f][pol]["detect_rate"] for f in groups[g])
                  for g, w in div_weights.items())
        false = sum(w * st.fmean(per_fam[f][pol]["false_rate"] for f in groups[g])
                    for g, w in div_weights.items())
        labels = sum(w * st.fmean(per_fam[f][pol]["labels"] for f in groups[g])
                     for g, w in cost_weights.items())
        ops = sum(w * st.fmean(per_fam[f][pol]["ops"] for f in groups[g])
                  for g, w in cost_weights.items())
        out[pol] = {"detection": det, "false": false, "labels": labels, "ops": ops,
                    "detection_per_label": det / labels if labels > 0 else 0.0}
    return out


def main():
    res = json.loads((HERE / "POL1_RESULTS.json").read_text())
    pre = json.loads((HERE / "POL1_PREREGISTRATION.json").read_text())
    stats = json.loads((HERE / "POL1_STATS.json").read_text())
    rows = res["rows"]
    fams = O.get_families()
    by_name = {f.name: f for f in fams}
    TAIL = [f.name for f in fams if f.axis in ("len", "mag") and f.f > 0]
    BAND = [f.name for f in fams if f.axis == "band"]
    GROUPS = {"tail": TAIL, "band": BAND, "coincident": ["COINCIDENT"], "head": ["HEAD_ONLY"]}
    W_DEV = {"tail": 0.5, "band": 0.3, "coincident": 0.1, "head": 0.1}
    W_A = {"tail": 0.3, "band": 0.3, "coincident": 0.2, "head": 0.2}
    W_B = {"tail": 0.6, "band": 0.2, "coincident": 0.1, "head": 0.1}
    DIV_DEV = {"tail": 0.5, "band": 0.5}
    DIV_A = {"tail": 0.5, "band": 0.5}
    DIV_B = {"tail": 0.75, "band": 0.25}

    print("study", res["study_id"], "attempt", pre.get("attempt"))
    check(res.get("status_line") == STATUS, "status line changed")
    check(pre.get("attempt") == 2, "attempt is not 2")
    check("ATTEMPT1_INVALID" in pre.get("invalidated_attempt", ""), "invalid attempt not recorded")
    check((HERE / "ATTEMPT1_INVALID" / "WHY_INVALID.md").exists(), "invalid attempt not preserved")
    check(res["prereg_sha256"] == sha(HERE / "POL1_PREREGISTRATION.json"), "prereg sha mismatch")
    for path, want in pre.get("code_sha256", {}).items():
        check(sha(REPO / path) == want, f"code hash mismatch: {path}")

    seeds = pre["test_seeds"]
    check(len(seeds) == pre["sample"]["n_test_seeds"], "seed count mismatch")
    check(len(set(seeds)) == len(seeds), "duplicate seeds")
    check(not (set(seeds) & set(pre["sample"]["dev_seeds"])), "dev/test overlap")
    expected = len(seeds) * len(fams) * pre["sample"]["tasks_per_family_per_seed"]
    check(len(rows) == expected, f"row count {len(rows)} != {expected}")

    seen = set()
    for r in rows:
        key = (r["seed"], r["family"], r["i"])
        check(key not in seen, f"duplicate row {key}")
        seen.add(key)
        check(r["family"] in by_name, f"unknown family {r['family']}")
        check(set(r["arms"]) == set(P.POLICIES), f"arm set mismatch {key}")
        for lab, a in r["arms"].items():
            check(isinstance(a["labels"], int) and a["labels"] >= 0, f"bad labels {key} {lab}")
            check(isinstance(a["ops"], int) and a["ops"] >= 0, f"bad ops {key} {lab}")
            check(a["abstained"] == (not a["identified"]), f"abstained invariant {key} {lab}")
            check(a["false_commit"] == (a["identified"] and not a["correct"]),
                  f"false_commit invariant {key} {lab}")
            if a["correct"]:
                check(a["identified"] and a["committed"] is not None,
                      f"correct without commitment {key} {lab}")
            if lab == "BASE":
                check(a["labels"] == 0 and not a["detected"], f"BASE gate leak {key}")

    # recompute per-family and weighted metrics
    per_fam = {f.name: summarise(rows, f.name) for f in fams}
    for f in fams:
        got = res["per_family"][f.name]
        for pol in P.POLICIES:
            check(abs(got[pol]["detect_rate"] - per_fam[f.name][pol]["detect_rate"]) < 1e-6,
                  f"detect {f.name} {pol}")
            check(abs(got[pol]["labels"] - per_fam[f.name][pol]["labels"]) < 1e-3,
                  f"labels {f.name} {pol}")

    test_A = combine(per_fam, DIV_A, W_A, GROUPS)
    test_B = combine(per_fam, DIV_B, W_B, GROUPS)
    for name, got in (("test_A", test_A), ("test_B", test_B)):
        for pol in P.POLICIES:
            for field in ("detection", "false", "labels", "ops"):
                tol = 1e-3 if field == "labels" else (0.05 if field == "ops" else 1e-6)
                check(abs(got[pol][field] - stats[name][pol][field]) < tol,
                      f"{name} {pol} {field}")

    # H flags
    best_fixed = pre["selected_fixed"]
    seqs = ("SEQ4T25", "SEQ8T25", "SEQ16T25")
    best_seq = max(seqs, key=lambda p: (test_A[p]["detection_per_label"], test_A[p]["detection"]))
    bf, sq = test_A[best_fixed], test_A[best_seq]
    score_spread = {}
    for s in seeds:
        ss = [r["alignment_score"] for r in rows if r["seed"] == s]
        score_spread[str(s)] = max(ss) - min(ss) if ss else 0.0
    adapt_tail = st.fmean(per_fam[f]["ADAPT_RIVAL"]["detect_rate"] for f in TAIL)
    adapt_band = st.fmean(per_fam[f]["ADAPT_RIVAL"]["detect_rate"] for f in BAND)
    H = {
        "H1": (all(v <= 1e-9 for v in score_spread.values())
               and adapt_tail >= 0.95 and adapt_band <= 0.10),
        "H2": (pre["dev_metrics"][best_fixed]["detection"] >= 0.90 and bf["detection"] >= 0.85),
        "H3": ((test_A["ORACLE_POLICY"]["detection"] - bf["detection"] <= 0.10)
               and (bf["labels"] <= 1.5 * test_A["ORACLE_POLICY"]["labels"] + 1e-9)),
        "H4": (sq["detection"] >= bf["detection"] - 0.05
               and sq["labels"] <= bf["labels"] - 1.0),
        "H5": (all(per_fam["COINCIDENT"][p]["detect_rate"] == 0.0
                   and per_fam["COINCIDENT"][p]["false_rate"] == 1.0 for p in P.POLICIES)
               and all(per_fam["HEAD_ONLY"][p]["detect_rate"] == 0.0
                       and per_fam["HEAD_ONLY"][p]["false_rate"] == 0.0
                       and per_fam["HEAD_ONLY"][p]["solve"] == 1.0 for p in P.POLICIES)),
    }
    check(H == stats["flags"], "independent flags differ from reported flags")
    check(H == res["flags"], "independent flags differ from results flags")
    expected_verdict = ("LABEL_DEPENDENT_ADAPTIVITY_SUPPORTED" if H["H4"] and H["H5"] else
                        "UNIDENTIFIABILITY_CONFIRMED" if H["H1"] and H["H2"] and H["H3"] and H["H5"] and not H["H4"]
                        else "PARTIAL")
    check(expected_verdict == res["verdict"], "verdict mismatch")

    # independent truth semantics
    table = {n: f for n, f in S.UNION}
    for r in rows:
        t = P.build_task(by_name[r["family"]], r["seed"] * 100 + r["i"])
        for lab, a in r["arms"].items():
            if a["committed"] is None:
                continue
            f = table.get(a["committed"])
            check(f is not None, f"unknown committed {a['committed']}")
            if f is not None:
                truth = all(D.safe(f, x) == y for x, y in t["hidden"])
                check(truth == a["correct"],
                      f"hidden truth mismatch {r['seed']} {r['family']} {r['i']} {lab}")

    # boundary constructions
    for r in [x for x in rows if x["family"] == "COINCIDENT"][:20]:
        t = P.build_task(by_name["COINCIDENT"], r["seed"] * 100 + r["i"])
        obs = O.domain_set() | {tuple(x) for x, _ in t["visible"]} | \
            {tuple(x) for x in t["pool"]} | {tuple(x) for x in t["check"]}
        check(all(t["fn"](x) == sum(x) for x in obs), f"coincident observable {r['seed']}")
        check(any(t["fn"](x) != sum(x) for x, _ in t["hidden"]), f"coincident hidden {r['seed']}")
    for r in [x for x in rows if x["family"] == "HEAD_ONLY"][:20]:
        t = P.build_task(by_name["HEAD_ONLY"], r["seed"] * 100 + r["i"])
        check(all(t["fn"](x) == sum(x) for x, _ in t["hidden"]), "head-only diverges")

    # deterministic replay
    replay_fail = 0
    for r in rows:
        t = P.build_task(by_name[r["family"]], r["seed"] * 100 + r["i"])
        base = O.identify(t)
        for lab in P.POLICIES:
            got = P.evaluate(t, lab, r["seed"], base)
            want = r["arms"][lab]
            same = all(got[k] == want[k] for k in
                       ("identified", "correct", "false_commit", "abstained", "detected",
                        "labels", "ops", "probes_used", "probes_planned", "committed"))
            if not same:
                replay_fail += 1
                if replay_fail <= 5:
                    print("replay mismatch", r["seed"], r["family"], r["i"], lab,
                          {k: (got[k], want[k]) for k in
                           ("identified", "correct", "false_commit", "abstained", "detected",
                            "labels", "ops", "probes_used", "probes_planned", "committed")
                           if got[k] != want[k]})
    check(replay_fail == 0, f"replay mismatches: {replay_fail}")

    src = (REPO / "cain/meta_evo_v10/probe_policy.py").read_text()
    check(src.count('task["hidden"]') == 1, "unexpected hidden reads")

    # integrity if sealed
    mp = HERE / "MERKLE_MANIFEST.json"
    if mp.exists():
        man = json.loads(mp.read_text())
        for e in man["files"]:
            check(sha(HERE / e["path"]) == e["sha256"], f"merkle file hash {e['path']}")
            check((HERE / e["path"]).stat().st_size == e["bytes"], f"merkle size {e['path']}")
        lv = [hashlib.sha256(b"\x00" + bytes.fromhex(e["sha256"])).digest() for e in man["files"]]
        while len(lv) > 1:
            lv = [hashlib.sha256(b"\x01" + lv[i] + lv[i + 1]).digest()
                  if i + 1 < len(lv) else lv[i] for i in range(0, len(lv), 2)]
        check(lv[0].hex() == man["merkle_root"], "merkle root mismatch")
        sig = HERE / "MERKLE_MANIFEST.json.sig"
        pub = HERE / "SIGNING_PUBLIC_KEY.pem"
        if sig.exists() and pub.exists():
            v = subprocess.run(["openssl", "pkeyutl", "-verify", "-pubin", "-inkey", str(pub),
                                "-rawin", "-in", str(mp), "-sigfile", str(sig)],
                               capture_output=True, text=True)
            check(v.returncode == 0 and "Signature Verified Successfully" in (v.stdout + v.stderr),
                  "Ed25519 signature invalid")
        else:
            check(False, "manifest present but signature material missing")

    print("checks", CHECKS, "failures", len(FAILS))
    if FAILS:
        print("POL1 NOT VERIFIED")
        for f in FAILS[:20]:
            print(" -", f)
        return 1
    print("POL1 VERIFIED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
