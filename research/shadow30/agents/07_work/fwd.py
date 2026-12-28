import sim; from sim import *
_G={}
def fwd(D):
    """parity forward from the strikes that have both sides on file, nearest to Nifty; Nifty+last basis where none"""
    if D.day in _G: return _G[D.day]
    P={}
    for k in D.keys:
        if '|OPT|' in k: _,_,e,s,r=k.split('|'); P.setdefault((e,float(s)),{})[r]=D.ix[k]
    e0=min(e for e,_ in P); prs=[(s,v) for (e,s),v in P.items() if e==e0 and len(v)==2]
    if not prs: _G.clear(); _G[D.day]=D.spot.copy(); return D.spot
    X=[]; W=[]
    for s,v in prs:
        c,p=v['CE'],v['PE']; m=lambda k:np.where((D.bid[k]>0)&(D.ask[k]>0),(D.bid[k]+D.ask[k])/2,np.nan)
        X.append(s+m(c)-m(p)); W.append(np.abs(D.spot-s))
    X=np.array(X); W=np.where(np.isfinite(X),np.array(W),1e9); j=np.argmin(W,0); f=X[j,np.arange(X.shape[1])]; f=np.where(W.min(0)<=150,f,np.nan)
    f=np.where(np.abs(f-D.spot)<150,f,np.nan); bs=pd.Series(f-D.spot).ffill(limit=600).fillna(0).values; f=np.where(np.isfinite(f),f,D.spot+bs); _G.clear(); _G[D.day]=f; return f
_H={}
def fsm2(D):
    if D.day not in _H:
        s=fwd(D).copy(); s[:900]=np.nan; _H.clear(); _H[D.day]=ema(s)
    return _H[D.day]
