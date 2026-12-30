from kit import *
from t4 import min_eq,strad,past
L="c20_9s"; W3=PAIR+(L,); T=[]
def add(n,ok=lambda a,x:True,panel=PAIR,ex="own"): T.append((n,G(ok,panel,ex)))
WB=lambda a:W3 if a.pnl<0 else PAIR
g15=lambda a,x:a.pnl<15
sb=lambda a,x:"sell +15" if a.pnl<0 else "own"
add("9s WB15 sell15 behind",g15,WB,sb)
add("9s WB15 sell20 behind",g15,WB,lambda a,x:"sell +20" if a.pnl<0 else "own")
add("9s WB15 sell10 behind",g15,WB,lambda a,x:"sell +10" if a.pnl<0 else "own")
add("9s WB20 sell15 behind",lambda a,x:a.pnl<20,WB,sb)
add("9s WB12 sell15 behind",lambda a,x:a.pnl<12,WB,sb)
add("9v WB15 sell15 behind",g15,lambda a:PAIR+("c20_9v",) if a.pnl<0 else PAIR,sb)
add("9e WB15 sell15 behind",g15,lambda a:PAIR+("c20_9e",) if a.pnl<0 else PAIR,sb)
add("ladder helpers",g15,lambda a:PAIR if a.pnl>=0 else W3 if a.pnl>-12 else W3+("t28_tt8","edge_gate_trail"))
add("ladder helpers2",g15,lambda a:PAIR if a.pnl>=0 else PAIR+("edge_gate_trail",) if a.pnl>-12 else W3)
def star(a,k=3):
    R={}
    for t in a.s.done: R.setdefault(t.book,[]).append(t.r)
    z=[(sum(v),b) for b,v in R.items() if len(v)>=k and sum(r>0 for r in v)/len(v)>=.6 and b not in PAIR]
    return (max(z)[1],) if z else ()
add("behind: day's best paper book",g15,lambda a:PAIR+star(a) if a.pnl<0 else PAIR)
add("behind: day's best paper book k2",g15,lambda a:PAIR+star(a,2) if a.pnl<0 else PAIR)
def repair(a,x):
    if a.pnl>=0: return "own"
    need=((1/(1+a.pnl/100))-1)*100+3
    return "sell +"+str(next((z for z in(5,8,10,15,20,30) if z>=need),30))
add("repair trade to green",g15,WB,repair); add("repair trade P",g15,PAIR,repair)
add("helper leads when behind",g15,lambda a:(L,)+PAIR if a.pnl<0 else PAIR)
add("helper alone when behind",g15,lambda a:(L,) if a.pnl<0 else PAIR)
add("helper after 2 losses",g15,lambda a:W3 if a.l>=2 else PAIR)
add("helper till its loss",g15,lambda a:W3 if a.pnl<0 and not any(m.book==L and m.r<=0 for m in a.m) else PAIR)
add("helper other side of loss",lambda a,x:g15(a,x) and (x.book!=L or x.rr!=a.ll.rr),WB)
add("helper same side of loss",lambda a,x:g15(a,x) and (x.book!=L or x.rr==a.ll.rr),WB)
def latch():
    st={}
    def p(s):
        a=A(s)
        if st.get("d")!=s.day: st["d"]=s.day; st["on"]=False
        if a.pnl<0: st["on"]=True
        if a.pnl>=15: return None
        for b in (W3 if st["on"] else PAIR):
            for k,x in enumerate(s.sigs):
                if x.book==b: return k,"own"
    return p
T.append(("latched helper",latch))
add("helper before 13:15",g15,lambda a:W3 if a.pnl<0 and a.min<240 else PAIR)
add("helper before 12:00",g15,lambda a:W3 if a.pnl<0 and a.min<165 else PAIR)
add("helper w/ friends",lambda a,x:g15(a,x) and (x.book!=L or a.friends(x.rr)>a.foes(x.rr)),WB)
add("helper rest15 after loss",lambda a,x:g15(a,x) and (x.book!=L or a.since>=15),WB)
add("goal by first trade 20/5",lambda a,x:a.pnl<(20 if a.n and a.m[0].r>0 else 5),WB)
add("goal by first trade 10/20",lambda a,x:a.pnl<(10 if a.n and a.m[0].r>0 else 20),WB)
add("recovered stop else 20",lambda a,x:not(a.pnl>0 and min_eq(a)<0) and a.pnl<20,WB)
add("recovered stop else 20 sb",lambda a,x:not(a.pnl>0 and min_eq(a)<0) and a.pnl<20,WB,sb)
add("bonus lap",lambda a,x:a.pnl<15 or (a.pnl>=30 and a.ws>=1),WB)
add("bonus lap P only",lambda a,x:a.pnl<15 or a.pnl>=30,PAIR)
add("goal expiry10 eve15 else20",lambda a,x:a.pnl<(10 if a.s.facts["expiry"] else 15 if a.s.facts["eve"] else 20),WB)
add("goal by last3 pair",lambda a,x:a.pnl<(10 if sum(past(a.s)[-3:])<0 else 20),WB)
add("quiet call-up: idle30 or behind",g15,lambda a:W3 if a.pnl<0 or (a.pnl<=0 and a.min>=60) else PAIR)
add("call-up 1st trade too, sb",g15,lambda a:W3 if a.pnl<=0 else PAIR,lambda a,x:"sell +15" if a.pnl<=0 else "own")
add("call-up all to 15, sell15 L",g15,W3,lambda a,x:"sell +15" if x.book==L else "own")
add("after goal: scalp8",lambda a,x:True,WB,lambda a,x:"sell +8, stop -10" if a.pnl>=15 else "own")
add("after goal: keep",lambda a,x:a.pnl>=15 or True,WB,lambda a,x:"after +5 keep +1" if a.pnl>=15 else sb(a,x))
add("ahead: orb only",g15,lambda a:W3 if a.pnl<0 else PAIR if a.n==0 else ("spot_orb45",))
add("ahead: pullback only",g15,lambda a:W3 if a.pnl<0 else PAIR if a.n==0 else ("apex_edge",))
add("late lunch pause red",lambda a,x:g15(a,x) and not(150<=a.min<210),WB)
add("no trade after 14:15 unless red",lambda a,x:g15(a,x) and (a.min<300 or a.pnl<0),WB)
add("floor -20 out",lambda a,x:g15(a,x) and a.pnl>-20,WB)
add("floor -15 out",lambda a,x:g15(a,x) and a.pnl>-15,WB)
add("5 trades max",lambda a,x:g15(a,x) and a.n<5,WB)
