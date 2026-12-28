import json,glob,os,pandas as pd
A="conductor conductor_sl conductor_wp60 conductor_d1 conductor_fd conductor_fo conductor_xs conductor_rt conductor_v1 conductor_candidate conductor_m conductor_g1 conductor_g2 conductor_g3 conductor_g4 conductor_f1 conductor_f2 conductor_f3 conductor_f4 conductor_f5 conductor_f6 conductor_ts conductor_alt".split()
R=[]
for a in A:
    for f in sorted(glob.glob(f'D:/ApexOptions/data/paper/{a}_2026-*.jsonl')):
        d=f[-16:-6]
        for l in open(f,encoding='utf8'):
            try:r=json.loads(l)
            except Exception: continue
            if r.get('event') in('flat','path'):continue
            R.append(dict(acct=a,day=d,**{k:r.get(k) for k in('t','time','event','book','rule','key','why','by','to','since','entry','exit','ret_pct','reason','tier')}))
x=pd.DataFrame(R); x.to_pickle('ev.pkl')
print(len(x)); print(x.pivot_table(index='acct',columns='event',values='t',aggfunc='count').fillna(0).astype(int).to_string())
o=x[(x.event=='entry')&(x.acct.isin(['conductor','conductor_m','conductor_v1','conductor_candidate','conductor_ts','conductor_alt','conductor_fo']))]
print(o.pivot_table(index='day',columns='acct',values='book',aggfunc=lambda v:' '.join(f'{k}:{n}' for k,n in v.value_counts().items())).fillna('').to_string())
