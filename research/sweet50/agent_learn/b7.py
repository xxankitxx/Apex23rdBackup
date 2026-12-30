from b5 import *
class DoubtExit(BigLoss):
    """instead of refusing, a doubtful trade is only given a quick exit"""
    q=.3; ex="after +5 keep +1"
    def go(p,s): a=pick(s,PAIR); return None if a is None else (a if Gate.go(p,s) else (a[0],p.ex))
class DoubtExit2(DoubtExit): ex="sell +10, stop -10"
class LockTight(PeakStop):
    """past the usual best point the pair may go on, but with a 5 % stop"""
    def go(p,s): a=pick(s,PAIR); return None if a is None else (a if PeakStop.go(p,s) else (a[0],"stop -5"))
class GuestGate(LCB):
    """the best lower-bound guest, but only its signals that a stop-loss model finds among the safest third, one a day"""
    feat=True
    def init(p): p.m=BigLoss(); p.m.q=.67
    def go(p,s):
        a=pick(s,PAIR); b=pick(s,p.g) if a is None and not any(x.book in p.g for x in s.mine) else None
        if b and p.m.B.day is not None: 
            p.m.B.see(s) if p.m.B.day==s.day else p.m(s)
            if p.m.m is None or p.m.m(p.m.sc(p.m.B.now(s,[s.sigs[b[0]]])))[0]<p.m.th: b=None
        else: p.m(s)
        return a or b
class Sameside(Pol):
    """regret matching: after each finished day compare 'follow', 'only first side of the day', 'only the opposite of the last loser' and play by regret"""
    def ok(p,j,m,rr): return j==0 or not m or (j==1 and rr==m[0][0]) or (j==2 and (m[-1][1]>0 or rr!=m[-1][0]))
    def init(p): p.G=np.zeros(3); p.j=0
    def day(p,s):
        if p.B.H:
            d=p.B.H[-1]; v=[]
            for j in range(3):
                free=-1; cap=1; m=[]
                for k in np.where(np.isin(d.book,PAIR))[0]:
                    if d.i[k]>free and p.ok(j,m,d.rr[k]): m.append((d.rr[k],d.r[k])); cap*=1+d.r[k]/100; free=d.o[k]
                v.append(cs(100*(cap-1)))
            p.G=np.maximum(p.G+np.array(v)-v[p.j],0); p.j=int(p.G.argmax()) if p.G.max()>.05 else p.j
    def go(p,s):
        a=pick(s,PAIR); m=[(sg(x.rr),x.r) for x in s.mine]
        return a if a and p.ok(p.j,m,sg(s.sigs[a[0]].rr)) else None
class C_LossBad(Combo): parts=(BigLoss,BadCrowd)
class C_PeakBad2(Combo): parts=(PeakStop,BadCrowd)
class C_Doubt:
    def __init__(p): p.a=PeakStop(); p.b=Elo(); p.c=BigLoss()
    def __call__(p,s): x=p.a(s); y=p.b(s); z=p.c(s); return x if x and (y or z) else None
M=[DoubtExit,DoubtExit2,LockTight,GuestGate,Sameside,C_LossBad,C_PeakBad2,C_Doubt]
MECHS=[dict(name=c.__name__,how="",make=c) for c in M]
