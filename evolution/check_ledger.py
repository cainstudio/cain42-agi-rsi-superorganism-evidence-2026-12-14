#!/usr/bin/env python3
"""python3 -I check_ledger.py : checks the ledger offline. Add --online to confirm that every linked commit exists on GitHub."""
import csv,json,os,re,sys,urllib.request
H=os.path.dirname(os.path.abspath(__file__)); L=json.load(open(H+'/ledger.json'))['entries']; R=open(H+'/README.md').read(); bad=[]
ids=[e['id'] for e in L]
if len(set(ids))!=len(ids): bad.append('repeated id')
snap={r['repository']:r for r in csv.DictReader(open(H+'/snapshots/2026-12-16.csv'))}
if len(snap)!=942: bad.append(f'{len(snap)} repositories in the snapshot')
for e in L:
    if f"{e['id']}" not in R: bad.append(e['id']+' missing from README')
    if e['status']=='finished':
        if not re.fullmatch('[0-9a-f]{40}',e['commit']): bad.append(e['id']+' commit')
        if e['repository'] not in snap and not e.get('created_after_snapshot'): bad.append(e['id']+' repository not in snapshot')
        if e['commit'] not in R: bad.append(e['id']+' commit missing from README')
        if '--online' in sys.argv:
            u=f"https://github.com/cainstudio/{e['repository']}/commit/{e['commit']}"
            try: urllib.request.urlopen(u,timeout=30)
            except Exception as x: bad.append(f"{e['id']} {x}")
for x in bad: print('FAIL',x)
print(len(L),'entries,',len(snap),'repositories:','FAILED' if bad else 'PASS'); sys.exit(bool(bad))
