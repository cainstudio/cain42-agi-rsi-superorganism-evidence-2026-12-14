#!/usr/bin/env python3
"""Verifier for RSI-BOUND-2.

Imports the frozen OBS-1/BOUND-1 task and domain modules (as the BOUND-1 verifier does), but
**independently reimplements the new finite-horizon stop DP and its evaluation**, then replays
every row, aggregate, mixture, flag, verdict and charged total.  Checks the Merkle root and file
hashes when sealed.

This is internal replay determinism, not external replication or scientific truth.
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
from cain.meta_evo_v10 import observability_limit as O  # noqa: E402
from cain.meta_evo_v10 import probe_policy as P  # noqa: E402
from cain.meta_evo_v10 import query_or_invent as D  # noqa: E402
from cain.meta_evo_v10 import separating_certificate as S  # noqa: E402

STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
POLS = ("BASE", "EXT8", "EXT16", "SEQ8T25", "ORACLE_POLICY", "DP4A", "DP4B",
        "STOP_A", "STOP_B", "STOP_B_NOTAU")
W_A = {"tail": 0.3, "band": 0.3, "coincident": 0.2, "head": 0.2}
W_B = {"tail": 0.6, "band": 0.2, "coincident": 0.1, "head": 0.1}
DIV_A = {"tail": 0.5, "band": 0.5}
DIV_B = {"tail": 0.75, "band": 0.25}
PER_FAM = 16


def dp_stop_fh(prior, patterns, R=4, cost=0.01, tau=0.99):
    n = len(prior)
    full = (1 << n) - 1
    wsum = L._weight_sums(prior)
    empty = full
    for m in patterns:
        empty &= ~m
    pats = [(m, j) for m, j in patterns.items() if m]
    V = [[0.0] * (1 << n) for _ in range(R + 1)]
    pol = [[0] * (1 << n) for _ in range(R + 1)]
    for r in range(1, R + 1):
        for mask in range(1, 1 << n):
            tot = wsum[mask]
            if tot <= 0:
                continue
            pe = wsum[mask & empty] / tot
            stop = pe if pe >= tau else -1.0
            best, bp = stop, 0
            for p, _ in pats:
                hit = p & mask
                if not hit:
                    continue
                q = wsum[hit] / tot
                val = -cost + q + (1.0 - q) * V[r - 1][mask & ~p]
                if val > best:
                    best, bp = val, p
            V[r][mask] = max(0.0, best)
            pol[r][mask] = bp
    return V, pol


def evaluate_stop(task, policy, patterns, R=4):
    base = O.identify(task)
    space = list(base["space"]); members = list(base["members"]); data = list(base["data"])
    labels = base["labels"]; ops = base["ops"]; identified = base["identified"]
    detected = False; stopped = False; used = 0
    if identified:
        committed = space[members[0]]
        n = (len(policy[0])).bit_length() - 1
        full = (1 << n) - 1
        empty = full
        for m in patterns:
            empty &= ~m
        mask = full
        dom = O.build_domain()
        for remaining in range(R, 0, -1):
            p = policy[remaining][mask]
            if p == 0:
                stopped = True; break
            x = dom[patterns[p]]; y = task["fn"](x)
            ops += 2; labels += 1; used += 1; data.append((x, y))
            if D.safe(committed[1], x) != y:
                detected = True; break
            mask &= ~p
        if detected:
            space = list(O.UNION); members = D.fit(space, data)
            ops += len(space) * len(data)
            check = S.certificate_inputs(space, O.build_domain())
            nn = D.n_classes(space, members, check)
            ops += len(members) * len(check)
            identified = bool(members) and nn == 1
        else:
            if (mask & ~empty) == 0:
                identified = bool(base["identified"])
                space = list(base["space"]); members = list(base["members"])
            else:
                identified = False
    correct = bool(identified and all(D.safe(space[members[0]][1], x) == y
                                      for x, y in task["hidden"]))
    return {"identified": bool(identified), "correct": bool(correct),
            "false_commit": bool(identified and not correct), "abstained": bool(not identified),
            "detected": bool(detected), "stopped": bool(stopped), "labels": labels,
            "ops": ops, "probes_used": used,
            "committed": space[members[0]][0] if identified else None}


def summarise(rows, fam, decoy):
    R = [r for r in rows if r["family"] == fam]
    out = {"n": len(R)}
    for pol in POLS:
        rs = [r["arms"][pol] for r in R]
        det = sum(1 for r in rs if r["detected"]); fc = sum(1 for r in rs if r["false_commit"])
        cor = sum(1 for r in rs if r["correct"])
        out[pol] = {"detect_rate": round(det / max(len(rs), 1), 6),
                    "false_rate": round(fc / max(len(rs), 1), 6),
                    "solve": round(cor / max(len(rs), 1), 6),
                    "labels": round(st.fmean(r["labels"] for r in rs), 4),
                    "ops": round(st.fmean(r["ops"] for r in rs), 2),
                    "stop_rate": round(st.fmean(1 if r.get("stopped") else 0 for r in rs), 4)}
    return out


def combine(per_fam, div_w, cost_w, groups):
    out = {}
    for pol in POLS:
        det = sum(w * st.fmean(per_fam[f][pol]["detect_rate"] for f in groups[g])
                  for g, w in div_w.items())
        false = sum(w * st.fmean(per_fam[f][pol]["false_rate"] for f in groups[g])
                    for g, w in div_w.items())
        labels = sum(w * st.fmean(per_fam[f][pol]["labels"] for f in groups[g])
                     for g, w in cost_w.items())
        out[pol] = {"detection": round(det, 6), "false": round(false, 6),
                    "labels": round(labels, 4)}
    return out


def main():
    pub = json.loads((HERE / "BOUND2_RESULTS.json").read_text())
    pre = json.loads((HERE / "BOUND2_PREREGISTRATION.json").read_text())
    ok = True

    def chk(c, m):
        nonlocal ok
        if not c:
            ok = False; print("FAIL:", m)

    chk(hashlib.sha256((HERE / "BOUND2_PREREGISTRATION.json").read_bytes()).hexdigest()
        == pub["prereg_sha256"], "prereg hash")
    chk(pre["status_line"] == STATUS and pub["status_line"] == STATUS, "status")
    chk(pre["test_seeds"] == pub["test_seeds"], "seeds")

    fams_dom, dom, sets = L.candidate_sets()
    pats = L.unique_patterns(sets)
    priorA = L.prior_weights(fams_dom, W_A); priorB = L.prior_weights(fams_dom, W_B)
    _, polA = L.dp(priorA, pats, R=4); _, polB = L.dp(priorB, pats, R=4)
    _, stopA = dp_stop_fh(priorA, pats, 4, 0.01, 0.99)
    _, stopB = dp_stop_fh(priorB, pats, 4, 0.01, 0.99)
    _, stopB0 = dp_stop_fh(priorB, pats, 4, 0.01, 0.0)
    DECL = O.get_families(); HELD = O._band(20, 38); FAMS = DECL + [HELD]
    TAIL = [f.name for f in DECL if f.axis in ("len", "mag") and f.f > 0]
    BAND = [f.name for f in DECL if f.axis == "band"]
    GROUPS = {"tail": TAIL, "band": BAND, "coincident": ["COINCIDENT"], "head": ["HEAD_ONLY"]}

    rows = []
    for seed in pub["test_seeds"]:
        for fam in FAMS:
            for i in range(PER_FAM):
                t = P.build_task(fam, seed * 100 + i)
                base = O.identify(t)
                arms = {pol: P.evaluate(t, pol, seed, base)
                        for pol in ("BASE", "EXT8", "EXT16", "SEQ8T25", "ORACLE_POLICY")}
                arms["DP4A"] = L.evaluate_dp(t, polA, pats, R=4)
                arms["DP4B"] = L.evaluate_dp(t, polB, pats, R=4)
                arms["STOP_A"] = evaluate_stop(t, stopA, pats, 4)
                arms["STOP_B"] = evaluate_stop(t, stopB, pats, 4)
                arms["STOP_B_NOTAU"] = evaluate_stop(t, stopB0, pats, 4)
                rows.append({"seed": seed, "family": fam.name, "axis": fam.axis,
                             "f": fam.f, "i": i, "held_out": fam.name == HELD.name,
                             "arms": arms})
    chk(len(rows) == pub["n_tasks"], f"n tasks {len(rows)} vs {pub['n_tasks']}")
    for a, b in zip(rows, pub["rows"]):
        chk((a["seed"], a["family"], a["i"]) == (b["seed"], b["family"], b["i"]), "row identity")
        for pol in POLS:
            for f in ("identified", "correct", "false_commit", "abstained", "detected", "stopped"):
                chk(a["arms"][pol].get(f) == b["arms"][pol].get(f),
                    f"{a['seed']}:{a['i']} {pol} {f}")
            for f in ("labels", "ops"):
                chk(abs(a["arms"][pol].get(f, 0) - b["arms"][pol].get(f, 0)) <= 0.11,
                    f"{a['seed']}:{a['i']} {pol} {f}")

    per_fam = {f.name: summarise(rows, f.name, None) for f in FAMS}
    test_A = combine(per_fam, DIV_A, W_A, GROUPS)
    test_B = combine(per_fam, DIV_B, W_B, GROUPS)
    head = per_fam["HEAD_ONLY"]; coin = per_fam["COINCIDENT"]; held = per_fam[HELD.name]
    H = {
        "H1": (test_B["STOP_B"]["detection"] >= 0.98
               and test_B["STOP_B"]["labels"] <= test_B["ORACLE_POLICY"]["labels"] + 0.5),
        "H2": (test_A["STOP_A"]["detection"] >= 0.98
               and test_A["STOP_A"]["labels"] <= test_A["ORACLE_POLICY"]["labels"] + 0.5),
        "H3": head["STOP_B"]["false_rate"] <= 0.01 and head["STOP_B"]["solve"] >= 0.99,
        "H4": held["STOP_B"]["detect_rate"] <= 0.10,
        "H5": coin["STOP_B"]["false_rate"] >= 0.99 or coin["STOP_B"]["solve"] <= 0.10,
        "H6": test_B["STOP_B"]["labels"] <= test_B["DP4B"]["labels"],
        "H7": (head["STOP_B"]["stop_rate"] + coin["STOP_B"]["stop_rate"]) / 2 >= 0.50,
    }
    verdict = ("STOP_COVER_SUPPORTED" if H["H1"] and H["H2"] and H["H3"] and H["H6"]
               else "NOT_CONFIRMED")
    chk(H == pub["flags"], f"flags {H} vs {pub['flags']}")
    chk(verdict == pub["verdict"], f"verdict {verdict} vs {pub['verdict']}")
    for key, mine in (("mixture_A", test_A), ("mixture_B", test_B)):
        for pol in POLS:
            for f in ("detection", "false", "labels"):
                chk(abs(mine[pol][f] - pub[key][pol][f]) <= 1e-6, f"{key} {pol} {f}")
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
    print("BOUND2 VERIFIED" if ok else "BOUND2 VERIFICATION FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
