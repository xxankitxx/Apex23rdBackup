import json,glob,os,pickle
P={}
for p in sorted(glob.glob('D:/ApexOptions/data/paper/2026-??-??.json')):
    d=os.path.basename(p)[:10]; j=json.load(open(p,encoding='utf-8')); P[d]={}
    for k,v in j.items():
        if not isinstance(v,dict): continue
        P[d][k]=dict(n=len(v.get('trades') or []),cap=v.get('capital'),nop=sum(1 for t in v.get('trades') or [] if t.get('ret_pct') is None),
          pos=bool(v.get('pos')),p=v.get('p'),day=v.get('day'),
          tr=[(t.get('rr'),t.get('strike'),t.get('t_in'),t.get('t_out'),t.get('ret_pct'),t.get('reason'),t.get('src') or t.get('via')) for t in v.get('trades') or []])
    del j; print(d,len(P[d]),sum(x['n'] for x in P[d].values()),sum(x['nop'] for x in P[d].values()),[x for x in P[d] if P[d][x]['day']!=d][:3])
pickle.dump(P,open('pres.pkl','wb'))
