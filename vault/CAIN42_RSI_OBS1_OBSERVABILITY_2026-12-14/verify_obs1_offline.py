#!/usr/bin/env python3
"""Independent offline verifier for RSI-OBS-1 (attempt 2).

It recomputes every row invariant, per-family rate, support-mass calibration and H flag from
the raw rows; independently checks `correct` from the committed program's hidden behaviour;
validates the coincident/head-only/tail/band constructions; deterministically replays all
18,816 arm-task evaluations; and checks the Merkle manifest and signature when present.

Internal consistency and replay determinism are not external replication or scientific truth.
"""
from __future__ import annotations

import hashlib
import json
import math
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(REPO))

from cain.meta_evo_v10 import observability_limit as O  # noqa: E402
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


def mcnemar(b, c):
    n = b + c
    if n == 0:
        return 1.0
    return min(1.0, 2.0 * sum(math.comb(n, i) for i in range(min(b, c) + 1)) / (2.0 ** n))


def hypergeom(N, K, r):
    if K <= 0:
        return 0.0
    if N - K < r:
        return 1.0
    return 1.0 - math.comb(N - K, r) / math.comb(N, r)


def main():
    res = json.loads((HERE / "OBS1_RESULTS.json").read_text())
    pre = json.loads((HERE / "OBS1_PREREGISTRATION.json").read_text())
    stats = json.loads((HERE / "OBS1_STATS.json").read_text())
    rows = res["rows"]
    fams = O.get_families()
    by_name = {f.name: f for f in fams}
    dom = O.build_domain()
    dset = O.domain_set()
    N = len(dom)

    print("study", res["study_id"], "attempt", pre.get("attempt"))
    check(res.get("status_line") == STATUS, "status line changed")
    check(pre.get("attempt") == 2, "attempt is not 2")
    check("ATTEMPT1_INVALID" in pre.get("invalidated_attempt", ""), "invalidated attempt not recorded")
    check((HERE / "ATTEMPT1_INVALID" / "WHY_INVALID.md").exists(), "invalid attempt not preserved")
    check(res["prereg_sha256"] == sha(HERE / "OBS1_PREREGISTRATION.json"), "prereg sha mismatch")
    for path, want in pre.get("code_sha256", {}).items():
        check(sha(REPO / path) == want, f"code hash mismatch: {path}")

    seeds = pre["test_seeds"]
    check(len(seeds) == pre["sample"]["n_test_seeds"], "seed count mismatch")
    check(len(set(seeds)) == len(seeds), "duplicate seeds")
    check(not (set(seeds) & set(pre["sample"]["dev_seeds"])), "dev/test seed overlap")
    expected = len(seeds) * len(fams) * pre["sample"]["tasks_per_family_per_seed"]
    check(len(rows) == expected, f"row count {len(rows)} != {expected}")

    seen = set()
    for r in rows:
        key = (r["seed"], r["family"], r["i"])
        check(key not in seen, f"duplicate row {key}")
        seen.add(key)
        check(r["family"] in by_name, f"unknown family {r['family']}")
        check(set(r["arms"]) == set(O.ARMS), f"arm set mismatch {key}")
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

    # per-family recomputation
    def fam_rows(name):
        return [r for r in rows if r["family"] == name]

    def rate(name, lab, field):
        R = fam_rows(name)
        return sum(1 for r in R if r["arms"][lab][field]) / max(len(R), 1)

    for f in fams:
        got = res["per_family"][f.name]
        for lab in O.ARMS:
            for field in ("detected", "false_commits", "abstained", "correct"):
                check(sum(1 for r in fam_rows(f.name) if r["arms"][lab][field == "detected" and "detected" or
                                                                        field == "correct" and "correct" or
                                                                        field == "false_commits" and "false_commit" or
                                                                        field == "abstained" and "abstained"])
                      == got[lab][field], f"aggregate {f.name} {lab} {field}")

    # calibration
    cal = {}
    for f in fams:
        if f.axis not in ("len", "mag") or f.f <= 0:
            continue
        K = sum(1 for x in dom if f.predicate(x))
        cal[f.name] = {"pred_r1": hypergeom(N, K, 1), "obs_r1": rate(f.name, "R1", "detected"),
                       "pred_r8": hypergeom(N, K, 8), "obs_r8": rate(f.name, "R8", "detected")}
        check(abs(cal[f.name]["obs_r1"] - cal[f.name]["pred_r1"]) <= 0.10,
              f"R1 calibration {f.name}")
        check(abs(cal[f.name]["obs_r8"] - cal[f.name]["pred_r8"]) <= 0.10,
              f"R8 calibration {f.name}")

    # independent H flags
    small = [f.name for f in fams if f.axis in ("len", "mag") and 0 < f.f <= 0.03]
    bands = [f.name for f in fams if f.axis == "band"]
    tails = [f.name for f in fams if f.axis in ("len", "mag") and f.f > 0]

    def pooled(names, lab, field):
        R = [r for r in rows if r["family"] in names]
        return sum(1 for r in R if r["arms"][lab][field]) / max(len(R), 1)

    b = sum(1 for r in rows if r["family"] in small
            and r["arms"]["EXT1"]["detected"] and not r["arms"]["R8"]["detected"])
    c = sum(1 for r in rows if r["family"] in small
            and r["arms"]["R8"]["detected"] and not r["arms"]["EXT1"]["detected"])
    p_small = mcnemar(b, c)
    b2 = sum(1 for r in rows if r["family"] in bands
             and r["arms"]["ORACLE1"]["detected"] and not r["arms"]["EXT1"]["detected"])
    c2 = sum(1 for r in rows if r["family"] in bands
             and r["arms"]["EXT1"]["detected"] and not r["arms"]["ORACLE1"]["detected"])
    p_band = mcnemar(b2, c2)

    H = {
        "H1": (pooled(small, "EXT1", "detected") >= 0.95
               and pooled(small, "EXT1", "false_commit") <= 0.05
               and pooled(small, "BASE", "false_commit") >= 0.95),
        "H2": (pooled(small, "R8", "detected") <= 0.25
               and pooled(small, "EXT1", "detected") - pooled(small, "R8", "detected") >= 0.50
               and p_small < 0.001),
        "H3": all(abs(v["obs_r1"] - v["pred_r1"]) <= 0.10 and
                  abs(v["obs_r8"] - v["pred_r8"]) <= 0.10 for v in cal.values()),
        "H4": (pooled(bands, "EXT1", "detected") <= 0.15
               and pooled(bands, "ORACLE1", "detected") >= 0.95 and p_band < 0.01),
        "H5": all(rate("COINCIDENT", a, "detected") == 0.0 and
                  rate("COINCIDENT", a, "false_commit") == 1.0 for a in O.ARMS),
        "H6": all(rate("HEAD_ONLY", a, "detected") == 0.0 and
                  rate("HEAD_ONLY", a, "false_commit") == 0.0 and
                  rate("HEAD_ONLY", a, "correct") == 1.0 for a in O.ARMS),
        "H7": (pooled([f for f in tails if by_name[f].axis == "len"], "EXT1", "detected") >= 0.95
               and pooled([f for f in tails if by_name[f].axis == "mag"], "EXT1", "detected") >= 0.95
               and all(pooled([f for f in small if by_name[f].axis == ax], "R8", "detected") <= 0.25
                       for ax in ("len", "mag"))),
        "H8": pooled(small, "EXT1", "detected") / max(pooled(small, "R8", "detected"), 1e-9) >= 5.0,
    }
    check(H == stats["flags"], "independent flags differ from reported flags")
    check(H == res["flags"], "independent flags differ from results flags")
    check(all(H.values()), "not all hypotheses hold")

    # independent truth semantics + construction checks
    table = {n: f for n, f in S.UNION}
    for r in rows:
        fam = by_name[r["family"]]
        t = O.build_task(fam, r["seed"] * 100 + r["i"])
        for lab, a in r["arms"].items():
            if a["committed"] is None:
                continue
            f = table.get(a["committed"])
            check(f is not None, f"unknown committed program {a['committed']}")
            if f is not None:
                truth = all(D.safe(f, x) == y for x, y in t["hidden"])
                check(truth == a["correct"],
                      f"hidden truth mismatch {r['seed']} {r['family']} {r['i']} {lab}")

    for r in [x for x in rows if x["family"] == "COINCIDENT"][:20]:
        t = O.build_task(by_name["COINCIDENT"], r["seed"] * 100 + r["i"])
        obs = dset | {tuple(x) for x, _ in t["visible"]} | \
            {tuple(x) for x in t["pool"]} | {tuple(x) for x in t["check"]}
        check(all(t["fn"](x) == sum(x) for x in obs), f"coincident differs on observable {r['seed']} {r['i']}")
        check(all(tuple(x) in obs for x, _ in t["visible"]), "coincident visible outside obs")
        check(any(t["fn"](x) != sum(x) for x, _ in t["hidden"]), f"coincident hidden not divergent {r['seed']} {r['i']}")

    for r in [x for x in rows if x["family"] == "HEAD_ONLY"][:20]:
        t = O.build_task(by_name["HEAD_ONLY"], r["seed"] * 100 + r["i"])
        check(all(t["fn"](x) == sum(x) for x, _ in t["hidden"]), "head-only hidden diverges")

    for f in fams:
        if f.axis == "none":
            continue
        for r in [x for x in rows if x["family"] == f.name][:10]:
            t = O.build_task(f, r["seed"] * 100 + r["i"])
            check(all(f.predicate(x) for x, _ in t["hidden"]),
                  f"hidden outside divergence band {f.name}")
            check(all(t["fn"](x) == sum(x) + 1 for x, _ in t["hidden"]),
                  f"hidden truth not sum+1 {f.name}")

    # deterministic replay
    replay_fail = 0
    for r in rows:
        fam = by_name[r["family"]]
        t = O.build_task(fam, r["seed"] * 100 + r["i"])
        for lab in O.ARMS:
            got = O.evaluate(t, lab, r["seed"])
            want = r["arms"][lab]
            same = all(got[k] == want[k] for k in
                       ("identified", "correct", "false_commit", "abstained", "detected",
                        "labels", "ops", "committed"))
            if not same:
                replay_fail += 1
                if replay_fail <= 5:
                    print("replay mismatch", r["seed"], r["family"], r["i"], lab,
                          {k: (got[k], want[k]) for k in
                           ("identified", "correct", "false_commit", "abstained", "detected",
                            "labels", "ops", "committed") if got[k] != want[k]})
    check(replay_fail == 0, f"replay mismatches: {replay_fail}")

    src = (REPO / "cain/meta_evo_v10/observability_limit.py").read_text()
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
        print("OBS1 NOT VERIFIED")
        for f in FAILS[:20]:
            print(" -", f)
        return 1
    print("OBS1 VERIFIED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
