import sys,json,glob,os,collections; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L, pandas as pd, numpy as np
P='D:/ApexOptions/data/paper/'; S=set(L.ALL); R=[]; K=collections.Counter()
for f in glob.glob(P+'conductor*_20*.jsonl')+glob.glob(P+'trial*_20*.jsonl'):
    n=os.path.basename(f)[:-6]; a,d=n[:-11],n[-10:]
    if d not in S: continue
    for l in open(f,encoding='utf8',errors='ignore'):
        if '"flat"' in l[:90]: continue
        try: e=json.loads(l)
        except Exception: continue
        K[e.get('event')]+=1
        if e.get('event') in('entry','exit','occupied','rule_block','lost_priority','takeover','lapsed','owner'):
            R.append((a,d,e['t'],e['event'],e.get('book'),e.get('key'),str(e.get('why') or e.get('reason') or e.get('rule'))[:130],e.get('fill_delay_s'),e.get('entry') or e.get('exit')))
E=pd.DataFrame(R,columns='acct day t event book key why delay price'.split()); E.to_pickle('ev.pkl')
print(K); print(E.acct.nunique(),len(E)); print(E.groupby('event').size())
r=pd.read_pickle('D:/ApexOptions/research/shadow30/agents/15_work/raw.pkl'); print(r.columns.tolist(),len(r)); print(r[r.book.str.startswith(('conductor','trial'))].iloc[-3:].T)
F=L.facts(); print(F.columns.tolist()); A=F[F.book.str.startswith(('conductor','trial'))]; print(A.book.nunique()); g=A.groupby('book').agg(n=('cost','size'),d0=('day','min'),d1=('day','max'),nd=('day','nunique')); print(g.to_string())
print(E[E.event=='lapsed'].head(3).to_string()); print(E[E.event.isin(['lost_priority','takeover'])].head(4).to_string())
j=E.groupby('acct').day.agg(['min','nunique']); print(j.T.to_string())
