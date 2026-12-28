import sys; sys.path[:0]=['D:/ApexOptions/research/loss30','D:/ApexOptions/research/shadow30/agents/02_work']; import tools as L, pandas as pd, numpy as np, pickle
from lib import ff
B=L.B; F=L.facts(); F=F[F.book.isin(['spot_ft_prem10','random_entry','orbfade','spot_orb45'])]; rows=[]
O=pd.DataFrame(pickle.load(open('D:/ApexOptions/research/loss30/orb_right.pkl','rb')))
def feats(D,S,k,i,j,sg):
    Lp=ff(D.ltp[k]); A=ff(D.ask[k]); Bd=ff(D.bid[k]); s=lambda a:(S[i]-S[max(900,i-a)])*sg; f=lambda a:(S[min(i+a,len(S)-1)]-S[i])*sg
    o={f'n{a}':s(a) for a in(10,30,60,120,300,600)}; o.update({f'f{a}':f(a) for a in(5,10,30,60,120,300,600,1200)})
    o.update({f'p{a}':(Lp[i]/Lp[max(900,i-a)]-1)*100 for a in(10,30,60,120,300)})
    # model price rise: delta from the option's own last 10 minutes, robust slope on 10 s changes
    a0=max(910,i-900); x=(S[a0+10:i-120]-S[a0:i-130]); y=Lp[a0+10:i-120]-Lp[a0:i-130] if i-130>a0+60 else None
    dl=np.nan
    if y is not None:
        x=x[:len(y)]; m=np.isfinite(x)&np.isfinite(y); 
        if m.sum()>60 and (x[m]**2).sum()>0: dl=float((x[m]*y[m]).sum()/(x[m]**2).sum())
    o['delta']=dl
    for a in(30,60,120,300): o[f'x{a}']=((Lp[i]-Lp[max(900,i-a)])-dl*(S[i]-S[max(900,i-a)]))/Lp[i]*100
    w=S[i+1:min(i+1201,len(S))]*sg; o['mfe']=np.nanmax(w)-S[i]*sg; o['mae']=S[i]*sg-np.nanmin(w); 
    return o
for d in L.ALL:
    D=B.day(d); S=ff(D.spot); g=F[F.day==d]
    for r in g.itertuples():
        k=D.ix.get(B.key(r)); i=int(r.t_in-D.base); 
        if k is None or i<930: continue
        sg=1 if r.rr=='CE' else -1; o=feats(D,S,k,i,0,sg); q=S[i-722:i-2] if i>1622 else S[900:i-2]; o['lev']=(np.nanmax(q*sg)); o['past']=S[i]*sg-o['lev']; o['width']=np.nanmax(q)-np.nanmin(q); o['zero']=r.expiry==d
        w=S[i+1:i+1201]*sg<o['lev']; o['back']=int(np.argmax(w)) if w.any() else 9999
        o.update(book=r.book,day=d,i=i,cost=r.cost,how=r.how,rr=r.rr,K=r.strike,dear_n=r.dear_n,hold=(r.t_out-r.t_in)/60,peak=r.peak_bid,tpk=r.t_peak,slip=r.slip_pct,spr=r.spread_pct,iv=r.iv_rise,ask=r.ask,minute=r.minute); rows.append(o)
    for r in O[O.day==d].itertuples():
        i=r.a; sg=r.dir; ks=[n for n,x in enumerate(D.keys) if x.endswith(f'|{int(r.strike)}|{r.rr}') and '|OPT|' in x]; 
        if not ks: continue
        k=ks[0]; o=feats(D,S,k,i,r.z,sg); q=S[900:3601]; o['lev']=np.nanmax(q*sg); o['past']=S[i]*sg-o['lev']; o['width']=np.nanmax(q)-np.nanmin(q); w=S[i+1:i+1201]*sg<o['lev']; o['back']=int(np.argmax(w)) if w.any() else 9999
        bd=ff(D.bid[k]); pk=(np.nanmax(bd[i:r.z+1])/ff(D.ask[k])[i]-1)*100
        o.update(book='orb_right',day=d,i=i,cost=r.cost,how='WON' if r.cost>0 else 'STRAIGHT' if pk<1 else 'SMALL_UP' if pk<5 else 'UP_5' if pk<10 else 'UP_10',rr=r.rr,K=r.strike,hold=(r.z-r.a)/60,peak=pk,ask=ff(D.ask[k])[i],minute=(i-900)//60); rows.append(o)
R=pd.DataFrame(rows); R.to_pickle('D:/ApexOptions/research/loss30/agents/02_work/feat.pkl'); pd.set_option('display.width',260,'display.max_columns',60,'display.max_rows',300)
c=['cost','past','width','n10','n30','n60','n120','n300','n600','p60','p300','x30','x60','x120','x300','f5','f10','f30','f60','f120','f300','f600','back','mfe','mae','hold']
print(R.groupby(['book','how'])[c].median().round(1).to_string()); print(R.groupby(['book','how']).size())
o=R[R.book=='orb_right']; print(o[['day','i','rr','K','ask','cost','how','peak','hold']+c[1:25]].round(1).to_string())
for b in('spot_ft_prem10','random_entry','orb_right'):
    z=R[(R.book==b)]
    for x in('past','width','n30','n120','n300','n600','p60','p300','x60','x120','x300','slip','spr','iv','ask'):
        v=z[x].dropna()
        if len(v)<40: continue
        q=pd.qcut(z[x],5 if len(z)>100 else 3,duplicates='drop'); a=z.groupby(q,observed=True).cost.agg(['size','mean',lambda v:(v<=0).mean()]).round(2); print(b,x,[tuple(t) for t in a.itertuples()])
