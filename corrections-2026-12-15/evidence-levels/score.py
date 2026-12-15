#!/usr/bin/env python3
"""GRLB scorer. Levels are DERIVED from evidence records; no record may state its own level. stdlib only.
Level of a claim (first matching rule wins):
 0 no record | 1 tested and null/failed, or asserted without public data
 2 positive, but no matched control, or interval includes zero, or unreplicated;
   also any D-G claim whose successor was not produced by its predecessor (system_generated false)
 3 positive, matched control, CI excludes 0, >=2 independent seeds/runs, data or paper public
 4 as 3, on tasks the entrant did not author
 5 as 4, reproduced live by a party with declared, checked non-affiliation
Dimension level = level of its DECISIVE claim: the one with the strongest control (tie: most external, then latest).
A weaker positive can therefore never hide a stronger test that failed.
Ranking: only between entrants run under one protocol_id, scored by a non-entrant. Otherwise UNRANKED."""
import json, sys
DIMS = dict(A="Novel invention", B="Compositional invention", C="Autonomous research", D="First-order self-improvement", E="Second-order: improve the improver",
 F="Higher-order improvement", G="Causal generational compounding", H="Cross-domain transfer", I="Collective intelligence", J="Long-horizon reliability",
 K="Compute and economic efficiency", L="Independent reproducibility", M="Governance and execution integrity", N="Real-world productivity", O="Finds and corrects own limits")
NEED = {"entrant", "dim", "claim", "result", "public_data", "matched_control", "ci_excludes_zero", "replicated", "external_tasks", "unaffiliated_live_repro", "system_generated", "source"}
def level(c):
    if c["result"] in ("null", "failed", "asserted") or not c["public_data"]: return 1
    if not (c["matched_control"] and c["ci_excludes_zero"] and c["replicated"]): return 2
    if c["dim"] in "DEFG" and not c["system_generated"]: return 2
    if not c["external_tasks"]: return 3
    return 5 if c["unaffiliated_live_repro"] else 4
def decisive(cs): return max(cs, key=lambda c: (c["matched_control"], c["external_tasks"], c.get("date", "")))
def score(claims):
    for c in claims:
        miss = NEED - set(c)
        if miss: raise ValueError(f"{c.get('claim')}: missing {sorted(miss)}")
        if "level" in c: raise ValueError("records may not state their own level")
        if c["dim"] not in DIMS or c["result"] not in ("positive", "null", "failed", "asserted"): raise ValueError(f"bad dim/result: {c['claim']}")
    out = {}
    for e in sorted({c["entrant"] for c in claims}):
        out[e] = {}
        for d in DIMS:
            cs = [c for c in claims if c["entrant"] == e and c["dim"] == d]
            if cs: k = decisive(cs); out[e][d] = {"level": level(k), "decisive": k["claim"], "source": k["source"], "claims": len(cs), "not_positive": sum(c["result"] != "positive" for c in cs)}
            else: out[e][d] = {"level": 0, "decisive": None, "source": None, "claims": 0, "not_positive": 0}
    return out
def rank(runs, protocol):
    """runs: [{entrant, protocol_id, scored_by, score}]. Refuses to rank unless the comparison is fair."""
    r = [x for x in runs if x["protocol_id"] == protocol]
    if len({x["entrant"] for x in r}) < 2: return "UNRANKED: fewer than two entrants under this protocol"
    if any(x["scored_by"] in {y["entrant"] for y in r} for x in r): return "UNRANKED: an entrant scored the comparison"
    return sorted(r, key=lambda x: -x["score"])
if __name__ == "__main__":
    s = score(json.load(open(sys.argv[1]))); json.dump(s, open(sys.argv[2], "w"), indent=1); es = list(s)
    print("| Dimension | " + " | ".join(es) + " |\n|---|" + "---:|" * len(es))
    for d, n in DIMS.items(): print(f"| {d}. {n} | " + " | ".join(str(s[e][d]["level"]) if s[e][d]["claims"] else "–" for e in es) + " |")
