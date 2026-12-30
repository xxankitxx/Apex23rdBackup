from kit import *
W3=PAIR+(LEAD,); T=[]
def add(n,ok=lambda a,x:True,panel=PAIR,ex="own"): T.append((n,G(ok,panel,ex)))
# neighbours of wide-behind + stop
for thr in(-10,-5,0.001,5):
    for st in(8,12,15,20,25): add(f"WB<{thr} stop{st}",lambda a,x,st=st:a.pnl<st,panel=lambda a,thr=thr:W3 if a.pnl<thr else PAIR)
# helper choice
for h in("c20_9s","edge_gate_only","edge_gate_trail","t28_tt8","fx_c20_9y","c20_9e","thr_sis","spot_pb45","m2.0_s0.5_trend","ch_break","c20_9v","rx_c20_9y"): 
    add(f"helper {h}",lambda a,x:a.pnl<15,panel=lambda a,h=h:PAIR+(h,) if a.pnl<0 else PAIR)
# combos on it
WB=lambda a:W3 if a.pnl<0 else PAIR
add("WB+big win done+15",lambda a,x:a.pnl<15 and (not a.green or a.last.r<15 or a.since>=60),panel=WB)
add("WB+rest30win+15",lambda a,x:a.pnl<15 and (not a.green or a.since>=30),panel=WB)
add("WB+rest30win",lambda a,x:(not a.green or a.since>=30),panel=WB)
add("WB+first green",lambda a,x:a.pnl<=0,panel=WB)
add("WB+leaderloss cap2 +15",lambda a,x:a.pnl<15 and (x.book!=LEAD or sum(m.book==LEAD and m.r<=0 for m in a.m)<2),panel=WB)
add("WB+floor-20 pair only+15",lambda a,x:a.pnl<15,panel=lambda a:W3 if -20<a.pnl<0 else PAIR)
add("WB+15 exits sell+15 behind",lambda a,x:a.pnl<15,panel=WB,ex=lambda a,x:"sell +15" if a.pnl<0 else "own")
add("WB+15 all sell15",lambda a,x:a.pnl<15,panel=WB,ex="sell +15")
add("WB+15 stop-10",lambda a,x:a.pnl<15,panel=WB,ex="stop -10")
add("WB+15 ahead sell10",lambda a,x:a.pnl<15,panel=WB,ex=lambda a,x:"sell +10" if a.pnl>0 else "own")
add("WB+15 lastleg",lambda a,x:a.pnl<15,panel=WB,ex=lambda a,x:"sell +10" if a.pnl>5 else "sell +15" if a.n==0 else "own")
add("WB+falls goal",lambda a,x:a.pnl<(20 if a.min<120 else 15 if a.min<225 else 5),panel=WB)
add("WB+after win opp",lambda a,x:a.pnl<15 and (not a.green or x.rr!=a.last.rr),panel=WB)
