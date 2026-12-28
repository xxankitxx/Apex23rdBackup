"""Opening range, two years: B and C on the stored paths of books25dec/09 (book trades + same-side control buys). arg = file month"""
from core import *; H=R+'books25dec/agents/09_work/'; out=[]; f=sys.argv[1]
z=np.load(H+f'p_{f}.npz'); M=json.load(open(H+f'm_{f}.json')); sp={}
for n,r in enumerate(M):
    if r['day'] not in sp: sp[r['day']]=z['s'+r['day']].astype(float)
    S=sp[r['day']]; i=r['i']-1; d=r['d']; P=np.full(len(S),np.nan); p=z[f"p{r['off']}"].astype(float); a=r['i']-300; m=min(len(p),len(S)-a); P[a:a+m]=p[:m]; q=(P,P,P)
    hi,lo=r['H'],r['L']; far=lo if d>0 else hi; line=(hi if d>0 else lo) if r['kind']=='book' else S[i]-.05*d
    def X(b): return dict(far=far,line=line,tgt=next((v for v in r['lv'] if (v-S[b])*d>=15),None))
    o=play(q,S,i+1,d,'orb',X(i+1),.51)
    if o is None: continue
    x=dict(book='orb',kind=r['kind'],day=r['day'],n=n,i=i,d=d,**o)
    for T in(30,60,120,'N','60b'):
        t=sign_b(q,S,i,d,line,T); y=play(q,S,t+1,d,'orb',X(t+1),.51,False) if t else None; x[f'B{T}']=y['base'] if y else np.nan; x[f'dp{T}']=(P[t+1]/P[i+1]-1)*100 if y else np.nan
    out.append(x)
x=pd.DataFrame(out); x.to_pickle(R+f'ui30/doc194/13_work/ho_{f}.pkl'); print(f,x.groupby('kind').base.agg(['size','mean',lambda v:(v<=0).sum()]),flush=True)
