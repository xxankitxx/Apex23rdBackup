import json,sys,collections
C=collections.Counter
for d in ('2026-12-23','2026-12-24'):
    n=C();size=C();sizes=C();runs=[];cur=None;minute=C();rec=C();state=C();why=C();lagd=[];sz=0;cols=C();worker=set();ages=C()
    f=open(f'data/evidence/{d}.jsonl','rb')
    for i,l in enumerate(f):
        o=json.loads(l);sz+=len(l)
        held=bool(o['trade']);h=o.get('halted');k=('held' if held else 'flat',bool(h))
        n[k]+=1;size[k]+=len(l)
        if i%40==0:
            for c,v in o.items():cols[c]+=len(json.dumps(v,separators=(',',':')))+len(c)+4
        if h:
            g=bool(o.get('guard'));n[k+('guard' if g else 'noguard',)]+=1
            if not g:
                rec[(o.get('recovery') or {}).get('why')]+=1
                state[json.dumps(o['recorder'])[:60]]+=1
                why[str(o['detail'][0][4])[:70]]+=1
                lagd.append(o['received']-o['at'])
                m=int((o['at']+19800)%86400//1800);minute[f'{m//2:02d}:{m%2*30:02d}']+=1
        run=(h and not o.get('guard'))
        if run:
            if cur and o['at']-cur[1]<=2.5:cur[1]=o['at']
            else:
                if cur:runs.append(cur)
                cur=[o['at'],o['at']]
        elif cur:runs.append(cur);cur=None
    if cur:runs.append(cur)
    print(d,sz,dict(n));print(' avg',{k:size[k]//n[k] for k in size})
    print(' rec',rec,'\n why',why,'\n min',dict(minute),'\n runs',len(runs),'longest',sorted((round(b-a) for a,b in runs),reverse=True)[:8])
    lagd.sort();print(' recv-at',lagd and [round(lagd[int(q*(len(lagd)-1))],2) for q in (0,.5,.9,.99,1)])
    print(' state',state.most_common(4))
    if d.endswith('24'):t=sum(cols.values());print(' cols',[(c,round(100*v/t,1)) for c,v in cols.most_common(14)])
