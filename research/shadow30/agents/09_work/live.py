"""Ideas 1,5,6,7 on the live trades of the 30 sessions (real trades, true prices). Writes rows for rules.csv."""
from lib import *
import re,csv,pickle
T=Q.t30(); DS=Q.L30; ROWS=[]; rng=np.random.default_rng(9)
clean=lambda j:{a:({q:(float(v) if not isinstance(v,(tuple,int)) else v) for q,v in b.items()} if isinstance(b,dict) else (tuple(map(float,b)) if isinstance(b,tuple) else float(b))) for a,b in j.items()}
def rec(idea,s,book,old,new,chg):
    a=Q.daily(old).reindex(DS).fillna(0); b=(Q.daily(new) if len(new) else pd.Series(dtype=float)).reindex(DS).fillna(0); c=pd.Series(chg).reindex(DS).fillna(0)
    for d in DS: ROWS.append((idea,s,book,d,round(a[d],3),round(b[d],3),int(c[d])))
def show(n,old,new):
    j=clean(Q.judge(old,new)); o,w=j['old'],j['new']; print(f"  {n}: trades {o['trades']}>{w['trades']} lost {o['lost']}>{w['lost']} | avg {o['avg']:+.2f}>{w['avg']:+.2f} | losing days {o['losing_days']}>{w['losing_days']} | day {o['day_avg']:+.2f}>{w['day_avg']:+.2f} gain {j['day_gain']:+.2f} {j['range90']} odd {j['odd']:+.2f} even {j['even']:+.2f} halves {j['first_half']:+.2f}/{j['second_half']:+.2f} no best day {j['gain_without_best_day']:+.2f} days +{j['days_better']:.0f} -{j['days_worse']:.0f}"); return j
def drop(idea,s,book,x,keep):
    x=x.sort_values('t_in'); k=np.asarray(keep); new=x[k]; g=x[~k]; j=show(f"{idea} {s}",x,new); rec(idea,s,book,x,new,g.groupby('day').size())
    v=x.cost.values; n=(~k).sum(); ds=x.day.values; ud=sorted(set(ds)); ix=[np.flatnonzero(ds==d) for d in ud]; f=1+v/100; base=np.array([f[q].prod() for q in ix]); r=[]
    for _ in range(1000):
        m=np.ones(len(v),bool); m[rng.choice(len(v),n,False)]=False; r.append(np.mean([ (f[q][m[q]].prod() if m[q].any() else 1)-b for q,b in zip(ix,base)])*100)
    print(f"      dropped {n}: losers {int((g.cost<=0).sum())} winners {int((g.cost>0).sum())} (of them +15 % or more: {int((g.cost>=15).sum())}), their avg {g.cost.mean():+.2f} on {g.day.nunique()} days | same number at random: day gain {np.mean(r):+.2f}, as good or better {np.mean(np.array(r)>=j['day_gain'])*100:.0f} %")
# 1 failed break
print('1 SQ-FAIL'); LV={'edge-5':lambda sg,w,e:e-sg*(1+5),'middle':lambda sg,w,e:e-sg*(1+w/2),'far edge':lambda sg,w,e:e-sg*(1+w)}
def early_exit(x,box,only=None):
    """add one exit to the trade as it was: earlier sale one second after the index line is touched"""
    out={s:[] for s in LV}
    for r in x.itertuples():
        D=B.day(r.day); k=D.ix[B.key(r)]; i,j=D.sec(r.t_in),D.sec(r.t_out); sp=pd.Series(D.spot[900:]).ffill().bfill().ewm(alpha=.2,adjust=False).mean().values; sg=1 if r.rr=='CE' else -1; e=sp[i-900]; w=box(r,D,sp,i)
        for s,f in LV.items():
            L=f(sg,w,e); h=np.flatnonzero((sp[i-899:j-901]-L)*sg<0); c=r.cost
            if len(h):
                q=i+1+h[0]+1
                while q<j and not D.bid[k,q]>0: q+=1
                if q<j: c=(D.bid[k,q]/D.ask[k,i]-1)*100-B.FEES
            out[s].append(c)
    return out
x=T[T.book=='sq_expand'].sort_values('t_in'); o=early_exit(x,lambda r,D,sp,i:float(re.search(r'box (\d+)',r.why)[1]))
for s,c in o.items():
    n=x.assign(cost=c); ch=(n.cost-x.cost).abs()>1e-9; show(s,x,n); rec('1 SQ-FAIL',s,'sq_expand',x,n,ch.groupby(x.day).sum()); print(f"      changed {ch.sum()} on {x[ch].day.nunique()} days; losers made smaller {int((ch&(x.cost<=0)&(n.cost>x.cost)).sum())}, winners cut {int((ch&(x.cost>0)&(n.cost<x.cost)).sum())}, winners turned to losses {int(((x.cost>0)&(n.cost<=0)).sum())}; changed avg {x[ch].cost.mean():+.2f} > {n[ch].cost.mean():+.2f}")
R=T[T.book=='random_entry'].sort_values('t_in'); o=early_exit(R,lambda r,D,sp,i:float(np.ptp(sp[max(0,i-900-960):max(1,i-960)])) if i>1000 else 30.)
for s,c in o.items(): show('control random_entry '+s,R,R.assign(cost=c))
# 5
print('5 CH-RENT'); x=T[T.book=='ch_break'].copy(); x['g']=x.why.str.extract(r'rent ([\d.]+)').astype(float)
print(x.groupby(pd.cut(x.g,[0,1.1,1.25,1.5,2,3,99])).cost.agg(['size','mean','sum']).round(2).to_string())
for s in (1.25,1.5,2.0): drop('5 CH-RENT',s,'ch_break',x,x.sort_values('t_in').g>=s)
# 6
print('6 ADV-REPEAT'); x=T[T.book=='adv_expand'].sort_values('t_in')
for s in (0,5,10):
    keep=[]; L={}; day=None
    for r in x.itertuples():
        if r.day!=day: day=r.day; L={}
        D=B.day(r.day); i,j=D.sec(r.t_in),D.sec(r.t_out); sg=1 if r.rr=='CE' else -1; sp=D.spot; ref=L.get(r.rr); ok=ref is None or sg*(sp[i]-ref)>=s; keep.append(ok)
        if ok:
            b=np.nanmax(sg*sp[i:j+1])*sg; L[r.rr]=b if r.cost<=0 else None
    drop('6 ADV-REPEAT',s,'adv_expand',x,keep)
print('6 control on ch_break-like random_entry (same rule):')
for s in (0,5,10):
    keep=[]; L={}; day=None
    for r in R.itertuples():
        if r.day!=day: day=r.day; L={}
        D=B.day(r.day); i,j=D.sec(r.t_in),D.sec(r.t_out); sg=1 if r.rr=='CE' else -1; sp=D.spot; ref=L.get(r.rr); ok=ref is None or sg*(sp[i]-ref)>=s; keep.append(ok)
        if ok: L[r.rr]=np.nanmax(sg*sp[i:j+1])*sg if r.cost<=0 else None
    show(f'random_entry {s}',R,R[np.array(keep)])
# 7
print('7 ADV-BOX'); a=[]
for r in x.itertuples():
    D=B.day(r.day); i=D.sec(r.t_in)-1; sp=pd.Series(D.spot[900:i+1]).ffill().bfill().ewm(alpha=.2,adjust=False).mean().values; r15,r5=np.ptp(sp[-900:]),np.ptp(sp[-300:]); a.append((r15,r5/max(r15,.01)))
a=np.array(a); drop('7 ADV-BOX','<=60','adv_expand',x,a[:,0]<=60); drop('7 ADV-BOX','<=48','adv_expand',x,a[:,0]<=48); drop('7 ADV-BOX','<=48 & <=.65','adv_expand',x,(a[:,0]<=48)&(a[:,1]<=.65))
pickle.dump(ROWS,open('rows_live.pkl','wb'))
# why adv_expand loses by day: compounding
v=x.cost; print('\nadv_expand: sum',round(v.sum(),1),'mean',round(v.mean(),2),'sd',round(v.std(),1),'half variance',round(v.var()/200,2),'mean log*100',round(np.log1p(v/100).mean()*100,2),'trades/day',round(len(v)/23,1))
for n,g in (('expiry',x[x.dte==0]),('other',x[x.dte>0])): d=Q.daily(g); print(n,len(g),'trades',g.day.nunique(),'days avg',round(g.cost.mean(),2),'before costs',round(g.ret.mean(),2),'day avg',round(d.mean(),1),'without best 2',round((g.cost.sum()-g.cost.nlargest(2).sum())/(len(g)-2),2))
x['prev']=x.groupby('day').cost.shift(1); x['nth']=x.groupby('day').cumcount()+1; print(x.groupby(pd.cut(x.nth,[0,3,6,10,15,40])).cost.agg(['size','mean','sum']).round(2)); print('after a loss',round(x[x.prev<=0].cost.mean(),2),(x.prev<=0).sum(),'after a win',round(x[x.prev>0].cost.mean(),2),(x.prev>0).sum()); print(x.nlargest(5,'cost')[['day','rr','strike','cost']])
old=x[x.why.str.contains('AEI 6')]; print('entries under the 70 threshold:',len(old),old.day.unique())
