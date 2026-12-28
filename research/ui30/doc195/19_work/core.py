"""The trade test's own rules, one place. Reads only."""
from hdr import *
LAKH=100000.; LOT=65; H=(60,180,600); LAST=22501-631; FIRST=61          # purchase second s+1 with s in [FIRST,LAST]; 15:19:30 at the latest
def freeze(day): return (3510//LOT)*LOT if '2026-10-05'<=day<'2026-11-02' else (1800//LOT)*LOT
def net(buy,sell,day):
    """% of the money paid: Rs 1 lakh in whole lots at `buy`, sold at `sell`, charges of both sides (document 195, section 1)."""
    q=np.maximum(np.floor(LAKH/(buy*LOT)),1)*LOT; n=np.ceil(q/freeze(day)); b,s=q*buy,q*sell
    fee=1.18*(20*n+.0003563*b)+.00003*b+1.18*(20*n+.0003563*s)+.0015*s
    return 100*(s-b-fee)/b
def outcomes(bid,ask,mid,age,day):
    """For every second s: bought at the ask of s+1, sold at the bid of s+1+h. Rows H. NaN where a quote is missing. Also the middle-to-middle move."""
    N=len(bid); good=age<=3; nxt=np.where(good,np.arange(N),10**9); nxt=np.minimum.accumulate(nxt[::-1])[::-1]     # first second >= s with a quote at most 3 s old
    R=np.full((3,N),np.nan); G=np.full((3,N),np.nan); s=np.arange(N)
    for c,h in enumerate(H):
        k=s[(s+1+h)<N]; z=nxt[k+1+h]; ok=good[k+1]&(z<=k+1+h+60)&(z<N); k,z=k[ok],z[ok]
        R[c,k]=net(ask[k+1],bid[z],day); G[c,k]=100*(mid[z]/mid[k+1]-1)
    return R,G
def move(mid,age,w):
    v=np.full(len(mid),np.nan); g=age<=3; v[w:]=np.where(g[w:]&g[:-w],100*(mid[w:]/mid[:-w]-1),np.nan); return v
def up_events(day,W,direction='UP'):
    """[(second, key, level, names, print)], every logged break of that direction in an option of the week; forming range out; one per second and option, names joined."""
    E={}
    for e in breaks(day):
        if e['dir']!=direction or not W.has(e['key']): continue
        i=int(e['t'])-W.t0
        if e['label'].startswith('OR') and i<900: continue
        E.setdefault((i,e['key']),[]).append((e['level'],e['label'],e['px']))
    return [(i,k,min(x[0] for x in v),tuple(sorted({x[1] for x in v})),v[0][2]) for (i,k),v in sorted(E.items())]
def spaced(ev,gap=180):
    last={}; out=[]
    for x in ev:
        if x[0]-last.get(x[1],-10**9)<gap: continue
        last[x[1]]=x[0]; out.append(x)
    return out
def recent(ev_seconds,N,win=180):
    """True where a break happened in the last `win` seconds, this one included."""
    z=np.zeros(N+1); 
    for i in ev_seconds:
        if 0<=i<N: z[i]+=1; z[min(N,i+win+1)]-=1
    return np.cumsum(z)[:N]>0
def control(mv,elig,R,d,extra=None,least=30):
    """Mean outcome of every eligible second with an equally large last-minute move as second d."""
    x=mv[d]; sel=elig&(np.abs(mv-x)<=max(.2,.1*abs(x)))
    if extra is not None: sel=sel&extra
    n=int(sel.sum())
    if n<least: return n,(np.nan,)*3
    return n,tuple(np.nanmean(R[:,sel],axis=1))
