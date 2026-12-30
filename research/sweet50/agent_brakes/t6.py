from kit import *
from t4 import min_eq,strad,past
L="c20_9s"; W3=PAIR+(L,); T=[]
def add(n,ok=lambda a,x:True,panel=PAIR,ex="own"): T.append((n,G(ok,panel,ex)))
WB=lambda a:W3 if a.pnl<0 else PAIR
sb=lambda a,x:"sell +15" if a.pnl<0 else "own"
def repair(a,x):
    if a.pnl>=0: return "own"
    need=((1/(1+a.pnl/100))-1)*100+3
    return "sell +"+str(next((z for z in(5,8,10,15,20,30) if z>=need),30))
def q(n,ok=lambda a,x:True,ex="own",panel=WB): add("CU "+n,ok,panel,ex)
q("bare"); q("bare sb",ex=sb)
for k in(6,8,11,15): q(f"cushion{k}",lambda a,x,k=k:a.pnl<=0 or a.pnl>=k)
q("cushion11 sb",lambda a,x:a.pnl<=0 or a.pnl>=11,sb)
q("cushion11 repair",lambda a,x:a.pnl<=0 or a.pnl>=11,repair)
q("cushion11 goal30 sb",lambda a,x:a.pnl<=0 or 11<=a.pnl<30,sb)
q("goal20 repair",lambda a,x:a.pnl<20,repair)
q("goal25 sb",lambda a,x:a.pnl<25,sb)
q("goal30 sb",lambda a,x:a.pnl<30,sb)
q("ratchet",lambda a,x:a.peak<15 or a.pnl>=a.peak*2/3)
q("ratchet sb",lambda a,x:a.peak<15 or a.pnl>=a.peak*2/3,sb)
q("big win done",lambda a,x:not any(m.r>=15 for m in a.m))
q("big win done if green",lambda a,x:a.pnl<=0 or not any(m.r>=15 for m in a.m))
q("w>l stop",lambda a,x:a.w<=a.l)
q("1 win/half day",lambda a,x:a.pnl<0 or not any(m.r>0 and (m.o//60<165)==(a.min<165) for m in a.m))
q("goal shrinks w losses",lambda a,x:a.pnl<max(20-5*a.l,1))
q("goal shrinks w trades",lambda a,x:a.pnl<(25,25,20,15,10,5,3)[min(a.n,6)])
q("goal shrinks w trades sb",lambda a,x:a.pnl<(25,25,20,15,10,5,3)[min(a.n,6)],sb)
q("goal20 w-loss skip sb: after win skip next",lambda a,x:a.pnl<20 and (a.pnl<0 or not a.green or any(o.book==x.book and o.i>a.last.o for o in list(a.s.live)+a.paper((x.book,),a.last.o))),sb)
q("ahead: morning trend",lambda a,x:a.pnl<=0 or sgn(x.rr)*(a.spot(a.s.t)-a.spot(60))>0)
q("ahead: friends>foes",lambda a,x:a.pnl<=0 or a.friends(x.rr)>a.foes(x.rr))
q("ahead: rest30",lambda a,x:a.pnl<=0 or a.since>=30)
q("ahead: rest30 goal20 sb",lambda a,x:a.pnl<=0 or (a.since>=30 and a.pnl<20),sb)
q("ahead: flip only",lambda a,x:a.pnl<=0 or x.rr!=a.last.rr)
q("ahead: flip only goal20 sb",lambda a,x:a.pnl<=0 or (x.rr!=a.last.rr and a.pnl<20),sb)
q("goal20 sb last3",lambda a,x:a.pnl<(10 if sum(past(a.s)[-3:])<0 else 25),sb)
SW=lambda a:tuple(L if any(m.book==b and m.r<=0 for m in a.m) else b for b in PAIR)
add("swap lost book for leader",panel=SW); add("swap lost book, goal15",lambda a,x:a.pnl<15,SW)
add("swap if last lost",panel=lambda a:tuple(L if a.red and a.last.book==b else b for b in PAIR))
add("losers add leader even ahead goal15",lambda a,x:a.pnl<15,lambda a:W3 if a.l else PAIR)
for h in("c20_9y","c20_9v","c20_9e","t28_tt8","fx_c20_9y"): add(f"goal20 sb helper {h}",lambda a,x:a.pnl<20,lambda a,h=h:PAIR+(h,) if a.pnl<0 else PAIR,sb)
add("goal20 sb no helper",lambda a,x:a.pnl<20,PAIR,sb)
add("goal20 sb last hour none",lambda a,x:a.pnl<20 and a.min<315,WB,sb)
add("double goal: 20 morning, any green pm",lambda a,x:a.pnl<20 and (a.min<225 or a.pnl<=0),WB,sb)
