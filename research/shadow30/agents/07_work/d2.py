from lib import *
T=Q.t30(); Y=T[T.book=='c20_9y']
print('sum of trades',Y.cost.sum().round(1)); print(Y.nlargest(12,'cost')[['day','rr','strike','t_in','entry','exit','cost','ret','reason','dte']].assign(t=lambda d:d.t_in.map(hm)).to_string())
s=Y.groupby(['dte']).cost.agg(['size','mean','sum']); print(s)
for z,n in((Y[Y.dte==0],'exp'),(Y[Y.dte>0],'norm')):
    print(n); g=z.groupby('reason'); print(pd.DataFrame(dict(n=g.size(),lost=g.cost.apply(lambda v:(v<=0).sum()),mean=g.cost.mean(),sum=g.cost.sum(),peak=g.peak_bid.median(),hold=g.hold_min.median())).round(2).to_string())
    l=z[z.cost<=0]; print('losers: never up 3 %',(l.peak_bid<3).sum(),'3-8',((l.peak_bid>=3)&(l.peak_bid<8)).sum(),'8-15',((l.peak_bid>=8)&(l.peak_bid<15)).sum(),'>=15',(l.peak_bid>=15).sum(),'of',len(l))
d=Q.daily(Y); print('day avg',d.mean(),'without 17 Nov',d.drop('2026-11-17').mean(),'without 17 Nov,1 Dec',d.drop(['2026-11-17','2026-12-01']).mean())
ed=Y[Y.dte==0].day.unique(); print('normal-day avg',d.drop(ed).mean(),'exp',d[ed].round(1).to_dict())
for a,b in (('2026-11-12','2026-11-20'),('2026-11-23','2026-12-24')): x=Y[(Y.day>=a)&(Y.day<=b)]; print(a,b,Q.card(x))
# overlap in entries
for b in FAM:
    if b=='c20_9y': continue
    x=T[T.book==b]; n=0;same=0;dx=0;ex=[];pairs=[]
    for r in x.itertuples():
        m=Y[(Y.day==r.day)&(Y.rr==r.rr)&(Y.strike==r.strike)&((Y.t_in-r.t_in).abs()<=5)]
        if len(m): n+=1; q=m.iloc[0]; pairs.append((r.cost,q.cost,r.dte)); 
        else: ex.append((r.cost,r.dte))
    p=np.array(pairs); e=np.array(ex) if ex else np.zeros((0,2)); my=Y[[not ((x.day==r.day)&(x.rr==r.rr)&(x.strike==r.strike)&((x.t_in-r.t_in).abs()<=5)).any() for r in Y.itertuples()]]
    E0=p[:,2]==0
    print(b,'shared',n,'of',len(x),'| shared exp: it %.2f c20_9y %.2f sums %.0f/%.0f'%(p[E0,0].mean(),p[E0,1].mean(),p[E0,0].sum(),p[E0,1].sum()),'| shared norm it %.2f y %.2f'%((p[~E0,0].mean(),p[~E0,1].mean()) if (~E0).any() else (0,0)),'| only it exp n%d %.2f norm n%d %.2f'%((e[:,1]==0).sum(),e[e[:,1]==0,0].mean() if len(e) else 0,(e[:,1]>0).sum(),e[e[:,1]>0,0].mean() if len(e) else 0),'| only y n%d %.2f'%(len(my),my.cost.mean() if len(my) else 0))
for b in ('c20_9e','c20_9h','c20_9t'):
    x=T[(T.book==b)&(T.dte==0)]; g=x.groupby('reason'); print(b); print(pd.DataFrame(dict(n=g.size(),mean=g.cost.mean(),sum=g.cost.sum())).round(2).to_string())
for d in ('2026-11-17','2026-11-23','2026-12-01','2026-12-08','2026-12-15','2026-12-22'):
    D=B.day(d); s=D.spot; print(d,'contracts',[k.split('|',3)[3] for k in D.keys if '|OPT|' in k and k.split('|')[2]==d], 'spot open %.0f hi %.0f lo %.0f last %.0f'%(s[960],np.nanmax(s[900:23400]),np.nanmin(s[900:23400]),s[23300]))
    print(Y[Y.day==d][['rr','strike','entry','cost','reason','hold_min','peak_bid']].assign(t=Y.t_in.map(hm)).to_string(header=False))
