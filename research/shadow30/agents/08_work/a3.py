# idea 0 details, and idea 1 fx pause
import sys; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']
import bench30 as Q, bench as B, pandas as pd, numpy as np, pickle
T=pd.concat([Q.t30(),Q.early()]); L=set(Q.L30)
rows=[]
def rec(idea,setting,book,old,new,chg):
    a=Q.daily(old) if len(old) else pd.Series(dtype=float); b=Q.daily(new) if len(new) else pd.Series(dtype=float)
    for d in Q.L30: rows.append((idea,setting,book,d,round(a.get(d,0),3),round(b.get(d,0),3),int(chg.get(d,0))))
def show(n,old,new):
    j=Q.judge(old,new); print(n,{k:(float(v) if not isinstance(v,(tuple,dict,int)) else v) for k,v in j.items() if k not in('old','new')}); print('   old',j['old']); print('   new',j['new'])
y=T[T.book=='c20_9y']
for b in 'tp st15 ts pgb pm lw rx fr fx'.split():
    x=T[T.book==b+'_c20_9y']; d0=x[x.day.isin(L)].day.min() if b not in('fx','fr') else min(L)
    X=x[x.day.isin(L)]; Y=y[y.day.isin(L)&(y.day>=d0)]
    kx=set(zip(X.day,X.rr,X.strike,X.t_in.round(-1),X.t_out.round(-1))); 
    m=Y.merge(X,on=['day','rr','strike'],suffixes=('','_x')); m=m[(m.t_in-m.t_in_x).abs()<=3]
    same=m[(m.t_out-m.t_out_x).abs()<=2]; chg=(X.groupby('day').size().reindex(list(L)).fillna(0)-same.groupby('day').size().reindex(list(L)).fillna(0))
    chg=chg.combine((Y.groupby('day').size().reindex(list(L)).fillna(0)-same.groupby('day').size().reindex(list(L)).fillna(0)),max)
    rec('0 existing version',b,b+'_c20_9y',Y,X,chg.to_dict())
    print('\n##',b,'from',d0,'changed trades',int(chg.sum()),'on days',int((chg>0).sum())); show(b,Y,X)
    p=m.assign(z=m.cost_x-m.cost)[(m.t_out-m.t_out_x).abs()>2]
    for e,g in p.groupby(p.dte==0): print('   paired, expiry' if e else '   paired, other',len(g),'mean diff %.2f'%g.z.mean(),'better',int((g.z>0).sum()),'losers turned',int(((g.cost<=0)&(g.cost_x>0)).sum()),'winners lost',int(((g.cost>0)&(g.cost_x<=0)).sum()),'without largest gain %.2f'%((g.z.sum()-g.z.max())/max(1,len(g)-1)),'without largest loss %.2f'%((g.z.sum()-g.z.min())/max(1,len(g)-1)))
    e=x[x.day.isin(Q.E16)]; 
    if len(e): print('   early days:',len(e),'trades'); show(b+' early',y[y.day.isin(e.day.unique())],e)
# idea 1
def sm(D): return pd.Series(D.spot.astype(float)).ffill().ewm(alpha=.2,adjust=False).mean().values
F=T[(T.book=='fx_c20_9y')&T.day.isin(L)].sort_values('t_in'); base=y[y.day.isin(L)]
F['fc']=F.reason.astype(str).str.contains('FORECAST')
info=dict(n=0,won=0,s=0.)
for set_ in 'abc':
    out=[]; ch={}; drop=moved=0
    for d,g in F.groupby('day'):
        D=B.day(d); fs=sm(D); last=None
        for r in g.itertuples():
            r_=r
            if last is not None and last[1] and r.t_in-last[0]<55:       # rebought too soon after a forecast sale
                if set_=='a': info['n']+=1; info['won']+=r.cost>0; info['s']+=r.cost
                ch[d]=ch.get(d,0)+1
                ok=False
                if set_!='a':
                    i=D.sec(last[0])+60; j=D.sec(r.t_out); k=D.ix[B.key(r)]; s=1 if r.rr=='CE' else -1
                    sig=True
                    if set_=='b' and r.dte==0:
                        w=fs[max(0,i-600):i]*s; sig=fs[i]*s>np.nanmax(w) and (fs[i]-fs[i-150])*s>=20
                    if set_=='b' and r.dte!=0: sig=False
                    if sig and j>i+2 and D.ask[k,i]>0:
                        t=r._asdict(); t['t_in']=D.base+i; t['cost']=(D.bid[k,j]/D.ask[k,i]-1)*100-B.FEES; seg=D.bid[k,i:j+1]; t['peak_bid']=(np.nanmax(seg)/D.ask[k,i]-1)*100; out.append(t); ok=True; moved+=1
                if not ok: drop+=1; continue
            else: out.append(r._asdict())
            last=(r.t_out,r.fc)
    N=pd.DataFrame(out); print('\n## fx pause',set_,'dropped',drop,'moved',moved); show('vs fx as traded',F,N); show('vs c20_9y',base,N); rec('1 fx pause',set_,'fx_c20_9y',F,N,ch); N.to_pickle('fx_%s.pkl'%set_)
print('buybacks',info)
for e,g in F.groupby(F.dte==0): print('fx',e,Q.card(g)); print('y',Q.card(base[(base.dte==0)==e]))
pickle.dump(rows,open('rows0.pkl','wb'))
