#!/usr/bin/env python3
"""Verifier for RSI-BOUND-4. Imports the frozen OBS/BOUND/AUDIT modules, independently
reimplements the tier logic, and replays every row, group, flag, verdict and charged total.
Checks the Merkle root/hashes when sealed. Internal replay determinism, not external replication.
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import statistics as st
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(REPO))
from cain.meta_evo_v10 import label_bound as L  # noqa: E402
from cain.meta_evo_v10 import multi_axis as M  # noqa: E402
from cain.meta_evo_v10 import observability_limit as O  # noqa: E402

STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
POLS = ("DETECT_SYNTH", "TIER", "COVER", "SYNTH", "REFUSE", "NORMAL")
PER = 16


def tier(task, pol, pats, ax):
    cover = L.evaluate_dp(task, pol, pats, R=4)
    if cover["detected"]:
        return {"identified": cover["identified"], "correct": cover["correct"],
                "false_commit": cover["false_commit"], "abstained": cover["abstained"],
                "detected": True, "labels": cover["labels"], "ops": cover["ops"],
                "status": "cover"}
    s = M.evaluate(task, arm="MULTI", true_axis=ax)
    labels = cover["labels"] + s["labels"]; ops = cover["ops"] + s["ops"]
    if s["status"] == "commit_inferred":
        return {"identified": True, "correct": s["correct"], "false_commit": not s["correct"],
                "abstained": False, "detected": True, "labels": labels, "ops": ops,
                "status": "synthesized"}
    if s["status"] in ("axis_ambiguous", "refuse", "base_failed", "no_axis"):
        return {"identified": False, "correct": False, "false_commit": False,
                "abstained": True, "detected": False, "labels": labels, "ops": ops,
                "status": s["status"]}
    return {"identified": bool(s["identified"]), "correct": bool(s["correct"]),
            "false_commit": bool(s["false_commit"]), "abstained": not s["identified"],
            "detected": False, "labels": labels, "ops": ops, "status": s["status"]}



def detect_synth(task, pol, pats, ax):
    cover = L.evaluate_dp(task, pol, pats, R=4)
    s = M.evaluate(task, arm="MULTI", true_axis=ax)
    labels = cover["labels"] + s["labels"]; ops = cover["ops"] + s["ops"]
    if cover["detected"]:
        if s["status"] == "commit_inferred":
            return {"identified": True, "correct": s["correct"], "false_commit": not s["correct"],
                    "abstained": False, "detected": True, "labels": labels, "ops": ops,
                    "status": "detect_synth"}
        return {"identified": cover["identified"], "correct": cover["correct"],
                "false_commit": cover["false_commit"], "abstained": cover["abstained"],
                "detected": True, "labels": labels, "ops": ops, "status": "cover_fallback"}
    if s["status"] == "commit_inferred":
        return {"identified": True, "correct": s["correct"], "false_commit": not s["correct"],
                "abstained": False, "detected": True, "labels": labels, "ops": ops,
                "status": "silence_synth"}
    if s["status"] in ("axis_ambiguous", "refuse", "base_failed", "no_axis"):
        return {"identified": False, "correct": False, "false_commit": False,
                "abstained": True, "detected": False, "labels": labels, "ops": ops,
                "status": s["status"]}
    return {"identified": bool(s["identified"]), "correct": bool(s["correct"]),
            "false_commit": bool(s["false_commit"]), "abstained": not s["identified"],
            "detected": False, "labels": labels, "ops": ops, "status": s["status"]}

def main():
    pub = json.loads((HERE / "BOUND5_RESULTS.json").read_text())
    pre = json.loads((HERE / "BOUND5_PREREGISTRATION.json").read_text())
    ok = True

    def chk(c, m):
        nonlocal ok
        if not c:
            ok = False; print("FAIL:", m)

    chk(hashlib.sha256((HERE / "BOUND5_PREREGISTRATION.json").read_bytes()).hexdigest()
        == pub["prereg_sha256"], "prereg hash")
    chk(pre["status_line"] == STATUS and pub["status_line"] == STATUS, "status")
    chk(pre["test_seeds"] == pub["test_seeds"], "seeds")

    fams_dom, dom, sets = L.candidate_sets()
    pats = L.unique_patterns(sets)
    priorB = L.prior_weights(fams_dom, {"tail": 0.6, "band": 0.2, "coincident": 0.1, "head": 0.1})
    _, polB = L.dp(priorB, pats, R=4)
    DECL = O.get_families()
    AX = [("LEN20_38", M.len_band(20, 38), "len"), ("MAG20_38", M.mag_band(20, 38), "mag"),
          ("LEN60_72", M.len_band(60, 72), "len"), ("MAG60_72", M.mag_band(60, 72), "mag")]
    FAMS = [("DECL", f.name, f, None) for f in DECL] + \
           [("AXIS", n, f, ax) for n, f, ax in AX] + \
           [("UNION", "UNION20_38", M.union_band(20, 38), None),
            ("COINCIDENT", "COINCIDENT", M.coincident(), None),
            ("HEAD_ONLY", "HEAD_ONLY", M.head_only(), None)]
    DECL_NONEMPTY = [f.name for f in DECL if f.f > 0]

    rows = []
    for seed in pub["test_seeds"]:
        for group, name, fam, ax in FAMS:
            for i in range(PER):
                t = O.build_task(fam, seed * 100 + i)
                cover = L.evaluate_dp(t, polB, pats, R=4)
                arms = {"DETECT_SYNTH": detect_synth(t, polB, pats, ax),
                        "TIER": tier(t, polB, pats, ax), "COVER": cover,
                        "SYNTH": M.evaluate(t, arm="MULTI", true_axis=ax),
                        "REFUSE": M.evaluate(t, arm="REFUSE", true_axis=ax),
                        "NORMAL": M.evaluate(t, arm="NORMAL", true_axis=ax)}
                rows.append({"seed": seed, "group": group, "family": name, "i": i, "arms": arms})
    chk(len(rows) == pub["n_tasks"], f"n tasks {len(rows)} vs {pub['n_tasks']}")
    for a, b in zip(rows, pub["rows"]):
        chk((a["seed"], a["group"], a["family"], a["i"]) ==
            (b["seed"], b["group"], b["family"], b["i"]), "row identity")
        for pol in POLS:
            for f in ("identified", "correct", "false_commit", "abstained"):
                chk(a["arms"][pol].get(f) == b["arms"][pol].get(f),
                    f"{a['seed']}:{a['i']} {pol} {f}")
            for f in ("labels", "ops"):
                chk(abs(a["arms"][pol].get(f, 0) - b["arms"][pol].get(f, 0)) <= 0.11,
                    f"{a['seed']}:{a['i']} {pol} {f}")

    def summ(R):
        out = {"n": len(R)}
        for p in POLS:
            rs = [r["arms"][p] for r in R]
            fc = sum(1 for r in rs if r.get("false_commit"))
            ab = sum(1 for r in rs if r.get("abstained"))
            out[p] = {"solve": round(st.fmean(r.get("correct", False) for r in rs), 6),
                      "false_rate": round(fc / max(len(rs), 1), 6),
                      "abstain_rate": round(ab / max(len(rs), 1), 6),
                      "detect_rate": round(st.fmean(r.get("detected", False) for r in rs), 6),
                      "labels": round(st.fmean(r.get("labels", 0) for r in rs), 3),
                      "ops": round(st.fmean(r.get("ops", 0) for r in rs), 1)}
        return out
    groups = {g: summ([r for r in rows if r["group"] == g])
              for g in ("DECL", "AXIS", "UNION", "COINCIDENT", "HEAD_ONLY")}
    groups["DECL_NONEMPTY"] = summ([r for r in rows
                                    if r["group"] == "DECL" and r["family"] in DECL_NONEMPTY])
    DECL_BAND = [f.name for f in DECL if f.axis == "band"]
    DECL_TAIL = [f.name for f in DECL if f.axis in ("len", "mag") and f.f > 0]
    groups["DECL_BAND"] = summ([r for r in rows if r["group"] == "DECL" and r["family"] in DECL_BAND])
    groups["DECL_TAIL"] = summ([r for r in rows if r["group"] == "DECL" and r["family"] in DECL_TAIL])
    H = {
        "H1": groups["DECL_BAND"]["DETECT_SYNTH"]["solve"] >= 0.90 and groups["DECL_BAND"]["DETECT_SYNTH"]["false_rate"] <= 0.05,
        "H2": groups["DECL_TAIL"]["DETECT_SYNTH"]["false_rate"] <= 0.05,
        "H3": groups["AXIS"]["DETECT_SYNTH"]["solve"] >= 0.90,
        "H4": groups["UNION"]["DETECT_SYNTH"]["false_rate"] <= 0.05 and groups["UNION"]["DETECT_SYNTH"]["solve"] <= 0.10,
        "H5": (groups["HEAD_ONLY"]["DETECT_SYNTH"]["false_rate"] <= 0.01
               and groups["HEAD_ONLY"]["DETECT_SYNTH"]["solve"] >= 0.99
               and (groups["COINCIDENT"]["DETECT_SYNTH"]["false_rate"] >= 0.99
                    or groups["COINCIDENT"]["DETECT_SYNTH"]["solve"] <= 0.10)),
        "H6": groups["AXIS"]["DETECT_SYNTH"]["labels"] <= 40 and groups["DECL_BAND"]["DETECT_SYNTH"]["labels"] <= 40,
    }
    verdict = ("DETECTION_TO_SOLVE_SUPPORTED" if all(H.values())
               else "BAND_TO_SOLVE_PARTIAL" if H["H1"] and H["H3"] and not H["H2"]
               else "NOT_CONFIRMED")
    chk(H == pub["flags"], f"flags {H} vs {pub['flags']}")
    chk(verdict == pub["verdict"], f"verdict {verdict} vs {pub['verdict']}")
    for g, mine in groups.items():
        for p in POLS:
            for f in ("solve", "false_rate", "abstain_rate", "detect_rate", "labels"):
                chk(abs(mine[p][f] - pub["groups"][g][p][f]) <= 1e-6, f"{g} {p} {f}")
            chk(abs(mine[p]["ops"] - pub["groups"][g][p]["ops"]) <= 0.011, f"{g} {p} ops")
    charged = sum(r["arms"][a]["ops"] for r in rows for a in POLS)
    chk(abs(charged - pub["charged_ops_all_arms"]) <= 1.0, "charged total")

    mm = HERE / "MERKLE_MANIFEST.json"
    if mm.exists():
        man = json.loads(mm.read_text())
        lv = [hashlib.sha256(b"\x00" + bytes.fromhex(e["sha256"])).digest() for e in man["files"]]
        while len(lv) > 1:
            lv = [hashlib.sha256(b"\x01" + lv[i] + lv[i + 1]).digest()
                  if i + 1 < len(lv) else lv[i] for i in range(0, len(lv), 2)]
        chk(lv[0].hex() == man["merkle_root"], "merkle root")
        for e in man["files"]:
            chk(hashlib.sha256((HERE / e["path"]).read_bytes()).hexdigest() == e["sha256"],
                f"file hash {e['path']}")

    print("replayed", len(rows), "rows; flags", H, "verdict", verdict)
    print("BOUND5 VERIFIED" if ok else "BOUND4 VERIFICATION FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
