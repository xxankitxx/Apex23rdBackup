import sys; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']
import numpy as np,pandas as pd,bench30 as Q,bench as B
W='D:/ApexOptions/research/shadow30/agents/15_work/'
K=lambda r:f"NIFTY|OPT|{r['expiry']}|{int(r['strike'])}|{r['rr']}"
def load():
    c=['day','book','rr','strike','expiry','t_in','t_out','entry','exit','ret','reason','peak_bid','low_bid','real_net','spread_pct']
    T=pd.concat([Q.early(),Q.t30()])[c+['cost']]
    r=pd.read_pickle(W+'raw.pkl')[['day','book','t_in','trig','src','key','spot_in']]; r['q']=r.t_in.round(2); T['q']=T.t_in.round(2); r=r.drop_duplicates(['day','book','q']).drop(columns='t_in')
    T=T.merge(r,on=['day','book','q'],how='left'); print('rows with no raw match',int(T.key.isna().sum()),'of',len(T)); T['trig']=T.trig.fillna(T.t_in-1); T['src']=T.src.fillna(T.book); return T.sort_values(['day','t_in']).reset_index(drop=True)
def own_exit(r,tp=None,sl=None,hold=None,arm=None,floor=None,keep_src=True):
    """account's own exit on the 1-second tape. Levels on the last price against the rule entry (as the engine); floor on the bid. Sold one second later at the bid."""
    D=B.day(r.day); k=D.ix[B.key(r)]; i=D.sec(r.t_in); j0=D.sec(r.t_out); end=j0 if keep_src else D.sec(D.base+(15*60-540)*60)
    L=D.ltp[k]; b=D.bid[k]; best=r.entry; armed=False; out=None
    for j in range(i+1,min(end,B.N-3)+1):
        x=L[j]
        if not x>0: continue
        if keep_src and j>=j0: break
        best=max(best,x)
        if (tp and x>=r.entry*(1+tp/100)) or (sl and x<=r.entry*(1-sl/100)) or (hold and j-i>=hold): out=j; break
        if arm and best>=r.entry*(1+arm/100) and 0<b[j]<=r.entry*(1+floor/100): out=j; break
    if out is None:
        if keep_src: return r.cost,r.t_out,False
        out=min(end,B.N-3)
    s=out+1
    while s<B.N-1 and not b[s]>0: s+=1
    return D.sale(B.key(r),i,s),D.base+s,True
def walk(T,books,order=None,rest=None,give=None,skip=None):
    """T: trades (with cost,t_out possibly already replaced by the account's own exit). give=set of books that yield to the others."""
    out=[]
    pr={b:n for n,b in enumerate(books)}
    X=T[T.book.isin(books)].copy(); X['pr']=X.book.map(pr); X['ts']=X.trig.round(1)
    for d,g in X.sort_values(['day','ts','pr']).groupby('day',sort=True):
        free=-1; lost={}; cur=None
        for r in g.to_dict('records'):
            if rest and lost.get(r['book'],0)>=rest: continue
            if skip and skip(r): continue
            if r['trig']<=free:
                if give and cur is not None and cur['book'] in give and r['book'] not in give:
                    D=B.day(d); s=D.sec(r['trig'])+1
                    if D.sec(cur['t_in'])<s:
                        while s<B.N-1 and not D.bid[D.ix[K(cur)],s]>0: s+=1
                        cur['cost']=D.sale(K(cur),D.sec(cur['t_in']),s); cur['t_out']=D.base+s; cur['ret']=cur['cost']
                    else: out.pop()
                else: continue
            cur=dict(r); out.append(cur); free=r['t_out']
            if rest:
                # the loss counts from the sale on; the next trade can only come after it
                if r['ret']<0: lost[r['book']]=lost.get(r['book'],0)+1
    return pd.DataFrame(out)
def dayv(x,ds):
    if not len(x): return np.zeros(len(ds))
    s=np.log1p(x['cost'].to_numpy(float)/100); g=pd.Series(s).groupby(x['day'].to_numpy()).sum(); return ((np.exp(g)-1)*100).reindex(ds).fillna(0).values
def cmp(old,new,ds,lab,rows=None,idea='',setting='',n=4000):
    a=dayv(old[old.day.isin(ds)],ds); b=dayv(new[new.day.isin(ds)],ds); z=b-a
    k=lambda x:set(zip(x.day,x.t_in.round(1),x.book,x.cost.round(2)))
    o,w=old[old.day.isin(ds)],new[new.day.isin(ds)]; ko,kn=k(o),k(w); ch=len(ko^kn)
    r=np.random.default_rng(1); m=z[r.integers(0,len(z),(n,len(z)))].mean(1)
    out=dict(lab=lab,old_day=a.mean(),new_day=b.mean(),gain=z.mean(),lo=np.percentile(m,5),hi=np.percentile(m,95),odd=z[::2].mean(),even=z[1::2].mean(),h1=z[:len(z)//2].mean(),h2=z[len(z)//2:].mean(),nobest=(z.sum()-z.max())/(len(z)-1),better=int((z>0).sum()),worse=int((z<0).sum()),
      trades=len(w),lost=int((w.cost<=0).sum()),oldtr=len(o),oldlost=int((o.cost<=0).sum()),losedays=int((b<0).sum()),oldlosedays=int((a<0).sum()),avg=w.cost.mean(),oldavg=o.cost.mean(),changed=ch,chdays=len({q[0] for q in ko^kn}))
    if rows is not None:
        per={}; 
        for q in ko^kn: per[q[0]]=per.get(q[0],0)+1
        rows+= [(idea,setting,lab,d,round(x,3),round(y,3),per.get(d,0)) for d,x,y in zip(ds,a,b)]
    return out
def show(o): print("{lab:26} day {old_day:+.2f}->{new_day:+.2f} gain {gain:+.2f} [{lo:+.1f},{hi:+.1f}] odd {odd:+.2f} even {even:+.2f} h1 {h1:+.2f} h2 {h2:+.2f} nobest {nobest:+.2f} days +{better}/-{worse} | lost {oldlost}/{oldtr}->{lost}/{trades} losing days {oldlosedays}->{losedays} avg {oldavg:+.2f}->{avg:+.2f} chg {changed} on {chdays}d".format(**o))
