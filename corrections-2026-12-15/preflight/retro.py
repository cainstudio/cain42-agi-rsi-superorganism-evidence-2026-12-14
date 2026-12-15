"""Apply preflight retrospectively to the frozen LINEAGE-1b/2/3 DEV data. Reads published files only."""
import json, sys, pathlib, preflight as P
src, l1 = map(pathlib.Path, sys.argv[1:3]); J = lambda p: json.load(open(p))
L3 = J(src/"cain42-rsi-lineage3-2026-12-15/CAIN42_RSI_LINEAGE3_2026-12-15/LINEAGE3_RESULTS.json")["raw"]
L2 = [r for r in J(src/"cain42-rsi-lineage2-2026-12-15/CAIN42_RSI_LINEAGE2_2026-12-15/LINEAGE2_RESULTS.json")["raw"] if r["lineage"] == "A_success"]
L1 = [r for r in J(l1)["raw"] if r["lineage"] == "A_success"]
F = J(src/"cain42-rsi-post-lineage3-forensics-2026-12-15/analysis/forensic_reanalysis_results.json")
t5 = F["1_effective_space"]["per_tier"]["5"]; t5o = [t5["tier_success_dev_min"], t5["tier_success_dev_max"]]
human = F["2_oracle"]["HUMAN_scored"]["dev"]["succ"]; g = lambda R, k: [r["scores"]["dev"][k]["succ"] for r in R]
def tier5(id, n, s): return dict(id=id, sesoi=s, n_planned=n, treatment=[1.0]*n, control=[1.0]*n, max_possible=1.0, option_scores=t5o)
specs = [
 {"study": "RSI-LINEAGE-1b (retrospective)", "endpoints": [
  dict(id="H5 inheritance ablation", sesoi=.03, n_planned=12, treatment=[r["dev"]["G2"]["succ"] for r in L1], control=[r["dev"]["G2_ablate"]["succ"] for r in L1],
       treatment_config={"start": "G0", "op": "local_candidates x2"}, control_config={"start": "G0", "op": "local_candidates x2"}),
  tier5("H7 tier-5 transfer", 12, .03)]},
 {"study": "RSI-LINEAGE-2 (retrospective)", "endpoints": [
  dict(id="H5 inheritance ablation", sesoi=.03, n_planned=12, treatment=g(L2,"G2"), control=g(L2,"G2_ablate"), treatment_start=g(L2,"G0"), control_start=[human]*len(L2)),
  tier5("H7 tier-5 transfer", 12, .03)]},
 {"study": "RSI-LINEAGE-3 (retrospective)", "endpoints": [
  dict(id="H1 inherited vs human strategy", sesoi=.02, n_planned=48, treatment=g(L3,"S_INHERIT_G3"), control=g(L3,"S_HUMAN_G3"), treatment_start=g(L3,"G0"), control_start=g(L3,"G0"), max_possible=F["2_oracle"]["per_split_oracle"]["dev"]["success"]),
  dict(id="H2 strategy without genome", sesoi=.02, n_planned=48, treatment=g(L3,"S_ONLY_G3"), control=g(L3,"NO_INHERIT_G3"), treatment_start=[human]*48, control_start=[human]*48),
  dict(id="inheritance vs NO_INHERIT", sesoi=.02, n_planned=48, treatment=g(L3,"S_INHERIT_G3"), control=g(L3,"NO_INHERIT_G3"), treatment_start=g(L3,"G0"), control_start=[human]*48),
  tier5("H6 tier-5 transfer", 48, .02)]}]
rep = [P.evaluate(s) for s in specs]
for r in rep:
    print(r["study"], r["decision"])
    for k, v in r["endpoints"].items(): print("  ", v["decision"], k); [print("       x", x["gate"], "-", x["detail"]) for x in v["gates"] if not x["ok"] and x["blocking"]]
json.dump(rep, open(sys.argv[3], "w"), indent=1)
