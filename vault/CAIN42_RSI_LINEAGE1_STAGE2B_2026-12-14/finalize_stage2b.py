#!/usr/bin/env python3
"""Correct the Stage 2b decision rule against the saved rows (no re-run)."""
import json, pathlib
HERE=pathlib.Path(__file__).resolve().parent
p=HERE/'STAGE2B_RESULTS.json'; d=json.loads(p.read_text())
e=d['endpoints']
gain=e['P1_gain']; ratio=e['P1_ops_ratio']
if gain>=0.05 and e['P2_pass'] and e['P3_pass'] and e['P4_pass'] and e['P5_pass']:
    verdict='SECOND_ORDER_RSI_SUPPORTED'
elif gain>=0.05 and (not e['P2_pass'] or not e['P3_pass']):
    verdict='FIRST_ORDER_ONLY'
elif gain>=0.05 and ratio>1.25:
    verdict='COMPUTE_ARTIFACT'
elif gain>0 and not e['P4_pass']:
    verdict='TASK_SELECTION_ARTIFACT'
else:
    verdict='NOT_SUPPORTED'
d['decision']={
 'rule_version':'stage2b-v2-corrected',
 'previous_label':d.get('verdict'),
 'verdict':verdict,
 'reason':'P1 gain is negative (dev-selected policy is worse than the static baseline on protected), so this is not a compute artifact; it is no gain plus a dev->protected distribution shift.',
 'secondary_label':'TASK_SELECTION_DEV_PROTECTED_SHIFT',
 'p3_note':'P3 raw comparison is misleading: G0 selected a successor worse than the baseline. G1 (0.5) beats that bad successor, G2 (0.125) regresses, and neither beats the baseline (0.625). Not evidence of compounding.',
 'budget_ok': all(v<=d['compute']['ceiling_per_generation'] for v in
                  [d['compute']['G0_ops']]+[x[y]['discovery_ops'] for x in d['lineages'].values() for y in ('G1','G2')]),
}
d['verdict']=verdict
p.write_text(json.dumps(d,indent=1)+"\n")
print(json.dumps({'verdict':verdict,'previous':d['decision']['previous_label'],
 'budget_ok':d['decision']['budget_ok'],'P1_gain':gain,'P1_ratio':ratio},indent=1))
