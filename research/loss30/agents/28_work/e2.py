from a2 import *
import pickle
src=open(W+'y1.py').read(); ns={}; exec(src[src.index('def runx'):src.index("days=sorted(T)")],{'np':np},ns); runx=ns['runx']
O2=pd.concat([pd.read_pickle(f) for f in sorted(glob.glob(W+'of*.pkl'))]); O2=O2[O2.day<'2026-10-17']; Y=pd.concat([pd.read_pickle(f) for f in sorted(glob.glob(W+'y?.pkl'))]); Y=Y[Y.day<'2026-10-17']; days=sorted(Y.day.unique()); H=np.array([d<'2025-11-01' for d in days])
S='D:/ApexOptions/research/shadow30/agents/'; FA=[]
for f in glob.glob(S+'02_work/h_*.pkl'):
    R=pickle.load(open(f,'rb'))[0]
    for k in R:
        if isinstance(k,tuple) and k[0]=='I7': FA+=[dict(x,ex=k[1]) for x in R[k]]
FA=pd.DataFrame(FA); FA=FA[FA.day.isin(days)]; print("23/24's stored fades by exit:",FA.groupby('ex').cost.agg(['size','mean']).round(2).to_dict('index')); 
m=FA[FA.ex=='mid'].merge(O2[O2.who=='fade'],on='day'); print('same day',len(m),'same side',(m.sg==m.s).sum(),'same minute (2 min)',((m.t_in/60-m.m).abs()<=2).sum(),'theirs',m.cost.mean().round(2),'mine mid',m['mid'].mean().round(2),'mine real',m.real.mean().round(2))
B=Y[Y.book.isin(['apex_edge','orb_right'])][['day','a','z_','cost','book']].copy(); B['book']=B.book.map({'apex_edge':'apex','orb_right':'orb'})
t0,a=acct(B,days); print('two-year pair day',a.mean().round(2),'losing',(a<0).sum())
def add(nm,F,B,days,a,h=None,c='cost'):
    t,b=acct(pd.concat([B,F.assign(book='fade')]),days,c); z=b-a; s=np.sort(z); k=t[t.book=='fade']; print(f"{nm:34} added {len(k)} lost {(k.cost<=0).sum()} avg {k.cost.mean():+.2f} losing days {(a<0).sum()}>{(b<0).sum()} gain {z.mean():+.2f} {ci(z)} odd {z[::2].mean():+.2f} even {z[1::2].mean():+.2f}"+(f" halves {z[h].mean():+.2f} {z[~h].mean():+.2f}" if h is not None else '')+f" without best 5 {s[:-5].mean():+.2f} best 1 {s[:-1].mean():+.2f}",flush=True); return z.mean()
for ex in ('real','br','mid'):
    f=lambda w:O2[(O2.who==w)&O2[ex].notna()].pipe(lambda t:pd.DataFrame(dict(day=t.day,a=t.m*60,z_=t[ex+'_out']*60+30,cost=t[ex])))
    add('two years fade '+ex,f('fade'),B,days,a,H); add('two years follow '+ex,f('follow'),B,days,a,H); print('   random side and time:',[round(float(acct(pd.concat([B,f(f'rnd{j}').assign(book='fade')]),days)[1].mean()-a.mean()),2) for j in range(6)])
x=FA[FA.ex=='mid']; add("two years their own trades",pd.DataFrame(dict(day=x.day,a=x.t_in,z_=x.t_out,cost=x.cost)),B,days,a,H)
# recorded days: rebuild from the tape on all 46, check against the 22 recorded
T=load(); R=T[T.book=='orbfade']; Q=[]
for d in L.ALL:
    D=L.B.day(d); ex=min(k.split('|')[2] for k in D.keys if 'OPT' in k and k.split('|')[2]>=d)
    if ex==d: continue
    ff=lambda a:pd.Series(a).ffill().bfill().to_numpy(); bar=lambda v:(lambda r:np.c_[r[:,0],r.max(1),r.min(1),r[:,-1]])(ff(v)[900:900+22500].reshape(375,60)); sp=ff(D.spot); sm=pd.Series(sp).rolling(5,min_periods=1).mean().to_numpy()[900:]; sb=bar(D.spot); hi,lo=sm[5:900].max(),sm[5:900].min()
    for m in range(15,150):
        s=-1 if sm[m*60+59]>hi else 1 if sm[m*60+59]<lo else 0
        if s: break
    if not s: continue
    k=D.ix.get(f"NIFTY|OPT|{ex}|{int(round(sb[m,3]/50)*50-s*50)}|{'CE' if s>0 else 'PE'}")
    if k is None: continue
    o=bar(D.ltp[k]); 
    if not o[m+1,0]>5: continue
    r1,q1=runx(o,sb,m+1,s,'n'); r2,q2=runx(o,sb,m+1,s,'br'); Q.append(dict(day=d,a=900+(m+1)*60,z_=900+q1*60+30,rr='CE' if s>0 else 'PE',cost=100*r1-.51,br=100*r2-.51,zb=900+q2*60+30))
Q=pd.DataFrame(Q); j=R.merge(Q,on='day',suffixes=('','_m')); print('recorded',len(R),'mine same day',len(j),'same side',(j.rr==j.rr_m).sum(),'recorded avg',j.cost.mean().round(2),'mine',j.cost_m.mean().round(2),'link',j[['cost','cost_m']].corr().iloc[0,1].round(2))
for p,ds in (('last30',L.L30),('early16',L.E16)):
    q=Q[Q.day.isin(ds)]; print(p,'rebuilt fades',len(q),'lost',(q.cost<=0).sum(),'avg',q.cost.mean().round(2),'with +20/-10',q.br.mean().round(2)); b=pd.concat([P.assign(book='apex'),O]); b=b[b.day.isin(ds)]; _,a=acct(b,ds)
    add(p+' pair + rebuilt fade',q,b,ds,a); add(p+' rebuilt, +20/-10',q.assign(cost=q.br,z_=q.zb),b,ds,a)
    r=R[R.day.isin(ds)]
    if len(r): 
        for c in ('cost','cost1'): _,a=acct(b,ds,c); add(p+' pair + RECORDED fade '+c,r,b,ds,a,c=c)
