import sys; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L, pandas as pd, numpy as np
B=L.B; FE=.30
BK='s03_recruit p05_adaptive p02_clock p02_ctl_mom p02_top1 s01_transmit s01_ctl_sfut s01_ctl_cash'.split()
F=L.facts(); F=F[F.book.isin(BK)].sort_values(['day','book','t_in']).reset_index(drop=True)
F['key']=[f"NIFTY|OPT|{e}|{int(k)}|{r}" for e,k,r in zip(F.expiry,F.strike,F.rr)]; F['s']=np.where(F.rr=='CE',1,-1)
P=F.book.str.startswith('p0').values
def ext(D,k,i,j,ask=None):                       # recorded sale second j
    return (D.bid[k,j]/(ask or D.ask[k,i])-1)*100-FE
rng=np.random.default_rng(13); out=[]; chk=[]; dec=[]
def first(m): return int(np.argmax(m)) if m.any() else None
def walk(D,k,i,s,tp,sl,hold,pts=False,nev=None):
    """own style bracket from second i: tp/sl in % on the bid, or Nifty points; nev = seconds for NEVER UP. Returns (net, second)"""
    a=D.ask[k,i]; e=min(i+hold,24600-5); b=np.where(D.bid[k,i+1:e+1]>0,D.bid[k,i+1:e+1],np.nan)
    if len(b)<2: return np.nan,i
    if pts: x=(D.spot[i+1:e+1]-D.spot[i])*s; h=(x>=tp)|(x<=-sl)
    else: x=(b/a-1)*100; h=(x>=tp)|(x<=-sl)
    j=first(np.nan_to_num(h)); j=len(b)-1 if j is None else j
    if nev and j>nev and not (b[:nev+1]>a).any(): j=nev
    q=i+1+j+1
    while q<24598 and not D.bid[k,q]>0: q+=1
    return (D.bid[k,q]/a-1)*100-FE,q
for d,G in F.groupby('day'):
    D=B.day(d); sp=D.spot; bq=np.nan_to_num(D.bidq); aq=np.nan_to_num(D.askq)
    for r,isp in zip(G.itertuples(),P[G.index]):
        k=D.ix.get(r.key); i=D.sec(r.t_in); j=D.sec(r.t_out)
        if k is None or i<60 or j>=24598: continue
        ask=D.ask[k,i]; bid=D.bid[k,i]; base=r.cost
        chk.append(ext(D,k,i,j)-base)
        mid=(D.ask[k]+D.bid[k])/2; o=dict(idx=r.Index,i=i,j=j,cap=(ask/r.trigger_ltp-1)*100 if r.trigger_ltp else np.nan,burst=r.prem30,lean=bq[k,i]/(bq[k,i]+aq[k,i]) if bq[k,i]+aq[k,i]>0 else np.nan,tick=(mid[i]/mid[i-5]-1)*100)
        w=mid[max(0,i-600):i+1:30]; o['noise']=np.nanstd(np.diff(w)/w[:-1])*100 if len(w)>5 else np.nan
        # anatomy
        o['nif_exit']=(sp[j]-sp[i])*r.s; seg=D.bid[k,i+1:j+1]; o['bid_first5']=(np.nanmean(D.bid[k,i+1:i+6])/ask-1)*100
        o['mid_exit']=(mid[j]/mid[i]-1)*100
        # 2 LIMIT at the signal second's bid
        t0=max(0,i-1); lim=D.bid[k,t0]
        for w_ in (10,20,40):
            f=first(D.ask[k,i+1:i+1+w_]<=lim); o[f'lim{w_}']=np.nan if f is None or i+1+f>=j else (D.bid[k,j]/lim-1)*100-FE; o[f'limt{w_}']=np.nan if f is None else f+1
        # 6 WIDE
        for x in (8,10,15): o[f'wide{x}'],o[f'widet{x}']=walk(D,k,i,r.s,x,x,600)
        # 7 INDEX SAYS SO
        rs=str(r.reason); soft=rs.startswith(('REVERSAL','RECRUITMENT','FORECAST'))
        for n in (3,5,8):
            if not soft or (sp[j]-sp[i])*r.s<=-n: o[f'say{n}'],o[f'sayt{n}']=base,j; continue
            H=300 if isp or r.book=='s03_recruit' else 120; e=min(i+H,24595); x=(sp[j:e+1]-sp[i])*r.s
            b=np.where(D.bid[k,j:e+1]>0,D.bid[k,j:e+1],np.nan); y=(b/ask-1)*100
            h=(x<=-n)|((y>=5)|(y<=-5) if isp else (x>=12)|(x<=-10)); q=first(np.nan_to_num(h)); q=(len(x)-1 if q is None else q)+j+1
            while q<24598 and not D.bid[k,q]>0: q+=1
            o[f'say{n}'],o[f'sayt{n}']=ext(D,k,i,q),q
        for n in (20,40,60):
            b=D.bid[k,i+1:i+1+n]
            if j<=i+n+1 or (b>ask).any(): o[f'nev{n}'],o[f'nevt{n}']=base,j
            else: o[f'nev{n}'],o[f'nevt{n}']=ext(D,k,i,i+n+1),i+n+1
        out.append(o)
        # random time control, same day, expiry, nearest strike in the tape
        for _ in range(1):
            ri=int(rng.integers(1200,22200)); s=int(rng.choice([-1,1])); rr='CE' if s>0 else 'PE'
            c=[(abs(float(q.split('|')[3])-sp[ri]),q) for q in D.keys if q.startswith(f'NIFTY|OPT|{r.expiry}|') and q.endswith(rr)]
            c=[q for a,q in sorted(c)[:4] if a<130 and D.ask[D.ix[q],ri]>0 and D.bid[D.ix[q],ri]>0]
            if not c: continue
            q=D.ix[c[0]]; z=dict(day=d,book=r.book)
            pp=(5,5,300) if isp else (12,10,300 if r.book=='s03_recruit' else 120); z['own'],_=walk(D,q,ri,s,*pp,pts=not isp)
            for n in (20,40,60): z[f'nev{n}'],_=walk(D,q,ri,s,*pp,pts=not isp,nev=n)
            for x in (8,10,15): z[f'wide{x}'],_=walk(D,q,ri,s,x,x,600)
            lim=D.bid[q,ri-1]; e=min(ri+max(2,j-i),24590)
            for w_ in (10,20,40):
                f=first(D.ask[q,ri+1:ri+1+w_]<=lim); z[f'lim{w_}']=np.nan if f is None or ri+1+f>=e else (D.bid[q,e]/lim-1)*100-FE
            z['fix']=ext(D,q,ri,e); z['burst']=(D.ask[q,ri]/D.ask[q,ri-30]-1)*100
            dec.append(z)
O=pd.DataFrame(out).set_index('idx'); X=F.join(O,rsuffix='_x'); X.to_pickle('X.pkl'); pd.DataFrame(dec).to_pickle('R.pkl')
c=np.array(chk); print('recomputed cost minus fact',np.nanpercentile(c,[1,10,50,90,99]),len(X),O.shape)
