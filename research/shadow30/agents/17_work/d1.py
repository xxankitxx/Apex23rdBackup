"""real live-book trades against random purchases, same day and exit rules (today's), ask in, bid out 1 s after the trigger.
random second 09:25-14:45 (apex) or 10:00:01-14:45 (orb), contract by the engine's delta rule, same expiry. side same / random."""
from lib17 import *
import pickle
rng=np.random.default_rng(17); T=pd.concat([Q.t30().assign(p='30'),Q.early().assign(p='16')]); NR=150
out=[]
for book in('apex_edge','spot_orb45'):
    X=T[T.book==book]
    for day,x in X.groupby('day'):
        D=B.day(day); w=D.spot[S(9,15):S(10,0)+1]; h,l=float(np.nanmax(w)),float(np.nanmin(w)); pool={}
        for d in(1,-1):
            v=[]; a=S(9,25) if book=='apex_edge' else S(10,0)+1; tries=0
            while len(v)<NR and tries<NR*3:
                tries+=1; i=int(rng.integers(a,S(14,45)))
                if D.age[D.ix[B.SPOT],i]>5: continue
                k=pick(D,i,'CE' if d>0 else 'PE')
                if k is None or not D.ask[D.ix[k],i+1]>0: continue
                if book=='apex_edge': c=edge_walk(D,k,i+1)[0]
                else:
                    # opposite edge only counts when the buy is on its right side
                    hh,ll=(h,l); s=D.spot[i+1]
                    if d>0: ll=min(l,s-60)
                    else: hh=max(h,s+60)
                    c=orb_walk(D,k,i+1,d,hh,ll)[0]
                if c==c: v.append((i,float(c)))
            pool[d]=v
        for r in x.itertuples():
            d=1 if r.rr=='CE' else -1; b=D.sec(r.t_in)
            own=edge_walk(D,B.key(r),b,entry=r.entry)[0] if book=='apex_edge' else orb_walk(D,B.key(r),b,d,h,l,entry=r.entry)[0]
            near=[c for i,c in pool[d] if abs(i-b)<=2700]
            out.append(dict(book=book,p=r.p,day=day,rec=r.cost,own=float(own),same=np.mean([c for _,c in pool[d]]) if pool[d] else np.nan,near=np.mean(near) if len(near)>=10 else np.nan,opp=np.mean([c for _,c in pool[-d]]) if pool[-d] else np.nan,n=len(pool[d]),beat=np.mean([c<own for _,c in pool[d]]) if pool[d] else np.nan))
O=pd.DataFrame(out); O['rand']=(O.same+O.opp)/2; pickle.dump(O,open('d1.pkl','wb'))
def bs(z,col):
    g=[v[col].values for _,v in z.groupby('day')]; q=[np.concatenate([g[j] for j in rng.integers(0,len(g),len(g))]).mean() for _ in range(4000)]; return np.percentile(q,[5,95]).round(2),round(float(np.mean(np.array(q)<=0)),3)
for book in('apex_edge','spot_orb45'):
    for p in('30','16','all','30 no 8 Dec'):
        z=O[(O.book==book)&((O.p==p[:2])|(p=='all'))]
        if 'no' in p: z=z[z.day!='2026-12-08']
        z=z.dropna(subset=['same','opp']).copy(); 
        print(book,p,'trades',len(z),'days',z.day.nunique(),'record',z.rec.mean().round(2),'lost',(z.rec<=0).sum(),'| todays exits',z.own.mean().round(2),'lost',(z.own<=0).sum(),'| random same side',z.same.mean().round(2),'either side',z.rand.mean().round(2),'other side',z.opp.mean().round(2),'beats share',z.beat.mean().round(2),'min n',z.n.min())
        for nm,a,b in(('rec-same','rec','same'),('rec-either','rec','rand'),('own-same','own','same'),('own-near45min','own','near')):
            y=z.dropna(subset=[b]).copy(); y['g']=y[a]-y[b]; dd=y.groupby('day').g.mean(); print('    ',nm,len(y),round(y.g.mean(),2),*bs(y,'g'),'days above',(dd>0).sum(),'of',len(dd))
