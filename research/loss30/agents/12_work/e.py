import sys,importlib.util; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']
sp=importlib.util.spec_from_file_location('l0','D:/ApexOptions/research/shadow30/agents/12_work/lib.py'); l0=importlib.util.module_from_spec(sp); sp.loader.exec_module(l0)
import numpy as np,pandas as pd; Q,lab,BK,END,FEES=l0.Q,l0.lab,l0.BK,l0.END,0.30
W0=l0.W; W='D:/ApexOptions/research/loss30/agents/12_work/'; rng=np.random.default_rng(5)
R=pd.read_csv(W0+'data/real.csv'); OUT=[]
def sell(bid,j):
    s=j+1
    while s<len(bid)-1 and not bid[s]>0: s+=1
    return bid[s]
def reason(L,i0,d,tp,sl,hold,sp):
    j=np.arange(i0+1,min(i0+int(hold)+1,END)); m=(L.f[j]-L.f[i0])*d; h=(m>=tp)|(m<=-sl)
    if sp==sp: h|=(L.f[j]-sp)*d<=0
    return int(j[np.argmax(h)]) if h.any() else min(i0+int(hold),END)
for d in Q.DAYS:
    L=lab(d); S=pd.read_csv(W0+f'data/sig_{d}.csv'); f=L.f
    str_={k:{s:np.sort(S.i[S.name.isin(v)&(S.dir==s)].values)+1 for s in(1,-1)} for k,v in dict(bl=['ctl_breadth','n06_lead'],flow=['ctl_flow','n01_rel'],turn=['ctl_mr','ctl_price_ind','n02_relax','n01_rev']).items()}
    str_['any']={s:np.sort(np.concatenate([str_[k][s] for k in('bl','flow','turn')])) for s in(1,-1)}
    real=d in Q.L30; X=[]
    if real:
        for b in BK:
            g=R[(R.day==d)&(R.book==b)]
            X+=[(b,0,int(r.i),r.dir,int(r.strike),r.tp,r.sl,r.hold,r.stop_px,min(int(r.io),END),r.delta,r.cost) for r in g.itertuples()]
    else:
        for b in BK:
            if b=='n01_ctl_price_ind': continue
            g=S[S.name==BK[b]].sort_values('i'); free=-1
            for r in g.itertuples():
                i=r.i+1
                if i<free or i>END-60: continue
                k=int(round(L.fwd[i]/50)*50); j=reason(L,i,r.dir,r.tp,r.sl,r.hold,r.stop_px); X.append((b,0,i,r.dir,k,r.tp,r.sl,r.hold,r.stop_px,j,np.nan,np.nan)); free=j+56
    n=len(X)
    for c in(1,2,3):
        for x in X[:n]:
            i=int(rng.integers(600,19800 if L.dte0 else END-400)); k=int(round(L.fwd[i]/50)*50); X.append((x[0],c,i,x[3],k,x[5],x[6],x[7],np.nan,-1,np.nan,np.nan))
    for b,c,i,s,k,tp,sl,hold,spx,io,dl,rc in X:
        if k not in L.K or i>END-60 or tp!=tp: continue
        bid,ask=L.q(k,s)
        if not(ask[i]>0 and bid[i]>0) or (c or not real) and not L.ok(i,ask): continue
        dl=abs(dl) if dl==dl else .55
        j=io if (real and not c) else reason(L,i,s,tp,sl,hold,spx); j=max(j,i+1); base=(sell(bid,j)/ask[i]-1)*100-FEES
        o=dict(day=d,book=b,rnd=c,i=i,io=j,dir=s,k=k,ask=ask[i],real=rc,base=base)
        m=(bid+ask)/2; i6=max(0,i-60); mv=m[i]-m[i6]; o['over60']=(mv-dl*(f[i]-f[i6])*s)/m[i]*100 if m[i6]>0 else np.nan
        o['mv60']=mv/m[i]*100 if m[i6]>0 else np.nan; w=f[max(0,i-300):i+1]; o['speed']=(w.max()-w.min())*dl/ask[i]*100
        for q in(.25,.5,1.):
            a=ask[i+1:min(j,i+31)]; h=(a>0)&(a<=ask[i]*(1-q/100)); o[f'lim{q}']=(sell(bid,j)/(ask[i]*(1-q/100))-1)*100-FEES if h.any() else np.nan
        for t in(60,120,180):
            z=(f[i+1:min(i+t+1,END)]-f[i])*s; h=z<=-10
            if h.any():
                a=i+2+int(np.argmax(h)); K=int(round(L.fwd[a]/50)*50)
                if K in L.K and a<END-60:
                    B2,A2=L.q(K,-s)
                    if A2[a]>0 and L.ok(a,A2): o[f'trap{t}']=(sell(B2,reason(L,a,-s,12,10,300,np.nan))/A2[a]-1)*100-FEES; o[f'ti{t}']=a
        for nme,z in str_.items():
            v=z[-s]; p=np.searchsorted(v,i,'right'); e=v[p] if p<len(v) else 10**9
            if nme!='turn': o['x'+nme]=(sell(bid,e)/ask[i]-1)*100-FEES if e<j else base
        for t in(20,40,60): o[f'dead{t}']=(sell(bid,i+t)/ask[i]-1)*100-FEES if i+t<j and (f[i+t]-f[i])*s<=0 else base
        OUT.append(o)
pd.DataFrame(OUT).to_pickle(W+'e.pkl'); D=pd.DataFrame(OUT); print(len(D)); r=D[(D.rnd==0)&D.real.notna()]; print('rebuilt vs saved cost',(r.base-r.real).abs().describe().round(3),r.base.mean(),r.real.mean())
