import sys,os,warnings; warnings.filterwarnings('ignore'); O='D:/ApexOptions/research/shadow30/agents/05_work'; os.chdir(O); sys.path[:0]=[O]
from lib import *
W='D:/ApexOptions/research/loss30/agents/05_work/'
F=pd.read_pickle('D:/ApexOptions/research/loss30/facts.pkl'); G=pd.read_pickle(W+'G.pkl'); R=F[F.book=='random_entry'].assign(kind='random'); G=pd.concat([G,R[R.day>='2026-10-29']]); G=G[G.day>='2026-10-29']
raw=pd.read_csv('raw.csv',usecols=['day','book','t_in','trigger_t','pb','lv_ahead','why'],low_memory=False); raw['q']=raw.t_in.round(2); G['q']=G.t_in.round(2)
G=G.merge(raw[['day','book','q','trigger_t','pb','lv_ahead']],on=['day','book','q'],how='left')
U=G.sort_values('book',key=lambda b:b!='t28_gap').drop_duplicates('trade')
def sellat(D,k,i,j):
    s=j+1
    while s<B.N-1 and not D.bid[k,s]>0: s+=1
    return (D.bid[k,s]/D.ask[k,i]-1)*100-B.FEES,s
def fill(D,k,i):       # filler exits: +10 / -7, best effort 14:45+ time end 15:00
    e=D.ltp[k,i]; j=i+1
    for j in range(i+1,max(i+2,22500)):
        p=D.ltp[k,j]
        if not p>0 or D.age[k,j]>5: continue
        r=100*(p/e-1)
        if r>=10 or r<=-7: break
    return sellat(D,k,i,j)
out=[]
for day,z in U.groupby('day'):
    M=Day2(day); D=M.D; S=D.spot; F5=(15*60-540)*60
    for r in z.itertuples():
        key=B.key(r)
        if key not in D.ix: continue
        k=D.ix[key]; d=1 if r.rr=='CE' else -1; i=D.sec(r.t_in); jx=D.sec(r.t_out); K=int(r.strike)
        t0=D.sec(r.trigger_t) if r.trigger_t==r.trigger_t else i-1; o=dict(trade=r.trade,day=day,kind=r.kind,cost=r.cost)
        # 1 fair price at the fill second
        g0=M.gr(k,K,r.rr,i-60); a=D.ask[k,i]
        if g0:
            dF=M.fwd(i-1)-M.fwd(i-61); o['lag']=100*((M.mid(k,i-60)+g0['delta']*dF+.5*g0['gamma']*dF*dF+g0['theta'])/a-1)
        # 4 decay
        g=M.gr(k,K,r.rr,t0); w=S[max(900,t0-1800):t0+1][::-60][::-1]; v=np.diff(w[np.isfinite(w)])
        if g and len(v)>=5: o['gate']=.5*g['gamma']*(v**2).mean()/abs(g['theta'])
        def rs(j0,q=False):    # rebuilt trade bought at second j0
            if r.kind=='filler': return fill(D,k,j0)
            if r.kind=='random': return None
            pb=J(r.pb) if r.kind=='pullback' else None
            x=run(D,k,j0,d,pb,J(r.lv_ahead) or [],r.dte==0,last=F5 if r.dte else 6*3600); return x[:2] if x else None
        if r.kind!='random':
            x=rs(i); o['re']=x[0] if x else np.nan
        if r.kind=='pullback':
            pb=J(r.pb); lowf=0
            for q in (3,6,10):
                ex=S[t0]; hit=None
                for j in range(t0,min(t0+600,20700)):
                    s=S[j]
                    if not s==s: continue
                    ex=min(ex,s) if d>0 else max(ex,s)
                    if (pb['ext_px']-ex)*d/pb['rng']>.80: break
                    if (s-ex)*d>=q: hit=j; break
                o[f'turn{q}']=rs(hit+1)[0] if hit and D.ask[k,hit+1]>0 else np.nan; o[f'turnw{q}']=hit-t0 if hit else np.nan
        if r.kind in('expiry','filler'):
            m=__import__('re').search(r'(?:high|low) ([\d.]+) and held',r.why); L=float(m[1]) if m else np.nan
            if L==L:
                for q in (5,15,30):
                    seg=(S[t0:t0+q+1]-L)*d; ok=np.nanmin(seg)>=-3 and seg[-1]>=0 and D.ask[k,t0+q+1]>0
                    o[f'hold{q}']=rs(t0+q+1)[0] if ok else np.nan
                for q in (4,6,8):
                    b=np.where((S[i+1:jx-1]-L)*d<=-q)[0]
                    if len(b): c,s=sellat(D,k,i,i+1+b[0]); o[f'lost{q}']=c
        # 6 buy again
        if r.kind!='random' and r.reason.startswith('STOP'):
            for j in range(jx+30,min(jx+1800,20700)):
                if (S[j]-S[i])*d>=0 and D.ask[k,j+1]>0:
                    x=rs(j+1); o['again_w']=(j-jx)/60; o['again']=x[0]; o['again_i']=j+1; o['again_j']=x[1]; break
        o['i'],o['j']=i,jx
        # 7 never-up cut
        bb=(D.bid[k,i:jx]/a-1)*100; p1=np.where(bb>=1)[0]; n1=p1[0] if len(p1) else 10**9
        for q in (4,6,8):
            b=np.where((D.ltp[k,i:jx-1]/D.ltp[k,i]-1)*100<=-q)[0]
            if len(b) and b[0]<n1: o[f'cut{q}']=sellat(D,k,i,i+b[0])[0]
        out.append(o)
pd.DataFrame(out).to_pickle(W+'V.pkl'); G.drop(columns=['q']).to_pickle(W+'G2.pkl'); V=pd.DataFrame(out); print(len(V),len(U)); print(V.groupby('kind').agg(['count','mean']).round(2).T.to_string()[:6000])
x=V.dropna(subset=['re']); print('rebuilt vs real',x.groupby('kind').apply(lambda q:pd.Series(dict(real=q.cost.mean(),re=q.re.mean(),corr=q.cost.corr(q.re)))).round(2).to_string())
