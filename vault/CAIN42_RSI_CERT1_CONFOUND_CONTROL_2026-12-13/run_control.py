"""Post-hoc confound control: DECIDE-1 narrow check set WITH a revision budget.

The sealed study's PRIOR arm disables the post-expansion revision budget, while declared-domain
arms enable it. This control gives the narrow check set the same revision budget, to test whether
the replicated PRIOR-vs-declared-domain gap is due to probe coverage or to labels.
"""
import sys, json, statistics as st, random
sys.path.insert(0, '/root/cain-studio-platform')
from cain.meta_evo_v10 import query_or_invent as D
from cain.meta_evo_v10 import separating_certificate as S

P = '/root/cain-studio-platform/CAIN42_RSI_CERT1_SEPARATING_CERTIFICATE_2026-12-13/CERT1_RESULTS.json'
seeds = json.load(open(P))['test_seeds']


def evaluate_prior_rev(task, seed, budget=4, revision=4):
    rng = random.Random(f"cert1|PRIOR|0|{seed}|{task['kind']}|{task['name']}")
    space = list(S.BASE); ops = 0; expanded = False; cur = budget
    def check_for(sp):
        return task['check']
    members = D.fit(space, task['visible']); ops += len(space)*len(task['visible'])
    check = check_for(space)
    if not members:
        space = list(S.UNION); expanded = True
        members = D.fit(space, task['visible']); ops += len(space)*len(task['visible'])
        check = check_for(space); cur = budget + revision
    labels, hist = 0, []
    def ncls():
        return S.behaviour_classes(space, members, check)
    while labels < cur and ncls() != 1:
        if not members:
            if not expanded:
                space = list(S.UNION); expanded = True
                members = D.fit(space, task['visible']); ops += len(space)*len(task['visible'])
                check = check_for(space); cur = labels + revision; continue
            break
        j = D.elim_choose(space, members, check, task['pool'], rng)
        t = 0
        while str(j) in hist and t < len(task['pool']):
            j = (j+1) % len(task['pool']); t += 1
        hist.append(str(j)); y = task['fn'](task['pool'][j]); ops += len(members)+1
        members = [m for m in members if D.safe(space[m][1], task['pool'][j]) == y]; labels += 1
    ident = bool(members) and ncls() == 1
    correct = bool(ident and all(D.safe(space[members[0]][1], x) == y for x, y in task['hidden']))
    return dict(identified=ident, correct=correct, false_commit=bool(ident and not correct),
                labels=labels, ops=ops, expanded=expanded)


if __name__ == '__main__':
    for kind in ("MASQUERADE", "AMBIGUOUS_IN_BASE"):
        rows = [evaluate_prior_rev(D.build_task(kind, s*100+i), s)
                for s in seeds for i in range(32)]
        print(kind, "PRIOR+revision false", sum(r['false_commit'] for r in rows), "/", len(rows),
              "solve", round(st.fmean(r['correct'] for r in rows), 4),
              "labels", round(st.fmean(r['labels'] for r in rows), 2))
