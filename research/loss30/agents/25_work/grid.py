"""every 30 s, both sides: what was known, and what the option then did"""
from com import *
def lag(x,n): return np.concatenate([np.full(n,np.nan),x[:-n]])
def brk(D,k,i,st,tg,mins):
    a=D.a[k,i]; e=min(i+mins*60,END); w=D.b[k,i+1:e+1]; h=(w<=a*(1-st/100))|(w>=a*(1+tg/100)); j=i+1+(int(h.argmax()) if h.any() else len(w)-1); return (D.b[k,min(j+1,B.N-1)]/a-1)*100-.3,j
def feats(d,step=30,first=OPEN+300):
    D=D_(d); s=pd.Series(D.s); s[:OPEN]=np.nan; R=[]
    op=s[OPEN]; hi=s.cummax(); lo=s.cummin(); roll=lambda n:(s.rolling(n,min_periods=60).max(),s.rolling(n,min_periods=60).min())
    h10,l10=roll(600); h30,l30=roll(1800); h60,l60=roll(3600); path=s.diff(15).abs().rolling(1800,min_periods=300).sum()/15
    ih=s.expanding().apply(lambda v:np.nan) if 0 else None
    v=s.values; lasthi=np.maximum.accumulate(np.where(v>=hi.values,np.arange(len(v)),0)); lastlo=np.maximum.accumulate(np.where(v<=lo.values,np.arange(len(v)),0))
    for i in range(first,END-60,step):
        ks={g:pick(D,i,g) for g in (1,-1)}
        tv=sum(D.a[ks[g],i]-max(0,g*(v[i]-float(D.keys[ks[g]].split('|')[3]))) for g in ks) if None not in ks.values() else np.nan
        for g,k in ks.items():
            if k is None: continue
            a=D.a[k,i]; ok=lambda n:i-n>=OPEN
            m=lambda n:g*(v[i]-v[max(OPEN,i-n)]); r30=h30[i]-l30[i]; om=lambda n:(a/D.a[k,i-n]-1)*100 if ok(n) and D.a[k,i-n]>0 else np.nan
            ko=ks[-g]; fut=D.b[k,i+1:min(i+1801,END)]
            x,j=brk(D,k,i,*((20,50,30) if D.dte==0 else (12,25,30)))
            R.append(dict(day=d,i=i,sg=g,k=k,dte=D.dte,minute=(i-OPEN)//60,ask=a,spr=(a/D.b[k,i]-1)*100,m1=m(60),m5=m(300),m10=m(600),m15=m(900),m30=m(1800),m60=m(3600),mday=g*(v[i]-op),
              room_ext=(hi[i]-v[i]) if g>0 else (v[i]-lo[i]),off_opp=(v[i]-lo[i]) if g>0 else (hi[i]-v[i]),since_ext=(i-(lasthi if g>0 else lastlo)[i])/60,since_opp=(i-(lastlo if g>0 else lasthi)[i])/60,
              r10=h10[i]-l10[i],r30=r30,r60=h60[i]-l60[i],pos30=((v[i]-l30[i]) if g>0 else (h30[i]-v[i]))/max(r30,1),eff30=abs(m(1800))/max(path[i],1),squeeze=(h10[i]-l10[i])/max(h60[i]-l60[i],1),
              tv=tv,tv_pts=tv/ max(r30,5),o1=om(60),o5=om(300),o15=om(900),opp5=(D.a[ko,i]/D.a[ko,i-300]-1)*100 if ko is not None and ok(300) else np.nan,
              best=(np.nanmax(fut)/a-1)*100-.3,hold=(fut[-1]/a-1)*100-.3,x=x,j=j,maxdn=(np.nanmin(fut)/a-1)*100))
    return pd.DataFrame(R)
if __name__=='__main__':
    n=int(sys.argv[1]); G=pd.concat([feats(d) for d in L.ALL[n::3]]); G.to_pickle(W+f'g{n}.pkl'); print(len(G))
