#!/usr/bin/env python3
"""python3 -I check_growth.py : checks the growth registry's form and that the page matches the data. It does not judge whether a verdict is right. --online also tests every linked commit."""
import glob,json,os,re,sys,urllib.request
H=os.path.dirname(os.path.abspath(__file__)); R=open(H+'/README.md').read(); OK={'PASS','PARTIAL','FAIL','BLOCKED','NOT TESTED'}; bad=[]; files=sorted(glob.glob(H+'/20*.json'))
for f in files:
    J=json.load(open(f)); S=J['sources']; b=lambda m:bad.append(os.path.basename(f)+': '+m)
    if 'AGI: NOT ESTABLISHED' not in J['status']: b('status line')
    if [x['id'] for x in J['abilities']]!=list(range(1,11)) or [x['level'] for x in J['levels']]!=list(range(6)) or len(J['kinds_of_growth'])!=7: b('missing rows')
    for x in J['abilities']+J['levels']:
        if x['verdict'] not in OK: b(f"verdict {x['verdict']}")
        if x['verdict'] in('PASS','FAIL','PARTIAL') and not x['sources']: b('verdict without evidence')
    for x in J['abilities']+J['levels']+J['kinds_of_growth']:
        for s in x['sources']:
            if s not in S: b('unknown source '+s)
    below=True
    for x in J['levels']:
        if x['verdict']=='PASS' and not below: b(f"level {x['level']} passes above one that does not")
        below=below and x['verdict']=='PASS'
    for s,u in S.items():
        if u.startswith('http') and not re.search('/tree/[0-9a-f]{40}$',u): b('link without a full commit: '+s)
        if '--online' in sys.argv and u.startswith('http'):
            try: urllib.request.urlopen(u,timeout=30)
            except Exception as e: b(f'{s} {e}')
    if f==files[-1]:
        for x in J['abilities']: 
            if f"| {x['id']} | {x['ability']} | **{x['verdict']}** | {x['starting_point']} |" not in R: b(f"page differs at ability {x['id']}")
        for x in J['levels']:
            if f"| {x['level']}. {x['name']} | {x['requires']} | **{x['verdict']}** | {x['basis']}" not in R: b(f"page differs at level {x['level']}")
for x in bad: print('FAIL',x)
print(len(files),'dated file(s):','FAILED' if bad or not files else 'PASS'); sys.exit(bool(bad or not files))
