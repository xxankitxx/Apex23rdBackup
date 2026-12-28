from sim import *
import pickle
S,out,C=pickle.load(open('rules2.pkl','rb')); BK={'t12':'spot_dc12_t12','first':'spot_dc12_t12_first'}
def cat(i,n,b,ds): return pd.concat([out[(i,n,b,d)] for d in ds if (i,n,b,d) in out],ignore_index=True).assign(peak_bid=np.nan).astype(dict(cost=float,gross=float,i=int))
def cmp(o,n):
    a=o.set_index(['day','i']); b=n.set_index(['day','i']); g=a.index.difference(b.index); ad=b.index.difference(a.index); cm=a.index.intersection(b.index)
    rp=cm[(a.loc[cm].cost-b.loc[cm].cost).abs()>1e-6]; wl=(a.loc[g].cost>0).sum()+((a.loc[rp].cost>0)&(b.loc[rp].cost<=0)).sum(); sv=(a.loc[g].cost<=0).sum()+((a.loc[rp].cost<=0)&(b.loc[rp].cost>0)).sum()
    ch=pd.concat([pd.Series(1,index=g),pd.Series(1,index=ad),pd.Series(1,index=rp)]); return ch.groupby(level=0).sum() if len(ch) else ch,int(wl),int(sv),b.loc[ad]
rng=np.random.default_rng(3); rows=[];er=[];res={}
for idea,n,b,k in S:
    if idea[0]=='0':
        for w,ds in(('30',Q.L30),('16',Q.E16)):
            o=cat(idea,n,b,ds); print('BASE',b,w,Q.card(o),'gross',round(o.gross.mean(),2))
        continue
    for w,ds in(('30',Q.L30),('16',Q.E16)):
        o,x=cat('0 base','old',b,ds),cat(idea,n,b,ds); j=Q.judge(o,x); ch,wl,sv,ad=cmp(o,x); a=Q.daily(o); c=Q.daily(x)
        for d in ds: (rows if w=='30' else er).append((idea,n,BK[b],d,round(a.get(d,0),3),round(c.get(d,0),3),int(ch.get(d,0)) if len(ch) else 0))
        # same number of trades dropped at random
        p=''
        if len(x)<len(o):
            z=[(lambda q:Q.daily(q).reindex(a.index).fillna(0).mean()-a.mean())(o.iloc[np.sort(rng.permutation(len(o))[:len(x)])]) for _ in range(60)]; p=f"random drop gain {np.mean(z):+.1f}, rule beats {np.mean(np.array(z)<j['day_gain'])*100:.0f}%"
        res[(idea,n,b,w)]=j
        print(f"{idea:21}{n:12}{b:6}{w} trades {len(o)}>{len(x)} avg {o.cost.mean():+.2f}>{x.cost.mean():+.2f} gross {x.gross.mean():+.2f} day {a.mean():+.1f}>{c.reindex(a.index).fillna(0).mean():+.1f} losedays {j['old']['losing_days']}>{j['new'].get('losing_days',0)} gain {j['day_gain']:+.1f} {tuple(float(v) for v in j['range90'])} odd {j['odd']:+.1f} even {j['even']:+.1f} noBest {j['gain_without_best_day']:+.1f} chg {int(ch.sum()) if len(ch) else 0}/{len(ch)}d winLost {wl} losersGone {sv} added {len(ad)} avg {ad.cost.mean() if len(ad) else 0:+.2f} {p}")
H='idea,setting,book,day,old_day_pct,new_day_pct,changed_trades'.split(',')
pd.DataFrame(rows,columns=H).to_csv('rules.csv',index=False); pd.DataFrame(er,columns=H).to_csv('rules_early.csv',index=False)
print('\nadded trades only');
for (i,n,b,d) in []: pass
for idea,n in((i,n) for i,n,b,k in S if i[:2] in('6 ','7b','8 ')):
    for w,ds in(('30',Q.L30),('16',Q.E16)):
        x=cat(idea,n,'t12',ds); y=x[~x.ty.isin(['RETEST'])]; dd=y.day.map({d:q for q,d in enumerate(Q.L30+Q.E16)})%2; print(idea,n,w,len(y),'gross %.2f net %.2f odd %.2f even %.2f won %d best2out %.2f'%(y.gross.mean(),y.cost.mean(),y.cost[dd==0].mean(),y.cost[dd==1].mean(),(y.cost>0).sum(),(y.cost.sum()-y.cost.nlargest(2).sum())/max(1,len(y)-2)))
pickle.dump(res,open('res.pkl','wb'))
print('\nrandom seconds, same exits'); 
for w,ds in(('30',Q.L30),('16',Q.E16)): 
    c=C[C.day.isin(ds)]; dy=c.day.map({d:q for q,d in enumerate(ds)})%2; print(w,c.groupby('set').agg(n=('cost','size'),net=('cost','mean'),gross=('gross','mean'),hold=('hold','median')).round(2)); print(c.groupby(['set',dy]).cost.mean().unstack().round(2))
print('\npick on odd judge on even and reverse')
for idea in sorted({s[0] for s in S if s[0][0]!='0'}):
    for b in('t12','first'):
        k=[(n,res[(idea,n,b,'30')]) for i,n,bb,_ in S if i==idea and bb==b]
        if k: 
            a=max(k,key=lambda z:z[1]['odd']); c=max(k,key=lambda z:z[1]['even']); print(idea,b,'| odd picks',a[0],'even gives',float(a[1]['even']),'| even picks',c[0],'odd gives',float(c[1]['odd']))
