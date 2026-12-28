from simx import *
import warnings; warnings.filterwarnings('ignore'); pd.set_option('display.width',260); pd.set_option('display.max_columns',30)
J=pd.read_pickle('J.pkl').reset_index(); S=pd.read_pickle('s1.pkl'); hm=lambda t:pd.Timestamp(t,unit='s',tz='Asia/Kolkata').strftime('%H:%M:%S')
f=J[(J.book=='t28_fwd')&(J.per=='T')]; g=J[(J.book=='t28_gap')&(J.per=='T')]; P=[]; 
for r in f.itertuples():
    q=g[(g.day==r.day)&(g.rr==r.rr)&((g.t_in-r.t_in).abs()<=60)]
    if len(q): q=q.iloc[(q.t_in-r.t_in).abs().argmin()]; P.append((r.kind,r.day,r.t_in-q.t_in,r.cost,q.cost,r.ask/q.ask-1 if r.strike==q.strike else np.nan,r.cost-q.cost))
P=pd.DataFrame(P,columns='kind day lag fwd gap askdiff d'.split()); print(P.groupby('kind').agg(n=('d','size'),fwd=('fwd','mean'),gap=('gap','mean'),lag=('lag','median'),ask=('askdiff','mean'),better=('d',lambda v:(v>.3).sum()),worse=('d',lambda v:(v<-.3).sum())).round(3))
c=f[f.t_in>0]; 
# ret trades of the forward book: did the index itself break its 12-min range in the 5 min before?
n=[];
for d,x in f[f.kind=='ret'].groupby('day'):
    sp=B.day(d).spot
    for r in x.itertuples():
        i=B.day(d).sec(r.t_in); dr=1 if r.rr=='CE' else -1; ok=False; mx=-99
        for j in range(i-300,i+1):
            if j-720<901: continue
            w=sp[j-720:j-1]; l=np.nanmax(w) if dr>0 else np.nanmin(w); z=(sp[j]-l)*dr; mx=max(mx,z)
        n.append((d,r.cost,mx))
n=pd.DataFrame(n,columns='day cost run'.split()); n['z']=pd.cut(n.run,[-100,0,5,500]); print(n.groupby('z').cost.agg(['size','mean']).round(2),'day-wise odd/even',n[n.run<=5].groupby(n.day.isin(Q.L30[::2])).cost.agg(['size','mean']).round(2))
# filler trail: what the longer hold skips, and paired
SW=S.pivot(index='n',columns='set',values='s'); W=S.pivot(index='n',columns='set',values='net')
for p in 'TE':
  x=J[(J.book=='t28_core_fill')&(J.per==p)&(J.kind=='fill')]; a=W.loc[x.n,'ftrail'].values-W.loc[x.n,'f10/7'].values; o=x.day.isin(Q.L30[::2]).values; print('ftrail paired',p,a.mean().round(2),'odd',a[o].mean() if o.any() else 0,'even',a[~o].mean())
for b in ['t28_fill','t28_core_fill','t28_d46_fill']:
    x=J[(J.book==b)&(J.per=='T')]; k=x.kind=='fill'; y=Q.daily(x[k]); print(b,'fillers alone day avg',y.mean().round(2),'losing',(y<=0).sum(),'of',len(y),'gross/trade',x[k].ret.mean().round(2),'wo best2',((x[k].cost.sum()-x[k].cost.nlargest(2).sum())/(k.sum()-2)).round(2),'swing')
m=g.merge(J[(J.book=='t28_tt8')&(J.per=='T')],on=['day','rr','strike'],suffixes=('','_b')); m=m[(m.t_in-m.t_in_b).abs()<=3]; m['d']=m.cost_b-m.cost; print('tt8 day contributions',m.groupby('day').d.sum().round(1).sort_values().iloc[[0,1,2,-5,-4,-3,-2,-1]].to_dict())
def show(r):
    D=B.day(r.day); k=D.ix[B.key(r)]; i,j=D.sec(r.t_in),D.sec(r.t_out); s=D.bid[k,i:j+1]; q=int(np.nanargmax(s)); sp=D.spot
    print(r.day,r.book,r.kind,f"{r.strike:.0f}{r.rr}",hm(r.t_in),'->',hm(r.t_out),'entry',r.entry,'ask',D.ask[k,i],'best bid',round(float(s[q]),2),hm(r.t_in+q),'exit',r.exit,'bid',D.bid[k,j],'cost',r.cost,'| nifty',round(float(sp[i]),1),round(float(sp[i+q]),1),round(float(sp[j]),1),'| after 10 min bid',D.bid[k,min(j+600,B.N-2)],'|',r.reason[:60],'|',str(r.why_full)[:110])
print('--- tt8 saves'); 
for r in m.sort_values('d').iloc[[-1,-2,-3,0,1]].itertuples(): show(J[J.n==r.n].iloc[0]); show(J[J.n==r.n_b].iloc[0])
print('--- fwd worst day'); x=f[f.day=='2026-12-15']
for r in x.sort_values('t_in').itertuples(): show(r)
print('--- fillers 4 Dec, 13 Nov'); x=J[(J.book=='t28_fill')&(J.day.isin(['2026-12-04','2026-11-13']))&(J.kind=='fill')]
for r in x.itertuples(): show(r)
