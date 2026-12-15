#!/usr/bin/env python3
"""Independent offline verifier for RSI-AUDIT-1 (attempt 2).

Recomputes row invariants, per-family/weighted metrics, blind-spot rates and H flags;
independently checks `correct` from the committed program's hidden behaviour; validates the
held-out construction; deterministically replays all 34,560 arm-task evaluations; and checks the
Merkle manifest and signature when present.

Internal consistency and replay determinism are not external replication or scientific truth.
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

from cain.meta_evo_v10 import label_bound as L  # noqa: E402
from cain.meta_evo_v10 import observability_limit as O  # noqa: E402
from cain.meta_evo_v10 import ontology_audit as A  # noqa: E402
from cain.meta_evo_v10 import probe_policy as P  # noqa: E402
from cain.meta_evo_v10 import query_or_invent as D  # noqa: E402
from cain.meta_evo_v10 import separating_certificate as S  # noqa: E402

STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
POLS = ("DP4A", "DP4B", "AU2A", "AU2B", "AU4A", "AU4B", "AD2A", "AD2B", "AD4A", "AD4B",
        "EXT16", "ORACLE1")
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
    for pol in POLS:
        det = sum(1 for r in R if r["arms"][pol]["detected"])
        aud = sum(1 for r in R if r["arms"][pol].get("audit_detected", False))
        fc = sum(1 for r in R if r["arms"][pol]["false_commit"])
        cor = sum(1 for r in R if r["arms"][pol]["correct"])
        out[pol] = {
            "detect_rate": det / max(len(R), 1),
            "audit_rate": aud / max(len(R), 1),
            "false_rate": fc / max(len(R), 1),
            "solve": cor / max(len(R), 1),
            "labels": st.fmean(r["arms"][pol]["labels"] for r in R) if R else 0.0,
            "ops": st.fmean(r["arms"][pol]["ops"] for r in R) if R else 0.0,
        }
    return out


def combine(per_fam, div_weights, cost_weights, groups):
    out = {}
    for pol in POLS:
        det = sum(w * st.fmean(per_fam[f][pol]["detect_rate"] for f in groups[g])
                  for g, w in div_weights.items())
        fc = sum(w * st.fmean(per_fam[f][pol]["false_rate"] for f in groups[g])
                 for g, w in div_weights.items())
        lab = sum(w * st.fmean(per_fam[f][pol]["labels"] for f in groups[g])
                  for g, w in cost_weights.items())
        out[pol] = {"detection": det, "false": fc, "labels": lab}
    return out


def main():
    res = json.loads((HERE / "AUDIT1_RESULTS.json").read_text())
    pre = json.loads((HERE / "AUDIT1_PREREGISTRATION.json").read_text())
    stats = json.loads((HERE / "AUDIT1_STATS.json").read_text())
    rows = res["rows"]
    DECL = O.get_families()
    HELD = O._band(20, 38)
    FAMS = DECL + [HELD]
    by_name = {f.name: f for f in FAMS}
    TAIL = [f.name for f in DECL if f.axis in ("len", "mag") and f.f > 0]
    BAND = [f.name for f in DECL if f.axis == "band"]
    GROUPS = {"tail": TAIL, "band": BAND, "coincident": ["COINCIDENT"], "head": ["HEAD_ONLY"]}
    W_A = {"tail": 0.3, "band": 0.3, "coincident": 0.2, "head": 0.2}
    W_B = {"tail": 0.6, "band": 0.2, "coincident": 0.1, "head": 0.1}
    DIV_A = {"tail": 0.5, "band": 0.5}
    DIV_B = {"tail": 0.75, "band": 0.25}

    fams_dom, dom, sets = L.candidate_sets()
    pats = L.unique_patterns(sets)
    priorA = L.prior_weights(fams_dom, W_A)
    priorB = L.prior_weights(fams_dom, W_B)
    _, polA = L.dp(priorA, pats, R=4)
    _, polB = L.dp(priorB, pats, R=4)
    blind = A.blind_spot(sets)
    dom_pool = list(range(len(dom)))
    held_set = [j for j, x in enumerate(dom) if HELD.predicate(x)]
    held_in_blind = [j for j in held_set if j in set(blind)]
    hit_blind = len(held_in_blind) / max(len(blind), 1)
    hit_dom = len(held_set) / max(len(dom), 1)

    print("study", res["study_id"], "attempt", pre.get("attempt"), "verdict", res["verdict"])
    check(res.get("status_line") == STATUS, "status line changed")
    check(pre.get("attempt") == 2, "attempt is not 2")
    check("ATTEMPT1_INVALID" in pre.get("invalidated_attempt", ""), "invalid attempt not recorded")
    check((HERE / "ATTEMPT1_INVALID" / "WHY_INVALID.md").exists(), "invalid attempt not preserved")
    check(res["prereg_sha256"] == sha(HERE / "AUDIT1_PREREGISTRATION.json"), "prereg sha mismatch")
    for path, want in pre.get("code_sha256", {}).items():
        check(sha(REPO / path) == want, f"code hash mismatch: {path}")

    seeds = pre["test_seeds"]
    check(len(seeds) == pre["sample"]["n_test_seeds"], "seed count")
    expected = len(seeds) * len(FAMS) * pre["sample"]["tasks_per_family_per_seed"]
    check(len(rows) == expected, f"row count {len(rows)} != {expected}")

    seen = set()
    for r in rows:
        key = (r["seed"], r["family"], r["i"])
        check(key not in seen, f"duplicate row {key}")
        seen.add(key)
        check(r["family"] in by_name, f"unknown family {r['family']}")
        check(set(r["arms"]) == set(POLS), f"arm set mismatch {key}")
        for lab, a in r["arms"].items():
            check(isinstance(a["labels"], int) and a["labels"] >= 0, f"bad labels {key} {lab}")
            check(isinstance(a["ops"], int) and a["ops"] >= 0, f"bad ops {key} {lab}")
            check(a["abstained"] == (not a["identified"]), f"abstained invariant {key} {lab}")
            check(a["false_commit"] == (a["identified"] and not a["correct"]),
                  f"false_commit invariant {key} {lab}")
            if a["correct"]:
                check(a["identified"] and a["committed"] is not None,
                      f"correct without commitment {key} {lab}")

    per_fam = {f.name: summarise(rows, f.name) for f in FAMS}
    for f in FAMS:
        got = res["per_family"][f.name]
        for pol in POLS:
            check(abs(got[pol]["detect_rate"] - per_fam[f.name][pol]["detect_rate"]) < 1e-6,
                  f"detect {f.name} {pol}")
            check(abs(got[pol]["labels"] - per_fam[f.name][pol]["labels"]) < 1e-3,
                  f"labels {f.name} {pol}")

    test_A = combine(per_fam, DIV_A, W_A, GROUPS)
    test_B = combine(per_fam, DIV_B, W_B, GROUPS)
    for name, got in (("test_A", test_A), ("test_B", test_B)):
        for pol in POLS:
            for field in ("detection", "false", "labels"):
                tol = 1e-3 if field == "labels" else 1e-6
                check(abs(got[pol][field] - stats[name][pol][field]) < tol,
                      f"{name} {pol} {field}")

    held = per_fam[HELD.name]
    H = {
        "H1": hit_blind >= 0.30 and hit_blind >= 1.5 * hit_dom,
        "H2": held["AU4B"]["false_rate"] <= 0.30 and abs(held["DP4B"]["false_rate"] - 1.0) < 1e-9,
        "H3": (test_B["AU4B"]["detection"] >= 0.98
               and test_B["AU4B"]["labels"] <= test_B["DP4B"]["labels"] + 1.0),
        "H4": held["AU4B"]["detect_rate"] >= held["AD4B"]["detect_rate"] + 0.20,
        "H5": (all(per_fam["COINCIDENT"][p]["false_rate"] == 1.0 for p in POLS)
               and all(per_fam["HEAD_ONLY"][p]["false_rate"] == 0.0
                       and per_fam["HEAD_ONLY"][p]["solve"] == 1.0 for p in POLS)),
    }
    check(H == stats["flags"], "independent flags differ from reported flags")
    check(H == res["flags"], "independent flags differ from results flags")
    verdict = "ONTOLOGY_AUDIT_SUPPORTED" if all(H.values()) else "PARTIAL"
    check(verdict == res["verdict"], "verdict mismatch")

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

    # held-out construction
    for r in [x for x in rows if x["family"] == HELD.name][:20]:
        t = P.build_task(HELD, r["seed"] * 100 + r["i"])
        check(all(20 <= len(x) <= 38 for x, _ in t["hidden"]), "held-out hidden not in band")
        check(all(t["fn"](x) == sum(x) + 1 for x, _ in t["hidden"]), "held-out truth not sum+1")

    # deterministic replay
    replay_fail = 0
    for r in rows:
        t = P.build_task(by_name[r["family"]], r["seed"] * 100 + r["i"])
        for lab in POLS:
            if lab == "DP4A":
                got = L.evaluate_dp(t, polA, pats, R=4)
            elif lab == "DP4B":
                got = L.evaluate_dp(t, polB, pats, R=4)
            elif lab.startswith("AU"):
                a = int(lab[2]); pol = polA if lab.endswith("A") else polB
                got = A.audit_evaluate(t, pol, pats, a, blind, r["seed"], R=4)
            elif lab.startswith("AD"):
                a = int(lab[2]); pol = polA if lab.endswith("A") else polB
                got = A.audit_evaluate(t, pol, pats, a, dom_pool, r["seed"], R=4)
            else:
                got = P.evaluate(t, lab, r["seed"])
            want = r["arms"][lab]
            same = all(got.get(k) == want.get(k) for k in
                       ("identified", "correct", "false_commit", "abstained", "detected",
                        "labels", "ops", "probes_used", "audit_used", "committed"))
            if not same:
                replay_fail += 1
                if replay_fail <= 5:
                    print("replay mismatch", r["seed"], r["family"], r["i"], lab,
                          {k: (got.get(k), want.get(k)) for k in
                           ("identified", "correct", "false_commit", "abstained", "detected",
                            "labels", "ops", "probes_used", "audit_used", "committed")
                           if got.get(k) != want.get(k)})
    check(replay_fail == 0, f"replay mismatches: {replay_fail}")

    src = (REPO / "cain/meta_evo_v10/ontology_audit.py").read_text()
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
        print("AUDIT1 NOT VERIFIED")
        for f in FAILS[:20]:
            print(" -", f)
        return 1
    print("AUDIT1 VERIFIED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
