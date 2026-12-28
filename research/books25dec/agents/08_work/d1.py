"""Signs counted in losers and winners; recorded pb45 against bracket on the same entries; hand check; stop overshoot."""
import pickle,numpy as np,pandas as pd,sys,datetime as dt
sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B; from rules import *; from b1 import uniq
P=pickle.load(open('paths.pkl','rb')); T=B.trades()
def signs(b,sp,bs,gp):
    n=len(b); rb,pk=prep(b,sp); rs=np.fmax.accumulate(sp); t=np.arange(n); arm=int(np.argmax(rb>=5)); g=ma(gp,10); A=t>=arm; f=lambda m:first(m&A)
    return {'Nifty 5 off its best':f(rs-sp>=5),'Nifty 10 off its best':f(rs-sp>=10),'Nifty back at buying level':f(sp<=0),'no new best for 60 s':f(t-pk>=60),'no new best for 180 s':f(t-pk>=180),'3 points lost in 10 s':f(np.r_[np.zeros(10),b[:-10]-b[10:]]>=3),
     'sellers 60 % of size':f((ma(bs,30)<.4)),'future gives up 3 points':f((g[pk]-g>=3)),'premium 3 under same Nifty':r3(b,sp,bs,gp,3),'lower high and lower low (6)':r1(b,sp,bs,gp,6)}
for nm in ('apex_edge','others same exits'):
    R=[]
    for d,k,b,sp,bs,gp,n in P[nm]:
        if np.nanmax(b[:n+1])<5: continue
        s=signs(b[:n+1],sp[:n+1],bs[:n+1],gp[:n+1]); fin=b[n]-.3; R.append((fin,b,s,n))
    lo=[x for x in R if x[0]<=0]; wi=[x for x in R if x[0]>0]; print(f'\n{nm}: losers {len(lo)} winners {len(wi)}')
    for q in R[0][2]:
        l=[x for x in lo if x[2][q] is not None]; w=[x for x in wi if x[2][q] is not None]; a=l+w
        print(f"{q:30} losers {len(l):2}/{len(lo)} winners {len(w):2}/{len(wi)} | bid at the sign {np.mean([x[1][x[2][q]] for x in a]):+5.1f}, average end {np.mean([x[0] for x in a]):+5.1f} | sign before the final best in winners {sum(x[2][q]<np.nanargmax(x[1][:x[3]+1]) for x in w)}")
    fs={}
    for x in lo:
        c={q:v for q,v in x[2].items() if v is not None}; m=min(c,key=c.get); fs[m]=fs.get(m,0)+1
    print('first sign after +5 in losers:',fs)
    fs={}
    for x in wi:
        c={q:v for q,v in x[2].items() if v is not None}; m=min(c,key=c.get) if c else 'none'; fs[m]=fs.get(m,0)+1
    print('first sign after +5 in winners:',fs)
p,e=uniq(T[T.book=='spot_pb45']),uniq(T[T.book=='edge_bracket_only']); j=p.merge(e,on='k',suffixes=('_p','_e')); print('\nsame entries pb45 / bracket',len(j),'days',j.day_p.nunique(),'| pb45 mean',round(j.net_p.mean(),2),'lost',(j.net_p<=0).sum(),'| bracket mean',round(j.net_e.mean(),2),'lost',(j.net_e<=0).sum(),'| real',round(j.real_net_p.mean(),2),round(j.real_net_e.mean(),2))
dd=j.assign(g=j.net_e-j.net_p); q=dd.groupby('day_p').g.sum(); ds=sorted(q.index); print('bracket minus pb45: sum',round(dd.g.sum()),'odd',round(q[ds[::2]].sum()),'even',round(q[ds[1::2]].sum()),'days better/worse',(q>0).sum(),(q<0).sum()); hold=(j.hold_min_p.median(),j.hold_min_e.median()); print('hold',hold)
for bk in ('apex_edge','edge_bracket_only','spot_pb45','edge_gate_only','spot_dual_lvl','t28_fill','t28_gap','t28_cheap'):
    x=T[T.book==bk]; print(f"{bk:18} trades {len(x)} net {x.net.mean():+.2f} | up5 {(x.peak_bid>=5).sum()} lost {((x.peak_bid>=5)&(x.net<=0)).sum()} | up10 {(x.peak_bid>=10).sum()} lost {((x.peak_bid>=10)&(x.net<=0)).sum()} | up20 {(x.peak_bid>=20).sum()} lost {((x.peak_bid>=20)&(x.net<=0)).sum()}")
x=p[(p.peak_bid>=10)&(p.net<=0)].sort_values('peak_bid',ascending=False).head(8); print(x[['day','t_in','rr','strike','entry','peak_bid','t_peak','net','hold_min','reason']].assign(t_in=x.t_in.map(lambda t:dt.datetime.fromtimestamp(t).strftime('%H:%M:%S'))).to_string())
a=T[(T.book=='apex_edge')&T.reason.str.startswith('STOP')]; print('stops',len(a),'mean rule',a.ret.mean(),'worse than -11:',(a.ret<-11).sum(),'sum past -10',(a.ret+10).sum())
D=B.day('2026-12-14'); k=D.ix['NIFTY|OPT|2026-12-15|25850|CE']; i=int(D.base and T[(T.book=='apex_edge')&(T.day=='2026-12-14')&(T.strike==25850)].t_in.iloc[0]-D.base); pr=[q for q in P['apex_edge'] if q[0]=='2026-12-14'][0]
print('hand check', D.bid[k,i+515],D.bid[k,i+537],[(rn,v,fn(pr[2][:pr[6]],pr[3][:pr[6]],pr[4][:pr[6]],pr[5][:pr[6]],v)) for rn,(fn,vs) in RULES.items() for v in vs])
