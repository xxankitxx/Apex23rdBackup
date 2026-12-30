import sys; sys.path.insert(0,"D:/ApexOptions/research/sweet50/agent_record")
import mech; from mech import *
MECHS=[]
def add(n,*a,cls=Panel,**k): MECHS.append(dict(name=n,how="",make=lambda:cls(*a,**k)))
for t in(3,5,6,8,12): add(f"crowd {t}",info=lambda p,f:bad(p),gate=lambda s,x,G,t=t:lean(s,x,G)<=t)
for n in(8,10,20,25): add(f"crowd4 worst{n}",info=lambda p,f,n=n:bad(p,n),gate=lambda s,x,G:lean(s,x,G)<=4)
add("crowd4 warm6",info=lambda p,f:bad(p),gate=lambda s,x,G:lean(s,x,G)<=4)
add("veto warm6",info=IV,gate=V)
add("bench warm3",rest,warm=3); add("stop warm3",info=goodday,stop=lambda s,i:s.pnl>=i,warm=3)
add("b+v+s warm3",rest,IV,V,G_,warm=3); add("b+v warm3",rest,IV,V,warm=3); add("b+s warm3",rest,IV,stop=G_,warm=3)
add("crowd+rest warm3",rest,IV,K,warm=3); add("crowd+stop warm3",None,IV,K,G_,warm=3)
add("crowd+veto",None,IV,lambda s,x,i:K(s,x,i) and V(s,x,i))
add("crowd+rest+stop",rest,IV,K,G_)
add("crowd+rest+veto",rest,IV,lambda s,x,i:K(s,x,i) and V(s,x,i))
