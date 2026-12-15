#!/usr/bin/env python3
"""RSI-REL-4 — two-split multi-region relational synthesis vs REL-3/REL-2."""
from __future__ import annotations

import hashlib, json, pathlib, statistics as st, sys, time
REPO = pathlib.Path("/root/cain-studio-platform"); sys.path.insert(0, str(REPO))
from cain.meta_evo_v3.phase4_rsi_so2 import get_drand_beacon, tsr_stamp  # noqa: E402
from cain.meta_evo_v10 import compositional_synth as C  # noqa: E402
from cain.meta_evo_v10 import label_bound as L  # noqa: E402
from cain.meta_evo_v10 import multi_axis as M  # noqa: E402
from cain.meta_evo_v10 import multi_axis_v2 as M2  # noqa: E402
from cain.meta_evo_v10 import multiregion_synth as MR  # noqa: E402
from cain.meta_evo_v10 import nonmonotone_synth as N  # noqa: E402
from cain.meta_evo_v10 import observability_limit as O  # noqa: E402
from cain.meta_evo_v10 import piecewise_synth as P  # noqa: E402
from cain.meta_evo_v10 import relational_synth as R1  # noqa: E402
from cain.meta_evo_v10 import tiered_cover_v2 as T2  # noqa: E402

OUT = REPO / "CAIN42_RSI_REL4_2026-12-14"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
DEV_SEEDS = (99941, 99942, 99943); N_TEST = 8; PER = 12
HYBRID = (1, 3, 9, 27, 65, 81, 243, 729, 2187)
POLS = ("MR", "MR_FIXED", "REL3", "REL2", "COMPOSE", "BOUND7")
MR_EXPECT = {
    "MR_RING_SUM_DIAG": str(("len", 24, "v", 48, ("ring", (400, 1600)), ("sum", (40, 80)), ("diff", (8,)))),
    "MR_SUM_RING_XOR": str(("len", 32, "v", 32, ("sum", (40, 80)), ("ring", (1600, 6400)), ("xor", (40, 40)))),
    "MR_DIAG_RATIO_SUM": str(("len", 40, "v", 48, ("diff", (8,)), ("ratio", (1, 2)), ("sum", (96, 160)))),
}

def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def cells():
    return [("LEN20_38", M.len_band(20, 38), "len"), ("MAG20_38", M.mag_band(20, 38), "mag"),
            ("LEN60_72", M.len_band(60, 72), "len"), ("MAG60_72", M.mag_band(60, 72), "mag")]

def main():
    OUT.mkdir(exist_ok=True)
    fams_dom, dom, sets = L.candidate_sets(); pats = L.unique_patterns(sets)
    priorB = L.prior_weights(fams_dom, {"tail":0.6,"band":0.2,"coincident":0.1,"head":0.1})
    _, polB = L.dp(priorB, pats, R=4)
    MRF = MR.families(); PF = P.families(); NF = N.families()
    DECL = [f for f in O.get_families() if f.name != "COINCIDENT"]
    REL1 = [f for f in R1.families() if f.name not in ("COINCIDENT_WIDE", "OFF_CIRCLE")]
    AX = cells(); COMP = C.families(); WIDE = N.coincident_wide(); OFF = N.off_checker()
    FAMS = [("MR", f.name, f, None) for f in MRF] + [("REL3", f.name, f, None) for f in PF] + \
        [("REL2", f.name, f, None) for f in NF] + [("REL1", f.name, f, None) for f in REL1] + \
        [("DECL", f.name, f, None) for f in DECL] + [("AXIS", n, f, ax) for n, f, ax in AX] + \
        [("COMP", f.name, f, None) for f in COMP] + [("WIDE", WIDE.name, WIDE, None), ("OFF", OFF.name, OFF, None)]

    def run_seed(seed):
        rows = []
        for group, name, fam, ax in FAMS:
            for i in range(PER):
                t = O.build_task(fam, seed * 100 + i)
                arms = {
                    "MR": MR.evaluate_mr(t, polB, pats, true_axis=ax, R=4, active=True),
                    "MR_FIXED": MR.evaluate_mr(t, polB, pats, true_axis=ax, R=4, active=False),
                    "REL3": P.evaluate_pw(t, polB, pats, true_axis=ax, R=4, active=True),
                    "REL2": N.evaluate_rel2(t, polB, pats, true_axis=ax, R=4, active=True),
                    "COMPOSE": C.evaluate_compose(t, polB, pats, true_axis=ax, R=4),
                    "BOUND7": T2.evaluate_detect_synth(t, polB, pats, true_axis=ax,
                                                       ladder_v=HYBRID, bracket=True,
                                                       edge_test=True, R=4),
                }
                rows.append({"seed": seed, "group": group, "family": name, "i": i, "arms": arms})
        return rows

    pre_path = OUT / "REL4_PREREGISTRATION.json"
    if pre_path.exists():
        pre = json.loads(pre_path.read_text()); seeds = pre["test_seeds"]; psha = sha(pre_path); print("RESUMED", psha[:16], flush=True)
    else:
        beacon = get_drand_beacon(); b = bytes.fromhex(beacon["randomness"]); used = set(DEV_SEEDS)
        for p in sorted(REPO.glob("CAIN42_RSI_*/*PREREGISTRATION*.json")):
            try: d = json.loads(p.read_text())
            except Exception: continue
            stack = [d]
            while stack:
                x = stack.pop()
                if isinstance(x, dict):
                    for k, v in x.items():
                        if isinstance(v, list) and "seed" in k.lower(): used.update(z for z in v if isinstance(z, int))
                        elif isinstance(v, (dict, list)): stack.append(v)
                elif isinstance(x, list): stack.extend(z for z in x if isinstance(z, (dict, list)))
        seeds, i = [], 0
        while len(seeds) < N_TEST:
            s = int.from_bytes(hashlib.sha256(b + b"|rel4|" + i.to_bytes(4, "big")).digest()[:4], "big") % 80000 + 60000
            if s not in used and s not in seeds: seeds.append(s)
            i += 1
        pre = {"schema":"cain42.rsi_rel4.preregistration.v1","organization":"FIRME AI CORPORATION","status_line":STATUS,
               "study_id":"RSI-REL-4-MULTIREGION","frozen_at":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()),
               "question":"Can a two-split recursive piecewise grammar recover a relation that changes across three declared regions?",
               "mechanism":{"MR":"two splits (len then max) + three branch relations; active version space; REL-3 prior retained only on a three-region audit",
                             "MR_FIXED":"same grammar and initial probes, no active discrimination","REL3":"one-split piecewise tier",
                             "REL2":"global non-monotone tier","COMPOSE":"axis-aligned union/intersection","BOUND7":"hybrid-ladder detect-synth"},
               "grammar":{"split1":["len<20","len<24","len<32","len<40"],"split2":["v<32","v<48","v<64"],
                          "branches":["ring","sum_band","diff_line","xor_half","ratio_band"],"n_candidates":len(MR.CANDS)},
               "hypotheses":{"H1":"MR solve>=0.90, false<=0.01, exact>=0.95; REL3 solve<=0.10 on the three multi-region families.",
                             "H2":"MR exact>=0.95 and MR solve>=MR_FIXED+0.20.",
                             "H3":"No regression: REL3, REL2, REL1, DECL, AXIS, COMP, HEAD solve>=0.95/false<=0.01.",
                             "H4":"WIDE false>=0.99/solve<=0.01; OFF abstain>=0.99/false<=0.01.",
                             "H5":"MR mean labels<=190 and <=REL3 mean+110.",
                             "H6":"Exact multi-region recovery>=0.95."},
               "decision":"MULTIREGION_SYNTH_SUPPORTED iff H1-H6; PARTIAL iff H1,H3; else NOT_SUPPORTED.",
               "primary_endpoint":"exact multi-region recovery at false<=0.01",
               "sample":{"dev_seeds":list(DEV_SEEDS),"n_test_seeds":N_TEST,"per_family_per_seed":PER,
                         "families":[f[1] for f in FAMS],"test_seeds":seeds,"test_seeds_derived_from":beacon,"excluded_existing_seeds":len(used)},
               "test_seeds":seeds,"preflight":{"test_dev_seed_disjoint":not(set(seeds)&set(DEV_SEEDS)),"code_hashes_present":True},
               "code_sha256":{"cain/meta_evo_v10/multiregion_synth.py":sha(REPO/"cain/meta_evo_v10/multiregion_synth.py"),
                              "cain/meta_evo_v10/piecewise_synth.py":sha(REPO/"cain/meta_evo_v10/piecewise_synth.py"),
                              "cain/meta_evo_v10/nonmonotone_synth.py":sha(REPO/"cain/meta_evo_v10/nonmonotone_synth.py"),
                              "cain/meta_evo_v10/relational_synth.py":sha(REPO/"cain/meta_evo_v10/relational_synth.py"),
                              "cain/meta_evo_v10/compositional_synth.py":sha(REPO/"cain/meta_evo_v10/compositional_synth.py"),
                              "cain/meta_evo_v10/multi_axis_v2.py":sha(REPO/"cain/meta_evo_v10/multi_axis_v2.py"),
                              "cain/meta_evo_v10/tiered_cover_v2.py":sha(REPO/"cain/meta_evo_v10/tiered_cover_v2.py"),
                              "cain/meta_evo_v10/label_bound.py":sha(REPO/"cain/meta_evo_v10/label_bound.py"),
                              "cain/meta_evo_v10/observability_limit.py":sha(REPO/"cain/meta_evo_v10/observability_limit.py")},
               "external_replications":0,"model_calls":0}
        pre_path.write_text(json.dumps(pre, indent=1)+"\n"); ok, tsa = tsr_stamp(pre_path); psha = sha(pre_path)
        (OUT/"REL4_FREEZE.json").write_text(json.dumps({"prereg_sha256":psha,"rfc3161_verified":bool(ok),"tsa":tsa},indent=1)+"\n")
        print("PREREG",psha[:16],ok,tsa,seeds,flush=True)
    if "--freeze-only" in sys.argv: print("FROZEN_ONLY",psha); return 0

    ckpt = OUT/"CHECKPOINT.jsonl"; done = {}
    if ckpt.exists():
        for line in ckpt.read_text().splitlines():
            if line.strip(): rec=json.loads(line); done[str(rec["seed"])]=rec
    for s in seeds:
        if str(s) in done: continue
        rows=run_seed(s); rec={"seed":s,"rows":rows}
        with ckpt.open("a") as fh: fh.write(json.dumps(rec)+"\n")
        done[str(s)]=rec; print("seed",s,"done",flush=True)
    rows=[r for s in seeds for r in done[str(s)]["rows"]]; seen={}
    for r in rows: seen[(r["seed"],r["family"],r["i"])]=r
    rows=list(seen.values())
    MR_NAMES=[f.name for f in MRF]; REL3_NAMES=[f.name for f in PF]; REL2_NAMES=[f.name for f in NF]
    REL1_NAMES=[f.name for f in REL1]; DECL_NAMES=[f.name for f in DECL]
    AX_NAMES=[n for n,_,_ in AX]; COMP_NAMES=[f.name for f in COMP]
    def names(g):
        return {"MR":MR_NAMES,"REL3":REL3_NAMES,"REL2":REL2_NAMES,"REL1":REL1_NAMES,"DECL":DECL_NAMES,
                "AXIS":AX_NAMES,"COMP":COMP_NAMES,"HEAD":["HEAD_ONLY"],"WIDE":["COINCIDENT_WIDE"],"OFF":["OFF_CHECKER"]}[g]
    def rate(g,a,f):
        R_=[r for r in rows if r["family"] in names(g)]; return sum(1 for r in R_ if r["arms"][a][f])/max(len(R_),1)
    def lab(g,a):
        R_=[r for r in rows if r["family"] in names(g)]; return st.fmean(r["arms"][a]["labels"] for r in R_) if R_ else 0.0
    def exact(g,a):
        R_=[r for r in rows if r["family"] in names(g)]; ok=0
        for r in R_:
            want=MR_EXPECT.get(r["family"]); got=r["arms"][a].get("multiregion")
            if want is not None and got is not None and got[0]==want: ok+=1
        return ok/max(len(R_),1)
    stats={"schema":"cain42.rsi_rel4.stats.v1","study_id":"RSI-REL-4-MULTIREGION","groups":{},
           "exact":{"MR":{"MR":exact("MR","MR"),"MR_FIXED":exact("MR","MR_FIXED")}},"flags":{}}
    for g in ("MR","REL3","REL2","REL1","DECL","AXIS","COMP","HEAD","WIDE","OFF"):
        stats["groups"][g]={a:{"solve":rate(g,a,"correct"),"false":rate(g,a,"false_commit"),
                              "abstain":rate(g,a,"abstained"),"labels":lab(g,a)} for a in POLS}
    h1=rate("MR","MR","correct")>=.90 and rate("MR","MR","false_commit")<=.01 and exact("MR","MR")>=.95 and rate("MR","REL3","correct")<=.10
    h2=exact("MR","MR")>=.95 and rate("MR","MR","correct")>=rate("MR","MR_FIXED","correct")+.20
    h3=all(rate(g,"MR","correct")>=.95 and rate(g,"MR","false_commit")<=.01 for g in ("REL3","REL2","REL1","DECL","AXIS","COMP","HEAD"))
    h4=rate("WIDE","MR","false_commit")>=.99 and rate("WIDE","MR","correct")<=.01 and rate("OFF","MR","abstained")>=.99 and rate("OFF","MR","false_commit")<=.01
    h5=lab("MR","MR")<=190 and lab("MR","MR")<=lab("MR","REL3")+110
    h6=exact("MR","MR")>=.95
    H={"H1":h1,"H2":h2,"H3":h3,"H4":h4,"H5":h5,"H6":h6}; stats["flags"]=H
    verdict="MULTIREGION_SYNTH_SUPPORTED" if all(H.values()) else ("PARTIAL" if (H["H1"] and H["H3"]) else "NOT_SUPPORTED")
    res={"schema":"cain42.rsi_rel4.results.v1","organization":"FIRME AI CORPORATION","status_line":STATUS,
         "study_id":"RSI-REL-4-MULTIREGION","prereg_sha256":psha,"test_seeds":seeds,"n_tasks":len(rows),
         "n_arms":len(POLS),"stats":stats,"flags":H,"verdict":verdict,
         "charged_ops_all_arms":sum(r["arms"][a]["ops"] for r in rows for a in POLS),
         "external_replications":0,"model_calls":0,"rows":rows}
    (OUT/"REL4_RESULTS.json").write_text(json.dumps(res,indent=1)+"\n"); (OUT/"REL4_STATS.json").write_text(json.dumps(stats,indent=1)+"\n")
    print(json.dumps(stats,indent=1)); print("verdict",verdict,H); return 0
if __name__=="__main__": raise SystemExit(main())
