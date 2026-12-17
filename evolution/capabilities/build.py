#!/usr/bin/env python3
"""Make README.md from ledger.json.  build.py [--check]   Standard library only."""
import json,os,sys,collections
H=os.path.dirname(os.path.abspath(__file__)); d=json.load(open(os.path.join(H,'ledger.json'))); C=d['capabilities']; O=list(d['statuses'])
FIELDS=['definition','status','evaluation','baseline','test_distribution','evaluator','result','failure_rate','transfer','reproducibility','limitations','evidence']
for c in C:
    miss=[f for f in FIELDS if not c.get(f)] if c['status'] not in('OPEN',) else [f for f in ('definition','status','limitations') if not c.get(f)]
    assert not miss,(c['name'],miss); assert c['status'] in O
n=collections.Counter(c['status'] for c in C); ev=lambda c:', '.join(f"[{n}]({u})" for n,u in c.get('evidence',[])) or '-'
o=['<!-- Made by build.py from ledger.json. Edit the ledger, not this page. -->','# CAIN-42 capability ledger','',d['status_line'],'',d['summary'],'','## What the statuses mean','| Status | Meaning | Abilities |','|---|---|---:|']
o+=[f"| {k} | {v} | {n[k]} |" for k,v in d['statuses'].items()]+['','## What the language model does, and what CAIN adds','Every full comparison we have, rechecked on 17 December 2026 from the published records.','','| Test | Model alone | With CAIN | What CAIN added |','|---|---|---|---|']
o+=['| '+' | '.join(r)+' |' for r in d['attribution']]+['',d['attribution_note'],'','## Outside tests run with no language model','| Test | Solved | Evidence |','|---|---|---|']
o+=[f"| {a} | {b} | [{l}]({u}) |" for a,b,l,u in d['outside_tests']]+['','## The twenty abilities','| # | Ability | Status | Best evidence | Main limit |','|---:|---|---|---|---|']
o+=[f"| {i} | [{c['name']}](#{i}-{c['name'].lower().replace(' ','-').replace(',','')}) | {c['status']} | {c.get('result') or 'None'} | {c['limitations']} |" for i,c in enumerate(C,1)]+['','## Full records']
for i,c in enumerate(C,1):
    o+=['',f"### {i}. {c['name']}",f"**{c['status']}.** {c['definition']}",'']
    o+=[f"- **{f.replace('_',' ').capitalize()}:** {c[f]}" for f in FIELDS[2:-1] if c.get(f)]+[f"- **Evidence:** {ev(c)}"]
t='\n'.join(o)+'\n'; p=os.path.join(H,'README.md')
if '--check' in sys.argv: assert open(p).read()==t,'README.md is out of date'; print('capability ledger ok:',len(C),'abilities',dict(n))
else: open(p,'w').write(t); print('written',dict(n))
