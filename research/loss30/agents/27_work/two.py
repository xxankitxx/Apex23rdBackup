import sys;sys.path[:0]=['D:/ApexOptions/research/loss30/agents/27_work']
import os,json,pickle,sqlite3,numpy as np,pandas as pd
from eng import *
W='D:/ApexOptions/research/loss30/agents/27_work/'; part=int(sys.argv[1]); rng=np.random.default_rng(270+part)
h=[]
for p in (0,1,2): h+=pickle.load(open(W+f'diag{p}.pkl','rb'))[1]
H=pd.DataFrame(h,columns='exp off hs mid'.split()).groupby(['exp','off']).hs.mean()
con=sqlite3.connect("file:D:/ClaudeCodeImproved/mythos/data/history/history.db?mode=ro&immutable=1",uri=True); EXP=dict(con.execute("select day,expiry from expiries"))
SG={}
def add(b,d,ti,to,rr,K): SG.setdefault(d,{}).setdefault(b,[]).append((ti,to,1 if rr in('CE',1) else -1,K))
def mn(t): return int(t[:2])*60+int(t[3:5])-555
S1='D:/ApexOptions/research/shadow30/agents/'
for l in open(S1+'01_work/hist.jsonl'):
    x=json.loads(l)
    for b,n in (('apex_edge','apex_edge'),('spot_dc12_t12','spot_dc12_t12'),('spot_dual','spot_dual'),('spot_pb45','spot_pb45'),('random_entry','R|bracket')):
        for t in x['c'].get(n,[]): add(b,x['day'],t[0]//60+1,t[1]//60+1,t[2],t[3])
T=pd.read_csv('D:/ApexOptions/research/live23dec/M/trades_hist2.csv')
for r in T[(T['mode']=='path')&(T.book=='spot_orb45')].itertuples(): add('orb_right',r.day,mn(r.time_in)+1,mn(r.time_out)+1,r.side,float(r.strike))
for m in ('exp','norm'):
    for d,a,s,c,q in pickle.load(open(W+f'c9y_{m}.pkl','rb')): add('c20_9y',d,a+1,min(q+1,374),s,None)
t=pd.read_csv(S1+'05_work/two.csv'); t=t[t.idea=='base']; print(t.side.unique())
days=sorted(d for d in SG if d<'2026-10-17')[part::5]; rows=[]; DG=[]; miss={}; NB=375
def arr(rs):
    a=np.full(NB,np.nan)
    for ts,o in rs:
        m=int(ts[11:13])*60+int(ts[14:16])-555
        if 0<=m<NB: a[m]=o
    return a
def ff(a):
    i=np.where(np.isfinite(a),np.arange(len(a)),0); np.maximum.accumulate(i,out=i); return a[i]
for d in days:
    w=(d+" 09:15",d+" 15:30"); sp=arr(con.execute("select ts,o from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts between ? and ?",w))
    if np.isfinite(sp).sum()<300: continue
    sp=ff(sp); O={}
    for k,r,ts,o in con.execute("select strike,right,ts,o from bars where kind='opt' and expiry=? and interval='1minute' and ts between ? and ?",(EXP[d],*w)):
        m=int(ts[11:13])*60+int(ts[14:16])-555
        if 0<=m<NB: O.setdefault((k,r),np.full(NB,np.nan))[m]=o
    if not O: continue
    ks=[k for k,_ in O]; Ks=np.arange(min(ks),max(ks)+1,50.); exp=EXP[d]==d; M=np.full((NB,len(Ks),2),np.nan)
    for (k,r),a in O.items():
        if np.isfinite(a).sum()>200: M[:,int((k-Ks[0])//50),0 if r=='call' else 1]=ff(a)
    off=Ks[None,:]-sp[:,None]; xs=np.arange(-400,401,50); hh=np.array([H[(exp,x)] for x in xs]); hs=np.stack([np.interp(off,xs,hh),np.interp(-off,xs,hh)],2); B=np.maximum(M-hs,.05); A=M+hs; B[~np.isfinite(M)]=np.nan; P=(B,A,sp,Ks)
    for b,v in SG[d].items():
        v=sorted(v,key=lambda x:x[0]); ti=np.array([x[0] for x in v]); to=np.array([x[1] for x in v]); s=np.array([x[2] for x in v]); ok=(ti<370)&(to<=374); ti,to,s=ti[ok],np.maximum(to[ok],ti[ok]),s[ok]
        if not len(ti): continue
        at=np.round(sp[ti]/50)*50; K=np.array([x[3] if x[3] is not None else np.nan for x in v],float)[ok]
        K=np.where(np.isfinite(K),K,np.round(sp[np.maximum(ti-1,0)]/50)*50-s*50); of=(K-at)*s
        j=np.clip(np.round((K-Ks[0])/50).astype(int),0,len(Ks)-1); r=np.where(s>0,0,1); x0,x1,y0,y1=M[ti,j,r],M[to,j,r],M[ti,j,1-r],M[to,j,1-r]; DG+=[(d,b,exp,*v) for v in zip(100*((x1-x0)-(y1-y0))/2/x0,100*((x1-x0)+(y1-y0))/2/x0,-100*(hs[ti,j,r]+hs[to,j,r])/x0,to-ti,(sp[to]-sp[ti])*s)]
        for (i,x) in SET+HOLD:
            if i in BASE: k,xo=chain(ti,to,x,60,0); bi,bx=BASE[i]
            else: k,xo=np.arange(len(ti)),to; bi,bx=i,x
            if not len(k): continue
            for kind,nd in (('real',1),('rand',2)):
                for w_ in range(nd):
                    if kind=='real': a,z,kk=ti[k],xo,K[k]
                    else: hl=xo-ti[k]; a=(5+rng.random(len(k))*np.maximum(340-hl,1)).astype(int); z=np.minimum(a+hl,374); kk=np.round(sp[a]/50)*50+of[k]*s[k]
                    g=price(P,bi,bx,a,z,s[k],kk,exp)
                    for n in range(len(k)): rows.append((d,b,i,x,kind,w_,exp,a[n],z[n],s[k][n],*(float(v[n]) for v in g[:5]),g[5]))
pickle.dump(DG,open(W+f'dg2_{part}.pkl','wb'))
R=pd.DataFrame(rows,columns='day book idea x kind draw exp ti to s gross money kind_money bv sv n'.split())
for c in ('gross','money','kind_money','bv','sv'): R[c]=R[c].astype('float32')
for c in ('day','book','idea','kind'): R[c]=R[c].astype('category')
R['x']=R.x.astype(str).astype('category'); R.to_pickle(W+f'two{part}.pkl')
q=R[(R.kind=='real')]; q=q.assign(cost=100*q.gross/q.money-.3,miss=q.gross.isna()); print(len(days)); print(q.groupby(['book','idea','x'],observed=True).agg(n=('cost','size'),miss=('miss','mean'),cost=('cost','mean')).unstack(['idea','x']).loc[:,(slice(None),['0','A','D'])].round(2).to_string())
