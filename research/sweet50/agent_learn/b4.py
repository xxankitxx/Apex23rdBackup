from b3 import *
def means(past,n=20):
    R=defaultdict(list)
    for h in past:
        for b,v in h[2].items(): R[b]+=list(np.clip(v,-20,25))
    return R
class CrowdLine(Pol):
    """line of pair results against how many books had just bought the same side"""
    def day(p,s):
        P=[]; p.l=None
        for d in p.B.H:
            for k in np.where(np.isin(d.book,PAIR))[0]: m=(d.i<d.i[k])&(d.i>d.i[k]-900)&(d.rr==d.rr[k]); P.append((np.sqrt(len(set(d.book[m]))),np.clip(d.r[k],-12,20)))
        if len(P)>=12: x,y=np.array(P).T; b=((x-x.mean())*(y-y.mean())).sum()/(((x-x.mean())**2).sum()+10); p.l=(y.mean()-b*x.mean(),b)
    def go(p,s):
        a=pick(s,PAIR)
        if a and p.l:
            r=s.sigs[a[0]].rr
            if p.l[0]+p.l[1]*np.sqrt(len({x.book for x in s.recent if x.rr==r}))<0: return None
        return a
class KinKNN(Pol):
    """nearest neighbours among the pair's own and its relatives' past trades only"""
    feat=True; K=("apex_edge","edge_gate_trail","edge_gate_only","edge_bracket_only","spot_orb45","spot_pb45")
    def day(p,s):
        p.m=None
        if p.ready: H=p.B.H; U=[np.isin(d.book,p.K) for d in H]; X=np.vstack([d.X[u] for d,u in zip(H,U)]); p.r=np.clip(np.concatenate([d.r[u] for d,u in zip(H,U)]),-12,20); p.mu,p.sd=X.mean(0),X.std(0)+1e-9; p.m=(X-p.mu)/p.sd
    def go(p,s):
        a=pick(s,PAIR)
        if a and p.m is not None and len(p.r)>30:
            z=(p.B.now(s,[s.sigs[a[0]]])-p.mu)/p.sd; j=np.argsort(((p.m-z)**2).sum(1))[:15]
            if p.r[j].mean()<0: return None
        return a
class Rebound(Pol):
    """follow the loser: guest = the book with a positive long record and the worst last three days"""
    def day(p,s):
        p.g=(); R=means(s.past[:-3])
        if len(s.past)<8: return
        v=[]
        for b in sorted(R):
            if b not in PAIR and len(R[b])>=15 and np.sum(R[b])/(len(R[b])+10)>.8: v.append((sum(np.clip(np.sum(h[2].get(b,[0])),-30,30) for h in s.past[-3:]),b))
        if v and min(v)[0]<0: p.g=(min(v)[1],)
    def go(p,s): return pick(s,PAIR+p.g)
class AntiWorst(Pol):
    """contrarian: the worst busy book of the past must not have bought the same side in the last 30 minutes"""
    def day(p,s): R=means(s.past); v=sorted((np.sum(x)/(len(x)+20),b) for b,x in R.items() if len(x)>=8*len(s.past)); p.w={b for _,b in v[:3]}
    def init(p): p.lb={}
    def go(p,s):
        a=pick(s,PAIR)
        if a and p.ready:
            r=s.sigs[a[0]].rr; l=[x for x in s.recent if x.book in p.w and s.t-x.i<600]
            if len(l)>=2 and all(x.rr==r for x in l[-3:]): return None
        return a
class QTable(Pol):
    """reinforcement learning on the pair's replayed days: state = day so far x trades done; skip when going on from this state has cost money"""
    def st(p,x,n): return (int(np.digitize(x,(-8,0,10,25))),min(n,3))
    def init(p): p.V=defaultdict(list)
    def day(p,s):
        if p.B.H:
            d=p.B.H[-1]; free=-1; cap=1; tr=[]
            for k in np.where(np.isin(d.book,PAIR))[0]:
                if d.i[k]>free: tr.append((100*(cap-1),d.r[k])); cap*=1+d.r[k]/100; free=d.o[k]
            end=100*(cap-1)
            for n,(x,r) in enumerate(tr): p.V[p.st(x,n)].append(100*(cs(end)-cs(x)))
    def go(p,s):
        a=pick(s,PAIR)
        if a: v=p.V[p.st(s.pnl,len(s.mine))]; return None if (sum(v)+3*4)/(len(v)+3)<0 else a
class PeakStop(Pol):
    qq=.5; fl=8
    """stop for the day once today's profit is above the middle of the pair's past best points of the day"""
    def init(p): p.P=[]
    def day(p,s):
        if p.B.H:
            d=p.B.H[-1]; free=-1; cap=1; hi=0
            for k in np.where(np.isin(d.book,PAIR))[0]:
                if d.i[k]>free: cap*=1+d.r[k]/100; free=d.o[k]; hi=max(hi,100*(cap-1))
            p.P.append(hi)
    def go(p,s): return None if len(p.P)>=5 and s.pnl>=max(p.fl,np.quantile(p.P,p.qq)) else pick(s,PAIR)
class OneRule(Pol):
    """the single yes/no fact that has split the pair's own record most widely (8+ trades on each side); its losing side is refused if below zero"""
    feat=True
    def day(p,s):
        p.c=None
        if not p.B.H: return
        U=[np.isin(d.book,PAIR) for d in p.B.H]; X=np.vstack([d.X[u] for d,u in zip(p.B.H,U)]); r=np.clip(np.concatenate([d.r[u] for d,u in zip(p.B.H,U)]),-12,20); best=2.
        if len(r)<20: return
        for c in range(NF):
            for q in (.33,.5,.67):
                t=np.quantile(X[:,c],q); a=X[:,c]>t; n=a.sum()
                if n<8 or len(r)-n<8: continue
                z=(r[a].mean()-r[~a].mean())/(r.std()*np.sqrt(1/n+1/(len(r)-n)))
                if abs(z)>best and min(r[a].mean(),r[~a].mean())<0: best=abs(z); p.c=(c,t,z>0)
    def go(p,s):
        a=pick(s,PAIR)
        if a and p.c and (p.B.now(s,[s.sigs[a[0]]])[0,p.c[0]]>p.c[1])!=p.c[2]: return None
        return a
class Uncorr(Pol):
    """guest = book with a positive record whose days move least with the pair's days"""
    def day(p,s):
        p.g=()
        if len(s.past)<8: return
        D=lambda b:np.array([np.clip(np.sum(h[2].get(b,[0])),-30,30) for h in s.past]); q=D(PAIR[0])+D(PAIR[1]); v=[]
        for b in sorted({b for h in s.past for b in h[2]}):
            x=D(b)
            if b not in PAIR and (x!=0).sum()>=6 and x.mean()>1: v.append((np.corrcoef(x,q)[0,1],b))
        if v: p.g=(min(v)[1],)
    def go(p,s): return pick(s,PAIR+p.g)
class DayMarkov(Pol):
    """yesterday's paper result of each pair book (won/lost) decides if it plays today, by its own past habit"""
    def day(p,s):
        p.ok=[]
        for b in PAIR:
            v=[np.sum(h[2][b]) for h in s.past if b in h[2]]; nx=[np.clip(y,-30,30) for x,y in zip(v,v[1:]) if v and (x>0)==(v[-1]>0)]
            if (sum(nx)+12)/(len(nx)+3)>=0: p.ok.append(b)
    def go(p,s): return pick(s,p.ok)
class FamilyBayes(Pol):
    """a book's average is pulled to its family's average; the best such book may take ONE trade a day, only while the pair has not traded yet or is down"""
    def day(p,s):
        R=means(s.past); F=defaultdict(list); fam=lambda b:b.split("_")[0][:3]
        for b,x in R.items(): F[fam(b)]+=[np.mean(x)]*(len(x)>5)
        v=[((np.sum(x)+40*np.sum(F[fam(b)])/(len(F[fam(b)])+3))/(len(x)+40),b) for b,x in R.items() if b not in PAIR and len(x)>5]; p.g=(max(v)[1],) if v and len(s.past)>=5 and max(v)[0]>0 else ()
    def go(p,s):
        a=pick(s,PAIR)
        if a: return a
        if s.pnl<=0 and not any(x.book in p.g for x in s.mine): return pick(s,p.g)
class LateGuest(LCB):
    """the guest only fills silence: when the account has made no trade in the first two hours"""
    n=1
    def go(p,s): return pick(s,PAIR+(tuple(p.g) if s.min>=120 and not s.mine else ()))
class HourGuest(Pol):
    """for each hour the book with the best past average in that hour (shrunk) is guest, if above +3 %"""
    def day(p,s):
        T=defaultdict(list)
        for d in p.B.H:
            for b,i,r in zip(d.book.tolist(),d.i.tolist(),d.r.tolist()): T[(b,i//3600)].append(np.clip(r,-15,20))
        p.g={}
        for (b,h),v in sorted(T.items()):
            z=np.sum(v)/(len(v)+8)
            if z>max(3,p.g.get(h,(0,))[0]) and b not in PAIR: p.g[h]=(z,b)
    def go(p,s): return pick(s,PAIR+((p.g[s.t//3600][1],) if s.t//3600 in p.g else ()))
class SkipBandit(Pol):
    """per pair book and side, a discounted Thompson coin: play while a draw from its recent record is above zero"""
    def init(p): p.R=np.random.default_rng(11)
    def go(p,s):
        a=pick(s,PAIR)
        if a:
            x=s.sigs[a[0]]; q=[(x.r,len(p.B.H)) for x in s.done if x.book==s.sigs[a[0]].book]; v=[(r,1) for r,_ in q]
            for n,d in enumerate(p.B.H): m=(d.book==x.book)&(d.rr==sg(x.rr)); v+=[(r,.93**(len(p.B.H)-n)) for r in d.r[m]]
            W=sum(w for _,w in v)+4; m=(sum(np.clip(r,-12,20)*w for r,w in v)+4*3)/W
            if m+p.R.normal()*12/np.sqrt(W)*.5<0: return None
        return a
class OrderSwap(Pol):
    """learn per book whether to trust its FIRST signal of the day or only later ones"""
    def day(p,s):
        p.f={}
        for b in PAIR: v=[np.clip(h[2][b][0],-12,20) for h in s.past if b in h[2]]; p.f[b]=(sum(v)+9)/(len(v)+3)>=0
    def go(p,s):
        a=pick(s,PAIR)
        if a: b=s.sigs[a[0]].book; return a if p.f[b] or any(x.book==b for x in list(s.done)+list(s.live)) else None
class VolLine(Pol):
    """does the pair earn when the straddle has been falling or rising since the open? learned line, refuse below zero"""
    feat=True
    def day(p,s):
        P=[(d.X[k,7],np.clip(d.r[k],-12,20)) for d in p.B.H for k in np.where(np.isin(d.book,PAIR))[0]]; p.l=None
        if len(P)>=12: x,y=np.array(P).T; b=((x-x.mean())*(y-y.mean())).sum()/(((x-x.mean())**2).sum()+3*x.var()); p.l=(y.mean()-b*x.mean(),b)
    def go(p,s):
        a=pick(s,PAIR)
        if a and p.l and p.l[0]+p.l[1]*p.B.now(s,[s.sigs[a[0]]])[0,7]<0: return None
        return a
M=[CrowdLine,KinKNN,Rebound,AntiWorst,QTable,PeakStop,OneRule,Uncorr,DayMarkov,FamilyBayes,LateGuest,HourGuest,SkipBandit,OrderSwap,VolLine]
MECHS=[dict(name=c.__name__,how="",make=c) for c in M]
