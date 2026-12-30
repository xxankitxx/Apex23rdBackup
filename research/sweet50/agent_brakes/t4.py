from kit import *
L="c20_9s"; W3=PAIR+(L,); T=[]
def add(n,ok=lambda a,x:True,panel=PAIR,ex="own"): T.append((n,G(ok,panel,ex)))
WB=lambda a:W3 if a.pnl<0 else PAIR
def past(s,b=PAIR): return [sum(sum(d[2].get(q,[])) for q in b) for d in s.past]
for nm,P in(("P",PAIR),("T",W3)):
    def q(n,ok=lambda a,x:True,ex="own",P=P,nm=nm): add(nm+" "+n,ok,P,ex)
    # paper proof and second chances
    q("after 2 losses wait for pair paper win",lambda a,x:a.ls<2 or any(t.r>0 for t in a.paper(PAIR,a.last.o)))
    q("after win wait for pair paper loss",lambda a,x:not a.green or any(t.r<=0 for t in a.paper(PAIR,a.last.o)))
    q("after win wait any-book tide turn",lambda a,x:not a.green or a.friends(x.rr)<a.foes(x.rr)*1.0+1)
    q("after win need more friends than foes",lambda a,x:not a.green or a.friends(x.rr)>a.foes(x.rr))
    q("after loss need friends>foes",lambda a,x:not a.red or a.friends(x.rr)>a.foes(x.rr))
    q("target=yesterday-based",lambda a,x:a.pnl<(10 if (past(a.s) or [0])[-1]<0 else 25))
    q("target=median past best",lambda a,x:a.pnl<max(8,sorted(past(a.s))[int(len(past(a.s))*.6)] if len(a.s.past)>=5 else 15))
    q("fast loss long rest",lambda a,x:not a.red or a.last.o-a.last.i>300 or a.since>=30)
    q("slow loss long rest",lambda a,x:not a.red or a.last.o-a.last.i<600 or a.since>=30)
    q("quick win done",lambda a,x:not any(m.r>0 and m.o-m.i<900 for m in a.m))
    q("one rest at first win till 60m",lambda a,x:not(a.w==1 and a.green) or a.since>=60)
    q("noon settle: after 12 stop if green",lambda a,x:a.min<165 or a.pnl<=0)
    q("stop at +5 after 11",lambda a,x:a.min<105 or a.pnl<5)
    q("time in market 60",lambda a,x:sum(m.o-m.i for m in a.m)<3600 or a.pnl<0)
    q("recovered -> stop",lambda a,x:not(a.pnl>0 and a.m and min_eq(a)<0))
    q("recovered -> +10 only",lambda a,x:not(a.pnl>8 and min_eq(a)<0) and a.pnl<20)
    q("both sides won",lambda a,x:len({m.rr for m in a.m if m.r>0})<2)
    q("both books/any two won",lambda a,x:len({m.book for m in a.m if m.r>0})<2)
    q("ahead need slower 1/hr",lambda a,x:a.pnl<=0 or not any(m.i//3600==a.s.t//3600 for m in a.m))
    q("cushion: pnl>10 trade only",lambda a,x:a.pnl<=0 or a.pnl>=11)
    q("dead zone reverse: 0<pnl<8 go",lambda a,x:a.pnl<8)
    q("straddle: after win need expansion",lambda a,x:not a.green or strad(a)>0)
    q("straddle: after win need contraction",lambda a,x:not a.green or strad(a)<=0)
    q("ahead: only with morning trend",lambda a,x:a.pnl<=0 or sgn(x.rr)*(a.spot(a.s.t)-a.spot(60))>0)
    q("ahead: only against day move",lambda a,x:a.pnl<=0 or sgn(x.rr)*(a.spot(a.s.t)-a.spot(60))<0)
    q("near eq: day wins by exits",ex=lambda a,x:"own" if a.pnl<0 else "sell +15" if a.pnl<10 else "sell +8, stop -10")
    q("tight when up: after+10keep3",ex=lambda a,x:"after +10 keep +3" if a.pnl>=10 else "own")
    q("exit chases goal15",lambda a,x:a.pnl<15,ex=lambda a,x:"sell +"+str(min((3,5,8,10,15,20,30),key=lambda z:(z<15-a.pnl,z) )))
def min_eq(a):
    c=1;v=0
    for m in a.m: c*=1+m.r/100; v=min(v,c-1)
    return v
def strad(a):
    z=a.s.straddle
    if len(z)<16: return 0
    v=float(z[-1]-z[-16]); return v if v==v else 0
