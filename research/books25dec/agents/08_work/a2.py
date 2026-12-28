"""Part A: paths, give-back walk, same-dip facts. Writes dip.csv, walk.txt"""
import sys,re,warnings; warnings.simplefilter('ignore'); sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B, pandas as pd, numpy as np, datetime as dt
T=B.trades(); a=T[T.book=='apex_edge']; e=T[T.book=='edge_bracket_only']; q=T[T.book=='spot_pb45']
u=pd.concat([a,e]).sort_values(['day','t_in'],kind='stable'); u['k']=u.day+u.rr+u.strike.astype(str)+(u.t_in//20).astype(int).astype(str); u=u.drop_duplicates('k')
# near neighbours over a 20 s border
h=lambda D,i:dt.datetime.fromtimestamp(D.base+int(i)).strftime('%H:%M:%S')
R=[];W=[]
for r in u.itertuples():
    D=B.day(r.day); k=D.ix[B.key(r)]; i,j=D.sec(r.t_in),D.sec(r.t_out); E=r.entry; s=1 if r.rr=='CE' else -1
    b=(D.bid[k,i:j+1]/E-1)*100; sp=s*(D.spot[i:j+1]-D.spot[i]); bq,aq=D.bidq[k,i:j+1],D.askq[k,i:j+1]; n=len(b)
    if n<3 or np.nanmax(b)<5: continue
    m=re.search(r'impulse ([\d.]+) -> ([\d.]+)',str(r.why)); ext=s*(float(m[2])-D.spot[i]) if m else np.nan
    rb=np.fmax.accumulate(b); rs=np.fmax.accumulate(sp)
    def facts(t):
        pk=int(np.nanargmax(b[:t+1])); sk=int(np.nanargmax(sp[:t+1])); L=sp[t]
        c=np.flatnonzero(sp[:pk+1]<=L); same=b[c[-1]] if len(c) else np.nan          # bid last time Nifty stood here on the way up
        c5=max(0,t-60); w=slice(max(0,t-30),t+1)
        return dict(t=t,best=b[pk],now=b[t],nif_best=sp[sk],nif_back=sp[sk]-L,nif_share=(sp[sk]-L)/max(sp[sk],1),nif_now=L,since_prem=t-pk,since_nif=t-sk,nif_after_prem=sk-pk,
            fall30=b[max(0,t-30)]-b[t],nif30=sp[max(0,t-30)]-L,nif120=sp[max(0,t-120)]-L,size=np.nanmean(bq[w])/max(1,np.nanmean(bq[w])+np.nanmean(aq[w])),vol_left=(same-b[t]) if same==same else np.nan,
            tries=int(((b[1:t+1]>=b[pk]-1)&(b[:t]<b[pk]-1)).sum()),mins=t/60,left=(1800-t)/60,past_ext=(sp[sk]-ext) if ext==ext else np.nan,gain_rate=b[pk]/max(pk/60,.2))
    o=dict(day=r.day,t_in=r.t_in,k=r.k,book=r.book,rr=r.rr,strike=r.strike,dte=r.dte,E=E,net=r.net,real=r.real_net,reason=r.reason[:6],kind='pull' if m else 'retest',i=i,j=j,peak=float(np.nanmax(b)))
    d=np.flatnonzero((rb>=5)&(rb-b>=5)); o['dip']=len(d)>0
    if len(d): o.update(facts(d[0])); 
    R.append(o)
    if r.book=='apex_edge' and r.net<=0:
        pk=int(np.nanargmax(b)); ns=int(np.nanargmax(sp)); f=lambda x:next((t for t in range(pk,n) if b[t]<=b[pk]-x),n-1); g=lambda x:next((t for t in range(ns,n) if sp[t]<=sp[ns]-x),n-1); z=next((t for t in range(pk,n) if sp[t]<=0),n-1)
        W.append(f"{r.day} {h(D,i)} {int(r.strike)}{r.rr} buy {E} best {b[pk]:+.1f}% {h(D,i+pk)} | Nifty best {sp[ns]:+.0f} at {h(D,i+ns)}, 5 back {h(D,i+g(5))}, 10 back {h(D,i+g(10))}, back at buy level {h(D,i+z)} (bid {b[z]:+.1f}) | bid 3 off {h(D,i+f(3))} 5 off {h(D,i+f(5))} | speed 60s before best {b[pk]-b[max(0,pk-60)]:+.1f}, 60s after {b[min(n-1,pk+60)]-b[pk]:+.1f} | size bid share before best {np.nanmean(bq[max(0,pk-15):pk+1])/(np.nanmean(bq[max(0,pk-15):pk+1])+np.nanmean(aq[max(0,pk-15):pk+1])):.2f} | end {h(D,j)} {r.net:+.1f} {r.reason[:6]}")
X=pd.DataFrame(R); X['lost']=X.net<=0; X.to_csv('dip.csv',index=False); open('walk.txt','w').write('\n'.join(W)); print('\n'.join(W))
F='best now nif_best nif_back nif_share nif_now since_prem since_nif nif_after_prem fall30 nif30 nif120 size vol_left tries mins past_ext gain_rate dte'.split()
def auc(x,y):
    ok=x.notna(); x,y=x[ok],y[ok]; r=x.rank(); n1=y.sum(); n0=(~y).sum(); return (r[y].sum()-n1*(n1+1)/2)/(n1*n0),len(x)
A=X[X.book=='apex_edge']; O=X[X.book!='apex_edge']; print('apex up5',len(A),'lost',A.lost.sum(),'dipped',A.dip.sum(),'of them lost',A[A.dip].lost.sum(),'| other up5',len(O),O.lost.sum(),O.dip.sum(),O[O.dip].lost.sum())
print('fact | losers median, winners median, rank (apex_edge) | same (the other distinct trades) | non-expiry all')
for f in F:
    s=f'{f:14}'
    for Z in (A[A.dip],O[O.dip],X[X.dip&(X.dte>0)]):
        s+=f" | {Z[Z.lost][f].median():7.2f} {Z[~Z.lost][f].median():7.2f} {auc(Z[f],Z.lost)[0]:.2f}"
    print(s)
