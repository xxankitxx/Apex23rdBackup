import json,sys
from collections import Counter as C
import statistics as st
for day in ('2026-12-24','2026-12-23'):
    R=[json.loads(l) for l in open(f'held_{day}.jsonl',encoding='utf8')]
    print('=====',day,len(R))
    ok=[r for r in R if r['contract'][2]]
    g=[r for r in ok if r['reading'][2] is not None]
    print('qty ok',len(ok),'graded',len(g))
    print('verdict ok',C(r['v'].get('exit_verdict') for r in ok)); print('verdict graded',C(r['v'].get('exit_verdict') for r in g))
    print('graded top_units?',C((r['v'].get('exit_verdict'),r['v'].get('exit_source'),r['v'].get('top_units') is not None,r['v'].get('depth_short')) for r in g))
    print('ungraded',C((r['v'].get('exit_verdict'),r['v'].get('exit_source')) for r in ok if r['reading'][2] is None))
    he=lambda r:(r.get('heldExit') or {})
    print('graded no netRs',sum(he(r).get('netRs') is None for r in g),'joint',C((r['v'].get('exit_verdict'),he(r).get('netRs') is not None) for r in g))
    print('why',C(((r['prices'] or [[None]*9])[0][8],r['v'].get('exit_verdict')) for r in g).most_common(25))
    print('dial exit',C(' '.join((r['dials'] or ['','',''])[2].split()[:6]) if r['dials'] else None for r in g if r['v'].get('exit_verdict')=='unknown').most_common(6))
    # runs without a verdict that prices all
    good=lambda r:r['v'].get('exit_verdict') in('top','sweep')
    by={}
    for r in ok: by.setdefault(r['trade'][1],[]).append(r)
    for t,x in by.items():
        runs=[];s=None;last=x[0]['at']
        ages=[]; lg=None
        for r in x:
            if good(r):
                if s is not None: runs.append(r['at']-s); s=None
                lg=r['at']
            else:
                if s is None: s=lg or r['at']
            if lg: ages.append(r['at']-lg)
        runs.sort()
        print(r['contract'],len(x),'good',sum(map(good,x)),'net',sum(he(q).get('netRs') is not None for q in x),'runs',len(runs),'med',runs and round(st.median(runs),1),'p90',runs and round(runs[int(.9*len(runs))],1),'max',runs and round(runs[-1],1),'last-good age<=3:',sum(a<=3 for a in ages),'<=10',sum(a<=10 for a in ages),'<=30',sum(a<=30 for a in ages),'first good after fill',round(next((q['at'] for q in x if good(q)),0)-t,1))
    qa=[r['at']-he(r)['depthAt'] for r in ok if he(r).get('depthAt')]
    qq=[r['at']-he(r)['quoteAt'] for r in ok if he(r).get('quoteAt')]
    qa.sort();qq.sort()
    if qa: print('depth age med/p90/max',[round(qa[int(k*(len(qa)-1))],2) for k in(.1,.5,.9,.99,1)],'quote',[round(qq[int(k*(len(qq)-1))],2) for k in(.1,.5,.9,.99,1)])
    print('top share when unknown',[ (r['v']['top_units'],r['v']['qty']) for r in g if r['v'].get('exit_verdict')=='unknown'][::200])
    print([(r['contract'],r['v'],r['dials']) for r in ok if r['v'].get('exit_verdict')=='short'][:2])
