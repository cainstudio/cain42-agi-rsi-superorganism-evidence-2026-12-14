import json
G="https://github.com/cainstudio/"; HQ=G+"cain42-agi-rsi-superorganism-evidence-2026-12-14"; CEN=G+"cain-42-rsi-evidence-2026-12-09/tree/main/rsi-census-2026-12-11"; SO=G+"cain42-meta-evolution-rsi-so2-so3"; L=G+"cain42-rsi-"
ADE="https://arxiv.org/abs/2609.26457"; HYP="https://arxiv.org/abs/2603.19461"; AE="https://arxiv.org/abs/2506.13131"
R=[]
def c(e,d,claim,res,src,date,pub=1,mc=0,ci=0,rep=0,ext=0,gen=1): R.append(dict(system_generated=bool(gen),entrant=e,dim=d,claim=claim,result=res,source=src,date=date,public_data=bool(pub),matched_control=bool(mc),ci_excludes_zero=bool(ci),replicated=bool(rep),external_tasks=bool(ext),unaffiliated_live_repro=False))
C="CAIN-42"
c(C,"A","19 search-found primitives unlock 4 unreachable tasks (in-house substrate; own audit: mostly re-derivations)","positive",HQ,"2026-12-14",rep=1)
c(C,"B","RESID-7: depth-3 composition +0.0882 solve at 1.057x ops; compute-matched beam gains 0","positive",L+"resid7-2026-12-14","2026-12-14",mc=1,ci=1,rep=1)
c(C,"C","E155: 0 of 216 model-written candidates accepted","failed",HQ,"2026-11-23",mc=1)
c(C,"D","SO-4F: successor beats predecessor +0.25/+0.30 at 0.69/0.67x ops, two sets of 20 seeds; successor operators are written in source","positive",G+"cain-42-meta-evolution-2026-12-12","2026-12-12",mc=1,ci=1,rep=1,gen=0)
c(C,"D","EXTBENCH-RSI-1 H1: governed RSI vs fixed baseline +0.023, CI [-0.005, 0.056] on public datasets","null",G+"cain-42-rsi-lab","2026-12-12",mc=1,rep=1,ext=1)
c(C,"E","RSI-SO-2: +0.040 vs first-order twin at 1.006x ops, CI [0.013, 0.067]","positive",SO,"2026-12-11",mc=1,ci=1,rep=1)
c(C,"E","KSR-81R second-order gain, corrected by KSR-143R to +0.043 (bar 0.05)","null","https://clawx.click/ksr81r-rerun.html","2026-12-11",mc=1)
c(C,"E","RSI-LINEAGE-3: inherited vs human strategy +0.001, CI [-0.008, 0.010], 48 replicates","null",L+"lineage3-2026-12-15","2026-12-15",mc=1,rep=1)
c(C,"E","EXTBENCH-RSI-1 H3: meta vs first-order +0.006, CI [-0.003, 0.019]","null",G+"cain-42-rsi-lab","2026-12-12",mc=1,rep=1,ext=1)
c(C,"F","IOP-2: third order plateaus","null",CEN,"2026-11-29",mc=1,rep=1)
c(C,"G","RSI-LINEAGE-2: G2>G1 but inheritance ablation does as well (C_COMPUTE)","null",L+"lineage2-2026-12-15","2026-12-15",mc=1,rep=1)
c(C,"H","RSI-SO-2 unseen domain +0.017, CI [-0.029, 0.063]","null",SO,"2026-12-11",mc=1,rep=1)
c(C,"I","E155 superorganism test: collective contrasts not testable","null",HQ,"2026-11-23",mc=1)
c(C,"J","E124 12-hour mission; journal not public, live bundle verifier fails","asserted",HQ,"2026-11-21",pub=0)
c(C,"K","Stream V2: 0.979 vs human-designed 0.829 at 0.67x ops","positive",G+"cain42-hda1-stream-v2-rsi-evidence","2026-12-11",mc=1,ci=1,rep=1)
c(C,"L","0 independent live-engine replications; one paid, independence-not-established attestation","null",G+"cain-42-external-review-ledger","2026-12-08")
c(C,"M","Signed ledgers, preregistration, fail-closed verifiers; no outside runtime audit","positive",HQ,"2026-12-14",rep=1)
c(C,"N","MECH-8 real-code repair campaign blocked by API budget","null",G+"cain-42-rsi-evidence-2026-12-09","2026-12-09")
c(C,"O","Self-found faults published (KSR-143R, post-LINEAGE-3 forensics, E295 withdrawal)","positive",L+"post-lineage3-forensics-2026-12-15","2026-12-15",rep=1)
A="AIDE2 (Weco)"
c(A,"C","Discovered agent matches/exceeds production agent on four external benchmarks","positive",ADE,"2026-09-22",mc=1,ci=1,rep=1,ext=1)
c(A,"D","Seven accepted self-rewrites; successor beats AIDE0 on external benchmarks at equal run budget","positive",ADE,"2026-09-22",mc=1,ci=1,rep=1,ext=1)
c(A,"E","Ignition test: self-improved agent as outer loop 0.780 vs 0.782, 3 seeds, authors call it inconclusive","null",ADE,"2026-09-22",mc=1,rep=1,ext=1)
c(A,"H","Gain on WeatherBench 2, a domain absent from selection","positive",ADE,"2026-09-22",mc=1,ci=1,rep=1,ext=1)
D="DGM-Hyperagents (Meta et al.)"
c(D,"D","Test-set gains in review and robotics vs no-self-improve ablation, p<0.05, 5 runs","positive",HYP,"2026-03-19",mc=1,ci=1,rep=1,ext=1)
c(D,"E","Transferred meta agent imp@50 0.630 vs 0.0 for the initial one, p<0.05, 5 runs (equal iterations, tokens not matched)","positive",HYP,"2026-03-19",mc=1,ci=1,rep=1,ext=1)
c(D,"G","Accumulation across runs 0.640 vs 0.610, not significant","null",HYP,"2026-03-19",mc=1,rep=1,ext=1)
c(D,"H","Meta-level gains transfer to held-out IMO grading","positive",HYP,"2026-03-19",mc=1,ci=1,rep=1,ext=1)
V="AlphaEvolve (Google DeepMind)"
c(V,"A","48-multiplication 4x4 complex matrix product and other checkable constructions","positive",AE,"2025-06-16",mc=1,ci=1,rep=1,ext=1)
c(V,"N","Deployed data-centre scheduling and accelerator-circuit changes (company-reported)","positive",AE,"2025-06-16",ext=1)
json.dump(R,open("claims.json","w"),indent=1); print(len(R),"claims")
