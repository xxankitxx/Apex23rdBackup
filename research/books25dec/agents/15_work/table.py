import os; os.environ['APEX_PORT']='9850'; os.environ['APEX_SUMMIT_LIVE']='entry_plan_pressure'
import sys,pickle; sys.path.insert(0,'D:/ApexOptions')
import apex.config as C
P=pickle.load(open('pres.pkl','rb')); days=[d for d in sorted(P) if d>='2026-10-19']; last=days[-10:]
import json
V=C.VARIANTS; print(len(V),'configured; not in last file:',[b for b in V if b not in P[days[-1]]],'extra:',[b for b in P[days[-1]] if b not in V])
R={}
for b in V:
    pr=[d for d in days if b in P[d]]; n={d:P[d][b]['n'] for d in pr}
    L=[d for d in pr if d in last]; E=[d for d in pr if d not in last]
    td=[d for d in pr if n[d]]
    rl=sum(n[d] for d in L)/len(L) if L else None; re=sum(n[d] for d in E)/len(E) if E else None
    R[b]=dict(present=len(pr),since=pr[0] if pr else None,first=td[0] if td else None,last=td[-1] if td else None,n10=sum(n[d] for d in L),d10=sum(1 for d in L if n[d]),
      nE=sum(n[d] for d in E),dE=len(E),rl=rl,re=re,quiet=(not td) or rl==0 or (re and rl<re/3), miss=[d for d in days if pr and d>=pr[0] and d not in pr])
pickle.dump(R,open('table.pkl','wb'))
for b,r in R.items(): print(f"{b:24s} since {r['since']} first {r['first']} last {r['last']} n10 {r['n10']:4d}/{r['d10']}d earlier {r['nE']:4d}/{r['dE']}d rate {r['rl'] if r['rl'] is None else round(r['rl'],1)} vs {r['re'] if r['re'] is None else round(r['re'],1)} {'QUIET' if r['quiet'] else ''} {r['miss'] or ''}")
allb={b for d in days for b in P[d]}; 
print('stopped books:',{b:(min(d for d in days if b in P[d]),max(d for d in days if b in P[d])) for b in allb-set(V)})
