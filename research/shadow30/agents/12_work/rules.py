"""the eight ideas on real trades (30 sessions) and rebuilt signals (early sessions). py rules.py -> data/new_<mode>.pkl, rules.csv"""
from lib import *
rng=np.random.default_rng(12); R=pd.read_csv(W+'data/real.csv'); NINE=list(BK); SIG=pd.concat([pd.read_csv(W+f'data/{f}') for f in sorted(os.listdir(W+'data')) if f.startswith('sig_')])
DAYS=Q.DAYS; EARLY=Q.E16; L30=Q.L30; TH={}
def thr(b,d,q):
    k=(b,d,q)
    if k not in TH:
        v=SIG[(SIG.name==BK[b])&(SIG.day<d)&(SIG.day>=DAYS[0])]; TH[k]=v.st.quantile(1-q) if v.day.nunique()>=3 and len(v)>=5 else np.nan
    return TH[k]
def trade(L,S,i0,d,k,ex):                    # one trade, ex(L,i0,bid,ask)->second of the sale reason
    try: bid,ask=L.q(k,d)
    except ValueError: return None
    if not(i0<END-30 and ask[i0]>0 and L.ok(i0,ask)): return None
    j=ex(L,i0,bid,ask,S,d); return i0,j,cost(bid,ask,i0,j),ask[i0]
def atm(L,i): return int(round(L.fwd[i]/50)*50)
own=lambda L,i0,b,a,S,d:bracket(L,i0,d,S)
plain=lambda L,i0,b,a,S,d:bracket(L,i0,d,S,False)
hold=lambda m:(lambda L,i0,b,a,S,d:timed(L,i0,b,a,m))
def run(L,C,ex,wait=0,cool=55,flip=False):   # one position at a time
    out=[]; free=-1
    for S in C.itertuples():
        i0=int(S.i)+wait
        if i0<free or i0>=END-30: continue
        if wait and not (L.f[i0]-L.f[int(S.i)])*S.dir>0: continue
        k=int(S.strike) if S.strike==S.strike and not wait else atm(L,i0)
        if flip:                               # the opposite option, sold at the same second the book sells
            j=bracket(L,i0,S.dir,S); t=trade(L,S,i0,-S.dir,k,lambda *_:j)
        else: t=trade(L,S,i0,S.dir,k,ex)
        if t is None or not np.isfinite(t[2]): continue
        out.append(dict(day=L.d,i=i0,io=t[1],cost=t[2],prem=t[3],dir=S.dir)); free=t[1]+1+cool
    return out
def cands(L,b,mode):
    if mode=='real': return R[(R.day==L.d)&(R.book==b)].sort_values('i')
    g=SIG[(SIG.day==L.d)&(SIG.name==BK[b])].copy(); g['i']+=1; g=g[g.i<END-60]; g['strike']=[atm(L,i) for i in g.i]; return g.sort_values('i')
def agree(L,w):
    G={'ctl_price_ind':'turn','ctl_mr':'turn','n02_relax':'turn','n01_rev':'turn','ctl_flow':'flow','n01_rel':'flow','ctl_breadth':'breadth','n06_lead':'lead'}
    g=SIG[(SIG.day==L.d)&SIG.name.isin(G)].sort_values('i'); last={}; o=[]
    for r in g.itertuples():
        m=G[r.name]; 
        if any(x!=m and r.i-t<=w for (x,s),t in last.items() if s==r.dir): o.append((r.i+1,r.dir))
        last[(m,r.dir)]=r.i
    x=pd.DataFrame(o,columns=['i','dir']); x['tp'],x['sl'],x['hold'],x['stop_px'],x['strike']=12.,10.,300,np.nan,np.nan; return x
RULES=[('0 own rule re-sold','-')]+[('1 strongest',q) for q in(.5,.2,.05)]+[('2 longer',m) for m in(5,15,30,1)]+[('3 other side','-')]+[('5 wait',w) for w in(30,60,120)]+[('6 cheap',p) for p in(120,80,50)]+[('7 strong+long',m) for m in(5,15,30)]+[('8 no early sale','-')]
def apply(L,b,C,idea,s):
    if idea[0]=='0': return run(L,C,own)
    if idea[0]=='1': return run(L,C[C.st>=thr(b,L.d,s)],own)
    if idea[0]=='2': return run(L,C,hold(s))
    if idea[0]=='3': return run(L,C,None,flip=True)
    if idea[0]=='5': return run(L,C,own,wait=s)
    if idea[0]=='6':
        a=[L.q(k,d)[1][int(i)] if int(k) in L.K else np.nan for k,d,i in zip(C.strike,C.dir,C.i)]; return run(L,C[np.array(a,float)<=s],own)
    if idea[0]=='7': return run(L,C[C.st>=thr(b,L.d,.2)],hold(s))
    return run(L,C,plain)
def rnd(L,C):                                 # same sides, brackets, count; random seconds
    X=C.copy(); X['i']=np.sort(rng.integers(600,19800 if L.dte0 else END-120,len(X))); X['strike']=np.nan; X['stop_px']=np.nan; return X
if __name__=='__main__':
    P=[]
    for d in DAYS:
        L=lab(d); mode='real' if d in L30 else 'rebuilt'
        for m in ([mode,'rebuilt'] if mode=='real' else [mode]):
            for b in NINE:
                if b=='n01_ctl_price' and m=='rebuilt': continue
                C=cands(L,b,m); XS=[rnd(L,C) for _ in range(3)] if len(C) else []
                for idea,s in RULES:
                    if idea[0]=='8' and b not in('n01_absorb','n01_release','n02_relax','n06_lead'): continue
                    if not len(C): continue
                    for t in apply(L,b,C,idea,s): P.append(dict(t,mode=m,book=b,idea=idea,set=s,rnd=0))
                    if idea[0] in '02578':
                      for c,X in enumerate(XS):
                        Y=X.sample(frac=.2,random_state=c).sort_values('i') if idea[0]=='7' else X
                        for t in (run(L,Y,hold(s)) if idea[0]=='7' else apply(L,b,Y,idea,s)): P.append(dict(t,mode=m,book=b,idea=idea,set=s,rnd=c+1))
        for w in(30,60,120):
            C=agree(L,w)
            for t in run(L,C,own): P.append(dict(t,mode='rebuilt',book='NEW_agree',idea='4 agree',set=w,rnd=0))
            if len(C):
                for c in (1,2,3):
                    for t in run(L,rnd(L,C),own): P.append(dict(t,mode='rebuilt',book='NEW_agree',idea='4 agree',set=w,rnd=c))
        print(d,len(P),flush=True)
    pd.DataFrame(P).to_pickle(W+'data/new.pkl')
