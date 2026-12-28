"""Straight share of each book on its own buys and on matched random buys, both sold with the book's own second-by-second chance of selling."""
import sys, glob; sys.path[:0]=['D:/ApexOptions/research/loss30','D:/ApexOptions/research/loss30/agents/16_work']; import tools as L, ext, numpy as np, pandas as pd
W='D:/ApexOptions/research/loss30/agents/16_work/'; per=sys.argv[1]; DS=L.L30 if per=='last30' else L.E16
E=pd.concat([pd.read_pickle(f)[['day','trade','rnd','i','rr','strike','expiry','c1','p1','c2','p2']] for f in sorted(glob.glob(W+'ev_*.pkl'))]); E=E[E.day.isin(DS)].reset_index(drop=True)
assert (len(E)%5==0) and (E.trade.values[::5]==E.trade.values[4::5]).all() and (E.rnd.values.reshape(-1,5)==np.arange(5)).all()
S1=((E.c1<=0)&(E.p1<1)).values.astype(float); S=1080; RB=[-15,-10,-7,-5,-3,-1,.3001,1,3,5,10,20]; PB=[1,5,10]; tb=np.digitize(np.arange(S)*5+5,[30,60,180,300,600,1200,1800]); NR,NP,NT=13,4,8
X=np.zeros((len(E),S),np.uint16)
for d,g in E.groupby('day'):
    D=ext.day(d); k=np.array([D.ix[f'NIFTY|OPT|{e}|{int(s)}|{r}'] for e,s,r in zip(g.expiry,g.strike,g.rr)]); i=g.i.values; ask=D.ask[k,i]
    j=np.minimum(i[:,None]+5+5*np.arange(S),24599); r=(D.bid[k[:,None],j]/ask[:,None]-1)*100; r=np.nan_to_num(r,nan=0); p=np.maximum.accumulate(r,1)
    x=np.digitize(r,RB)*NP+np.digitize(p,PB); X[g.index.values]=(x*NT+tb[None,:]+(NR*NP*NT)*(g.expiry.values==d)[:,None]).astype(np.uint16)
C=2*NR*NP*NT; rb=(np.arange(C)//NT%(NR*NP))//NP; pb=(np.arange(C)//NT%(NR*NP))%NP; LOSS=rb<=6; STR=LOSS&(pb==0)
F=L.facts(); F=F[F.day.isin(DS)]; row=pd.Series(np.arange(0,len(E),5),index=E.trade.values[::5]); F=F[F.trade.isin(row.index)]; F=F.assign(row=row[F.trade].values,st=np.clip(((F.t_out-F.t_in)//5).astype(int)-0,0,S-1))
def counts(f):
    n=np.zeros(C);e=np.zeros(C)
    for a,s in zip(f.row.values,f.st.values): n+=np.bincount(X[a,:s+1],minlength=C); e[X[a,s]]+=1
    return n,e
U=F.drop_duplicates('trade'); cn={b:counts(f) for b,f in F.groupby('book')}; n0=sum(v[0] for v in cn.values()); e0=sum(v[1] for v in cn.values()); hp=(e0+.01)/(n0+1)
def run(rows,h):
    q=h[X[rows]]; q[:,-1]=1; surv=np.cumprod(1-q,1); surv=np.concatenate([np.ones((len(rows),1)),surv[:,:-1]],1); f=surv*q; x=X[rows]; return (f*STR[x]).sum(1),(f*LOSS[x]).sum(1)
out=[];allr=[]
for b,f in F.groupby('book'):
    if len(f)<20: continue
    n,e=cn[b]; h=np.clip((e+20*hp)/(n+20),0,1); own=run(f.row.values,h); rn=[run(f.row.values+m,h) for m in (1,4)]; op=run(f.row.values+3,h)
    g=pd.DataFrame(dict(day=f.day.values,exp=(f.expiry==f.day).values,real=(f.how=='STRAIGHT').values,lost=(f.cost<=0).values,own=own[0],ownl=own[1],rnd=np.mean([x[0] for x in rn],0),rndl=np.mean([x[1] for x in rn],0),opp=op[0],st1=S1[f.row.values],st1c=(S1[f.row.values+1]+S1[f.row.values+4])/2,trade=f.trade.values)); g['book']=b; allr.append(g)
    z=g.assign(d=g.own-g.rnd,dr=g.real-g.rnd).groupby('day').agg(s=('d','sum'),n=('d','size')); r=np.random.default_rng(1); ix=r.integers(0,len(z),(2000,len(z))); q=z.s.values[ix].sum(1)/z.n.values[ix].sum(1)
    out.append(dict(book=b,trades=len(f),days=len(z),real=100*g.real.mean(),own_sim=100*g.own.mean(),random=100*g.rnd.mean(),diff=100*(g.own-g.rnd).mean(),opposite=100*g.opp.mean(),plain=100*g.st1.mean(),plain_coin=100*g.st1c.mean(),lo=100*np.percentile(q,5),hi=100*np.percentile(q,95),lo99=100*np.percentile(q,.5),hi99=100*np.percentile(q,99.5),lost_real=100*g.lost.mean(),lost_own=100*g.ownl.mean(),lost_random=100*g.rndl.mean()))
O=pd.DataFrame(out).round(1).sort_values('diff'); O.to_csv(W+f'base_{per}.csv',index=False); print(O.to_string())
A=pd.concat(allr); A.to_pickle(W+f'haz_{per}.pkl'); D1=A.drop_duplicates('trade')
for nm,g in (('all distinct',D1),('expiry',D1[D1.exp]),('other days',D1[~D1.exp])): print(nm,len(g),(g[['real','own','rnd','lost','ownl','rndl','opp','st1','st1c']].astype(float).mean()*100).round(1).to_dict())
z=D1.assign(d=D1.own-D1.rnd).groupby('day').d.mean()*100; print('days own worse than random',(z>0).sum(),'of',len(z),z.round(1).to_dict())
