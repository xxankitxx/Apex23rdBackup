from b1 import *
def sim(d,ok,stop=None):
    """walk a finished day for a panel; ok(k)->bool on trade index; returns list of results"""
    free=-1; m=[]; cap=1.
    for k in range(len(d.i)):
        if d.i[k]<=free or not ok(k): continue
        if stop and stop(m,100*(cap-1),d.i[k]/60): break
        m.append(d.r[k]); cap*=1+d.r[k]/100; free=d.o[k]
    return m,100*(cap-1)
def cs(x): return min(x,30)/100-.05*(x<0)
class PanelHedge(Pol):
    """expert weights over panels"""
    G=("c20_9y","c20_9v","fx_c20_9y","edge_gate_trail","t28_core","spot_pb45","noise_brk","sq_expand","edge_bracket_only")
    def init(p): p.E=[("apex_edge",),("spot_orb45",),PAIR]+[PAIR+(g,) for g in p.G]+[("apex_edge",g) for g in p.G]; p.w=np.zeros(len(p.E)); p.w[2]=.1; p.b=PAIR
    def day(p,s):
        if p.B.H:
            d=p.B.H[-1]
            for j,e in enumerate(p.E): u=np.isin(d.book,e); p.w[j]+=cs(sim(d,lambda k:u[k])[1])
            p.b=p.E[int(p.w.argmax())]
    def go(p,s): return pick(s,p.b)
class LearnStop(Pol):
    """choose the day-stop that would have served the pair best so far"""
    R=[None]+[(lambda m,x,t,a=a:x>=a) for a in (10,15,20,30)]+[(lambda m,x,t,a=a:x<=-a) for a in (8,15,20)]+[(lambda m,x,t,a=a:len(m)>=a) for a in (1,2,3,4)]+[(lambda m,x,t,a=a:t>=a) for a in (60,120,180,240)]
    def init(p): p.w=np.zeros(len(p.R)); p.w[0]=.1; p.c=None
    def day(p,s):
        if p.B.H:
            d=p.B.H[-1]; u=np.isin(d.book,PAIR)
            for j,e in enumerate(p.R): p.w[j]+=cs(sim(d,lambda k:u[k],e)[1])
            p.c=p.R[int(p.w.argmax())]
    def go(p,s):
        if p.c and p.c([x.r for x in s.mine],s.pnl,s.min): return None
        return pick(s,PAIR)
class Table(Pol):
    """refuse a pair trade when its cell of past pair trades has a negative shrunk average"""
    pr=4; prior=3.
    def day(p,s):
        p.t=defaultdict(list)
        for d in p.B.H:
            u=[k for k in range(len(d.i)) if d.book[k] in PAIR]; seen=[]
            for k in u: p.t[p.cell(d.book[k],d.rr[k],d.i[k],[(d.book[j],d.rr[j],d.r[j]) for j in seen if d.o[j]<=d.i[k]],d.facts)].append(d.r[k]); seen.append(k)
    def go(p,s):
        a=pick(s,PAIR)
        if a:
            x=s.sigs[a[0]]; v=p.t[p.cell(x.book,sg(x.rr),s.t,[(y.book,sg(y.rr),y.r) for y in s.done if y.book in PAIR],s.facts)]
            if (sum(v)+p.pr*p.prior)/(len(v)+p.pr)<0: return None
        return a
class Markov(Table):
    def cell(p,b,rr,i,prev,f): return (b,None if not prev else prev[-1][2]>0,None if not prev else prev[-1][1]==rr)
class KthTrade(Table):
    def cell(p,b,rr,i,prev,f): return min(len(prev),4)
class HourTab(Table):
    def cell(p,b,rr,i,prev,f): return (b,min(i//2700,6))
class DayKind(Table):
    def cell(p,b,rr,i,prev,f): return (b,f["expiry"],f["eve"],rr*np.sign(f["gap"] or 0))
def skill(past,n=20,cl=20):
    R=defaultdict(list)
    for h in past:
        for b,v in h[2].items(): R[b]+=v
    return {b:np.clip(v,-cl,cl).sum()/(len(v)+n) for b,v in R.items()}
class SkillCrowd(Pol):
    """the crowd of the last 15 minutes, each book weighted by its past average, must not lean against the trade"""
    def day(p,s): p.k=skill(s.past)
    def go(p,s):
        a=pick(s,PAIR)
        if a and p.ready:
            r=sg(s.sigs[a[0]].rr); L={(x.book,x.rr) for x in s.recent}; v=sum(sg(x)*r*p.k.get(b,0) for b,x in L)
            if v<-1: return None
        return a
class BadCrowd(Pol):
    mg=2; bl=-.3
    """contrarian: many proven losers on the same side = leave it"""
    def day(p,s): k=skill(s.past); p.bad={b for b in k if k[b]<p.bl}
    def go(p,s):
        a=pick(s,PAIR)
        if a and p.ready:
            r=s.sigs[a[0]].rr; S={x.book for x in s.recent if x.rr==r and x.book in p.bad}; O={x.book for x in s.recent if x.rr!=r and x.book in p.bad}
            if len(S)>len(O)+p.mg: return None
        return a
class GoodLive(Pol):
    """expert vote: open trades of books with a positive past, weighted; go with the vote only"""
    def day(p,s): p.k=skill(s.past)
    def go(p,s):
        a=pick(s,PAIR)
        if a and p.ready:
            r=sg(s.sigs[a[0]].rr); v=sum(sg(x.rr)*r*max(p.k.get(x.book,0),0) for x in s.live)
            if v<0: return None
        return a
class Elo(Pol):
    top=25
    """books that entered within the same 20 minutes play a match; higher result wins rating; the rating-weighted live side must not oppose"""
    def init(p): p.e=defaultdict(float)
    def day(p,s):
        if not p.B.H: return
        d=p.B.H[-1]; w=d.i//1200
        for q in np.unique(w):
            ix=np.where(w==q)[0]; res={}
            for k in ix: res.setdefault(d.book[k],[]).append(d.r[k])
            b=sorted(res); v=np.array([np.mean(res[x]) for x in b]); R=np.array([p.e[x] for x in b])
            if len(b)<2: continue
            S=(np.sign(v[:,None]-v)+1)/2; E=1/(1+10**((R-R[:,None])/400)); g=(S-E).sum(1)/len(b)*16
            for x,z in zip(b,g): p.e[x]+=z
    def go(p,s):
        a=pick(s,PAIR)
        if a and p.ready:
            r=sg(s.sigs[a[0]].rr); top=sorted(p.e,key=lambda b:-p.e[b])[:p.top]; v=[sg(x.rr)*r for x in s.live if x.book in top]
            if sum(v)<0: return None
        return a
class EloGuest(Elo):
    def go(p,s): return pick(s,PAIR+tuple(sorted((b for b in p.e if b not in PAIR),key=lambda b:-p.e[b])[:1] if p.ready else ()))
class Friends(Pol):
    """for each other book learn how pair trades did when it had signalled the same side / other side in the last 15 minutes; add the lifts"""
    def day(p,s):
        p.L={}; A=defaultdict(list); al=[]
        for d in p.B.H:
            for k in range(len(d.i)):
                if d.book[k] in PAIR:
                    r=np.clip(d.r[k],-12,20); al.append(r); m=(d.i<d.i[k])&(d.i>d.i[k]-900)
                    for key in set(zip(d.book[m].tolist(),(d.rr[m]==d.rr[k]).tolist())): A[key].append(r)
        if len(al)>15: g=np.mean(al); p.L={k:(np.sum(v)-len(v)*g)/(len(v)+15) for k,v in A.items() if len(v)>4}
    def go(p,s):
        a=pick(s,PAIR)
        if a and p.L:
            r=s.sigs[a[0]].rr; K={(x.book,x.rr==r) for x in s.recent}; v=[p.L[k] for k in K if k in p.L]
            if len(v)>3 and np.mean(v)<-.3: return None
        return a
class SPRT(Pol):
    """sequential test: a paper book joins once the odds say it earns, leaves when they say it does not"""
    def day(p,s):
        p.g=[]; 
        for b in sorted({b for h in s.past for b in h[2]}):
            if b in PAIR: continue
            z=0; st=0
            for h in s.past:
                for r in h[2].get(b,[]):
                    z+=np.clip(r,-20,20)*2/100-.02**1*.5*1   # drift 2 % v 0 with 10 % noise, per unit
                    z=min(max(z,-1.),2.)
                    if z>=1.5: st=1
                    if z<=0: st=0
            if st: p.g.append((z,b))
        p.g=[b for z,b in sorted(p.g,reverse=True)[:2]]
    def go(p,s): return pick(s,PAIR+tuple(p.g))
class Cusum(Pol):
    """each pair book is benched while its running drawdown (in trades, half a per cent a trade allowed) is deeper than 25 points; it comes back when paper trades mend it"""
    def day(p,s): pass
    def go(p,s):
        ok=[]
        for b in PAIR:
            c=0
            for r in [r for h in s.past for r in h[2].get(b,[])]+[x.r for x in s.done if x.book==b]: c=min(0,c+r-.5)
            if c>-25: ok.append(b)
        return pick(s,ok)
class Kalman(Pol):
    """each book's true average drifts; a Kalman filter tracks it; pair books trade while >0, best guest only if its lower bound >0"""
    def day(p,s):
        p.g=[];p.pp=[]
        for b in sorted({b for h in s.past for b in h[2]}|set(PAIR)):
            m,v=(2.,4.) if b in PAIR else (0.,4.)
            for h in s.past:
                v+=.3
                for r in h[2].get(b,[]): k=v/(v+144); m+=k*(np.clip(r,-30,30)-m); v*=1-k
            if b in PAIR: 
                if m>0: p.pp.append(b)
            elif m-np.sqrt(v)>0: p.g.append((m-np.sqrt(v),b))
        p.g=[b for z,b in sorted(p.g,reverse=True)[:1]]
    def go(p,s): return pick(s,p.pp+p.g)
class HMM(Pol):
    """today's tape is 'working' or 'not working'; every finished paper trade moves the belief; stand aside when 'not working' is likely"""
    def go(p,s):
        a=pick(s,PAIR)
        if a and s.done:
            lo=0.; seen={}
            for x in s.done:
                if x.o>s.t-7200:
                    k=(x.rr,x.i//300,x.r>0)                   # clones trading together count once
                    if k in seen: continue
                    seen[k]=1; lo=.95*lo+(np.log(.55/.40) if x.r>0 else np.log(.45/.60))
            if lo<-1.: return None
        return a
class SideHedge(Pol):
    """expert weights over the two sides within the day: side weights fall with losing paper trades"""
    def go(p,s):
        a=pick(s,PAIR)
        if a:
            w={"CE":0.,"PE":0.}
            for x in s.done: w[x.rr]+=np.clip(x.r,-15,15)*.5**((s.t-x.o)/3600)/15
            r=s.sigs[a[0]].rr; o="PE" if r=="CE" else "CE"
            if w[r]<w[o]-3: return None
        return a
class PageHink(Pol):
    """change detection on today's stream of all paper results: after a downward break, no buying for 45 minutes"""
    def go(p,s):
        a=pick(s,PAIR)
        if a:
            m=0;c=0;hi=0;n=0;last=-9999
            for x in s.done:
                r=np.clip(x.r,-15,15); n+=1; m+=(r-m)/n; c+=r-m+.3; hi=max(hi,c)
                if hi-c>60: last=x.o; hi=c=0;m=0;n=0
            if s.t-last<2700: return None
        return a
class Hedger(Pol):
    """learn the book that wins on the days the pair loses; it may trade only while the account is down today"""
    def day(p,s):
        p.g=[]
        P=[100*(np.prod([1+r/100 for b in PAIR for r in h[2].get(b,[])])-1) for h in s.past]; v=[]
        for b in sorted({b for h in s.past for b in h[2]}):
            if b in PAIR: continue
            x=[np.clip(np.sum(h[2][b]),-30,30) for h,q in zip(s.past,P) if q<0 and b in h[2]]
            if len(x)>=3: v.append((np.sum(x)/(len(x)+3),b))
        p.g=[b for z,b in sorted(v,reverse=True)[:1] if z>0]
    def go(p,s): return pick(s,PAIR+tuple(p.g if s.pnl<0 else ()))
class ExitBandit(Pol):
    """each trade also teaches which exit; pull the exit with the best optimistic average of the account's own trades"""
    A=("own","stop -10","sell +15","sell +20, stop -10")
    def init(p): p.h={e:[2.] for e in p.A}; p.m=[]
    def day(p,s): 
        for x in p.m: p.h[x.exit].append(x.r)
        p.m=[]
    def go(p,s):
        p.m=s.mine; a=pick(s,PAIR)
        if a: n=sum(map(len,p.h.values())); return a[0],max(p.A,key=lambda e:np.mean(p.h[e])+3*np.sqrt(np.log(n+1)/len(p.h[e])))
class NextBest(Pol):
    """collaborative filter: day x book table, two hidden factors; today's finished books place today, and each book's expected day follows"""
    def day(p,s):
        p.V=None
        if len(s.past)<6: return
        p.bk=sorted({b for h in s.past for b in h[2]}); A=np.array([[np.clip(np.sum(h[2][b]),-30,30) if b in h[2] else np.nan for b in p.bk] for h in s.past]); p.mu=np.nanmean(A,0); A=np.nan_to_num(A-p.mu); u,q,v=np.linalg.svd(A,full_matrices=False); p.V=v[:2].T*q[:2]/np.sqrt(len(A))
    def go(p,s):
        a=pick(s,PAIR)
        if a and p.V is not None:
            R=defaultdict(float)
            for x in s.done: R[x.book]+=np.clip(x.r,-15,15)
            ix=[j for j,b in enumerate(p.bk) if b in R]
            if len(ix)>10:
                V=p.V[ix]; z=np.linalg.solve(V.T@V+300*np.eye(2),V.T@(np.clip([R[p.bk[j]] for j in ix],-30,30)-p.mu[ix])); b=s.sigs[a[0]].book
                if b in p.bk and p.mu[p.bk.index(b)]+p.V[p.bk.index(b)]@z<0: return None
        return a
M=[PanelHedge,LearnStop,Markov,KthTrade,HourTab,DayKind,SkillCrowd,BadCrowd,GoodLive,Elo,EloGuest,Friends,SPRT,Cusum,Kalman,HMM,SideHedge,PageHink,Hedger,ExitBandit,NextBest]
MECHS=[dict(name=c.__name__,how="",make=c) for c in M]
