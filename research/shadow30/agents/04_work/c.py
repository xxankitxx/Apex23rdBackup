"""Idea C: buy back when the level the book sold at is passed after all. Own entries of the book, busy rule respected."""
import sys; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']
from sets import *
R=raw(['spot_dual_lvl','lvl_trail']); R=R[R.t_out.notna()&R.day.isin(B.days())].sort_values(['day','t_in']); out=[]
for (day,bk),g in R.groupby(['day','book']):
    D=B.day(day); sp=spot(day); p=LVL if bk=='spot_dual_lvl' else LT; own=[r for r in g.itertuples() if r.key in D.ix]
    for T in(0,10,20,30,'c10','c20','c30'):
        win=0 if T==0 else int(str(T).strip('c'))*60; ctl=str(T)[0]=='c'; rng=np.random.default_rng(int(day.replace('-',''))+win); busy=-1; tr=[]
        for n,r in enumerate(own):
            i=D.sec(r.t_in); d=1 if r.rr=='CE' else -1; k=D.ix[r.key]
            if i<=busy: continue
            v=(D.bid[k,D.sec(r.t_out)]/D.ask[k,i]-1)*100-.3; tr.append((r.t_in,v,'own')); j=D.sec(r.t_out); busy=j; rs=r.reason; lvs=[tuple(a) for a in r.lv_ahead]; nx=D.sec(own[n+1].t_in) if n+1<len(own) else 10**9
            m=re.match(r'BOOK at .*? ([\d.]+) \(best',rs)
            if not(win and m): continue
            L=float(m[1]); end=min(j+win,(14*60+45-540)*60,nx)
            if end<=j+3: continue
            hit=np.flatnonzero((sp[j+1:end]-L)*d>=5)
            if ctl: q=j+1+int(rng.integers(0,end-j-2))
            elif len(hit): q=j+1+int(hit[0])
            else: continue
            i2=q+1
            if not D.ask[k,i2]>0: continue
            nl=rebuilt(D,i2,d); jj,w=leave(sp,prem(day,k),i2,float(D.ask[k,i2]),d,r.pb,nl,p,tol=.6); v,s=net(D,k,i2,jj); tr.append((r.t_in+(i2-i),v,'ADD '+w)); busy=s
        for t in tr: out.append((day,bk,str(T),t[0],t[1],t[2],r.dte_in))
C=pd.DataFrame(out,columns='day book T t_in cost why dte'.split()); C['peak_bid']=np.nan; C.to_pickle(W+'c.pkl')
for bk in('spot_dual_lvl','lvl_trail'):
    for per,ds in(('30',Q.L30),('early',Q.E16)):
        x=C[(C.book==bk)&C.day.isin(ds)]; o=x[x['T']=='0']
        for T in('10','20','30','c10','c20','c30'):
            y=x[x['T']==T]; a=y[y.why.str.startswith('ADD')]; j=Q.judge(o,y); print(bk,per,T,'added',len(a),'days',a.day.nunique(),'lost',int((a.cost<=0).sum()),'sum %.1f avg %.2f'%(a.cost.sum(),a.cost.mean() if len(a) else 0),'day',j['day_gain'],j['range90'],'odd',j['odd'],'even',j['even'],'w/o best',j['gain_without_best_day'],'own dropped',len(o)-len(y)+len(a))
