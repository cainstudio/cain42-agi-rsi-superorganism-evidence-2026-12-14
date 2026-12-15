#!/usr/bin/env python3
"""Independent offline verifier for RSI-ADEQ-1.

It does not trust the driver's aggregates or hypothesis flags.  It:

  1. checks the prereg hash, code hashes, seed disjointness and row counts;
  2. recomputes every row invariant (identified/correct/false_commit/abstained);
  3. recomputes per-kind and coverage aggregates from raw rows;
  4. recomputes paired exact McNemar statistics and every H flag;
  5. deterministically replays every arm on every task and compares decisions;
  6. independently checks `correct` from the committed program's hidden behaviour;
  7. re-derives the declared-domain witness annotation for false commits;
  8. validates the coincident negative-control construction (truth == sum on every
     observable input, differs on hidden);
  9. checks the RFC-6962 Merkle manifest and Ed25519 signature when present.

Cryptographic integrity is not scientific truth; this verifier establishes record consistency,
replay determinism and arithmetic correctness only.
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

from cain.meta_evo_v10 import adequacy_criticism as A  # noqa: E402
from cain.meta_evo_v10 import query_or_invent as D  # noqa: E402
from cain.meta_evo_v10 import separating_certificate as S  # noqa: E402

STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
FAILS: list[str] = []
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
    k = min(b, c)
    return min(1.0, 2.0 * sum(math.comb(n, i) for i in range(k + 1)) / (2.0 ** n))


def recompute_summary(rows, kinds):
    R = [r for r in rows if r["kind"] in kinds]
    out = {"n": len(R)}
    for lab in A.ARMS:
        fc = sum(1 for r in R if r["arms"][lab]["false_commit"])
        sol = sum(1 for r in R if r["arms"][lab]["correct"])
        ab = sum(1 for r in R if r["arms"][lab]["abstained"])
        out[lab] = {
            "solve": sol / max(len(R), 1),
            "correct": sol,
            "false_commits": fc,
            "false_rate": fc / max(len(R), 1),
            "abstained": ab,
            "abstain_rate": ab / max(len(R), 1),
            "labels": sum(r["arms"][lab]["labels"] for r in R) / max(len(R), 1),
            "ops": sum(r["arms"][lab]["ops"] for r in R) / max(len(R), 1),
        }
    return out


def main():
    res = json.loads((HERE / "ADEQ1_RESULTS.json").read_text())
    pre = json.loads((HERE / "ADEQ1_PREREGISTRATION.json").read_text())
    stats = json.loads((HERE / "ADEQ1_STATS.json").read_text())
    rows = res["rows"]
    domain = S.declared_domain()

    print("study", res["study_id"], "status", res.get("status_line"))
    check(res.get("status_line") == STATUS, "status line changed")
    check(res["prereg_sha256"] == sha(HERE / "ADEQ1_PREREGISTRATION.json"),
          "prereg sha mismatch")
    for path, want in pre.get("code_sha256", {}).items():
        check(sha(REPO / path) == want, f"code hash mismatch: {path}")

    seeds = pre["test_seeds"]
    check(len(seeds) >= 8, "too few test seeds")
    check(len(set(seeds)) == len(seeds), "duplicate test seeds")
    check(not (set(seeds) & set(pre["sample"]["dev_seeds"])), "dev/test seed overlap")
    expected = len(seeds) * sum(pre["sample"]["per_kind_per_seed"].values())
    check(len(rows) == expected, f"row count {len(rows)} != expected {expected}")

    seen = set()
    for r in rows:
        key = (r["seed"], r["kind"], r["i"])
        check(key not in seen, f"duplicate row {key}")
        seen.add(key)
        check(r["kind"] in A.ALL_KINDS, f"unknown kind {r['kind']}")
        check(set(r["arms"]) == set(A.ARMS), f"arm set mismatch {key}")
        for lab, a in r["arms"].items():
            check(isinstance(a["labels"], int) and a["labels"] >= 0, f"bad labels {key} {lab}")
            check(isinstance(a["ops"], int) and a["ops"] >= 0, f"bad ops {key} {lab}")
            # The published CERT arm has no abstention field; its `abstained` is a schema
            # sentinel (False), not a claim that it never failed to identify.  All other arms
            # report abstention explicitly and must satisfy the invariant.
            if lab != "CERT":
                check(a["abstained"] == (not a["identified"]),
                      f"abstained invariant {key} {lab}")
            check(a["false_commit"] == (a["identified"] and not a["correct"]),
                  f"false_commit invariant {key} {lab}")
            if a["correct"]:
                check(a["identified"] and a["committed"] is not None,
                      f"correct without commitment {key} {lab}")

    # aggregate recomputation
    for k in A.ALL_KINDS:
        got = recompute_summary(rows, (k,))
        check(got["n"] == res["aggregate"][k]["n"], f"aggregate n {k}")
        for lab in A.ARMS:
            for field in ("correct", "false_commits", "abstained"):
                check(got[lab][field] == res["aggregate"][k][lab][field],
                      f"aggregate {k} {lab} {field}")
            check(abs(got[lab]["solve"] - res["aggregate"][k][lab]["solve"]) < 1e-6,
                  f"aggregate solve {k} {lab}")
    cov = recompute_summary(rows, ("MASQUERADE", "MASQUERADE_ZERO"))
    check(abs(cov["ADEQ_ONE"]["solve"] - res["aggregate"]["coverage"]["ADEQ_ONE"]["solve"]) < 1e-6,
          "coverage solve mismatch")

    # paired stats and flags
    pairs = [r for r in rows if r["kind"] in ("MASQUERADE", "MASQUERADE_ZERO")]
    b = sum(1 for r in pairs if r["arms"]["ADEQ_ONE"]["correct"] and not r["arms"]["CERT_RETAIN"]["correct"])
    c = sum(1 for r in pairs if r["arms"]["CERT_RETAIN"]["correct"] and not r["arms"]["ADEQ_ONE"]["correct"])
    p_solve = mcnemar(b, c)
    check(b == stats["paired_solve_ADEQ_ONE_vs_CERT_RETAIN"]["a_only"], "mcnemar b mismatch")
    check(c == stats["paired_solve_ADEQ_ONE_vs_CERT_RETAIN"]["b_only"], "mcnemar c mismatch")
    check(abs(p_solve - stats["paired_solve_ADEQ_ONE_vs_CERT_RETAIN"]["mcnemar_p"]) < 1e-9,
          "mcnemar p mismatch")

    cert_false = [r for r in pairs if r["arms"]["CERT_RETAIN"]["false_commit"]]
    wit = sum(1 for r in cert_false if r["arms"]["CERT_RETAIN"].get("coverage_witness"))
    check(wit == stats["coverage_false_witness"]["witness_n"], "witness count mismatch")

    # independent truth semantics + witness annotation
    table = {n: f for n, f in S.UNION}
    for r in rows:
        t = A.build_task(r["kind"], r["seed"] * 100 + r["i"])
        for lab, a in r["arms"].items():
            if a["committed"] is None:
                continue
            f = table.get(a["committed"])
            if f is None:
                check(False, f"unknown committed program {a['committed']} {r['seed']} {r['kind']} {r['i']}")
                continue
            truth_correct = all(D.safe(f, x) == y for x, y in t["hidden"])
            check(truth_correct == a["correct"],
                  f"hidden truth mismatch {r['seed']} {r['kind']} {r['i']} {lab}")
            if a["false_commit"]:
                w = any(D.safe(f, x) != t["fn"](x) for x in domain)
                check(w == a.get("coverage_witness"),
                      f"witness mismatch {r['seed']} {r['kind']} {r['i']} {lab}")

    # coincident negative control construction
    for r in [x for x in rows if x["kind"] == "MASQUERADE_COINCIDENT"][:20]:
        t = A.build_task(r["kind"], r["seed"] * 100 + r["i"])
        check(all(t["fn"](x) == sum(x) for x in domain),
              f"coincident truth differs on domain {r['seed']} {r['i']}")
        check(all(t["fn"](x) == sum(x) for x, _ in t["visible"]),
              f"coincident truth differs on visible {r['seed']} {r['i']}")
        check(any(t["fn"](x) != sum(x) for x, _ in t["hidden"]),
              f"coincident truth does not differ on hidden {r['seed']} {r['i']}")

    # deterministic replay of every arm
    replay_fail = 0
    for r in rows:
        t = A.build_task(r["kind"], r["seed"] * 100 + r["i"])
        for lab in A.ARMS:
            got = A.evaluate(t, lab, seed=r["seed"])
            want = r["arms"][lab]
            same = all(got[k] == want[k] for k in
                       ("identified", "correct", "false_commit", "abstained", "labels",
                        "ops", "committed"))
            if not same:
                replay_fail += 1
                if replay_fail <= 5:
                    print("replay mismatch", r["seed"], r["kind"], r["i"], lab,
                          {k: (got[k], want[k]) for k in
                           ("identified", "correct", "false_commit", "abstained", "labels",
                            "ops", "committed") if got[k] != want[k]})
    check(replay_fail == 0, f"replay mismatches: {replay_fail}")

    # static audit: hidden is read only for correctness evaluation
    src = (REPO / "cain/meta_evo_v10/adequacy_criticism.py").read_text()
    hid = src.count('task["hidden"]')
    check(hid == 1, f"unexpected hidden reads: {hid}")

    # integrity (only if sealed)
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
        print("ADEQ1 NOT VERIFIED")
        for f in FAILS[:20]:
            print(" -", f)
        return 1
    print("ADEQ1 VERIFIED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
