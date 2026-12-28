from common import *
END=(15*60+15-540)*60
def P(D,k):
    b=D.bid[k].copy(); b[~(b>0)]=np.nan; return pd.Series(b).ffill().values
def exits(b,i,a,opp=None):
    """b filled bid path, i entry second, a ask paid. returns {setting: second decided}"""
    p=b[i+1:END+1]; o={}; n=len(p)
    if n<2: return None
    p=np.where(np.isnan(p),a,p); f=lambda m:int(m.argmax()) if m.any() else n-1
    for m in(10,30,60): o[f'E1_{m}']=min(m*60,n-1)
    st=p<=a*.9
    for t in(20,40): o[f'E2_{t}']=f(st|(p>=a*(1+t/100)))
    o['E2_none']=f(st)
    pk=np.maximum(np.maximum.accumulate(p),a)
    for t in(8,15,25): o[f'E3_{t}']=f(p<=pk*(1-t/100))
    if opp is not None:
        q=opp[i+1:END+1]; s2=p<=a*.8
        for t in(2,3,4): o[f'E4_{t}']=f(s2|(q>=t))
    o['M']=f(st|((p<=pk*.85)&(pk>a)))
    return {k:i+1+v for k,v in o.items()}
def net(b,j,a): return (b[min(j+1,len(b)-1)]/a-1)*100-.30
def others(F,D,side,me=None,win=300):
    """number of distinct families (not me) that bought `side` in the last `win` seconds, by second"""
    c=np.zeros(B.N,int)
    for q,g in F[F.rr==side].groupby('fam'):
        if q==me: continue
        z=np.zeros(B.N+1,int)
        for t in (g.t_in-D.base).astype(int): z[t+1]+=1; z[min(t+1+win,B.N)]-=1
        c+=np.cumsum(z)[:B.N]>0
    return c
def pick(D,i,sg):
    """nearest strike at or in the money that the tape holds, nearest expiry"""
    s=D.spot[i]; best=None
    if not s>0: return None
    rr='CE' if sg>0 else 'PE'; ks=[(x.split('|'),n) for n,x in enumerate(D.keys) if '|OPT|' in x and x.endswith(rr)]
    if not ks: return None
    e=min(x[2] for x,_ in ks)
    for x,n in ks:
        itm=sg*(s-float(x[3]))
        if x[2]==e and -26<=itm<=160 and D.ask[n,i]>5 and D.bid[n,i]>0 and (best is None or abs(itm)<best[0]): best=(abs(itm),n)
    return best and best[1]
