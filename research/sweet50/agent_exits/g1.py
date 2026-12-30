from fast import *
import sys
PAIR=("apex_edge","spot_orb45")
def mk(fn,books=PAIR):
    def make():
        st={}
        def p(s):
            if st.get("day")!=s.day: st["day"]=s.day; st["new"]=1
            for b in books:
                for k,x in enumerate(s.sigs):
                    if x.book==b: return k,fn(s,x,st)
        return p
    return make
O='own';S10='stop -10';S5='stop -5';T5='sell +5, stop -10';T8='sell +8, stop -10';T10='sell +10, stop -10';T15='sell +15, stop -10';T20='sell +20, stop -10';K10='after +10 keep +3';K5='after +5 keep +1';W10='wait for +10, stop -30';W5='wait for +5, stop -30'
g=lambda x,k,d=0: d if x.f.get(k) is None else x.f[k]
sg=lambda x: 1 if x.rr=='CE' else -1
def cover(s,x,st,margin=1,base=S10):
    if s.pnl>=0: return base
    for t,e in((5,T5),(8,T8),(10,T10),(15,T15)):
        if (1+s.pnl/100)*(1+t/100)>=1+margin/100: return e
    return base
def strad(s,n=15):
    a=s.straddle; 
    if len(a)<=n or not np.isfinite(a[-1]) or not np.isfinite(a[-1-n]): return 0
    return 100*(a[-1]/a[-1-n]-1)
def lastres(s): return s.mine[-1].r if s.mine else None
def streak(s):
    n=0
    for m in reversed(s.mine):
        if m.r>0:break
        n+=1
    return n
def paper(s,win=3600): return [t.r for t in s.done if t.o>=s.t-win]
def pastr(s,b,n):
    v=[]
    for d,f,B_ in reversed(s.past):
        v=B_.get(b,[])+v
        if len(v)>=n: break
    return v[-n:]
V={}
def add(n,fn,books=PAIR): V[n]=(fn,books)
for a,b in((S10,T15),(T15,S10),(S10,T10),(T10,S10),(S10,S5),(T15,S5),(S10,K10),(K10,S10)):
    add(f"green {a} / red-flat {b}",lambda s,x,st,a=a,b=b: a if s.pnl>0 else b)
for m in(0,1,3,5):add(f"cover hole {m}",lambda s,x,st,m=m:cover(s,x,st,m)); add(f"cover hole {m} base15",lambda s,x,st,m=m:cover(s,x,st,m,T15))
for lo in(5,8,10,15,20):
  for e in(S5,T5,T8,T10,K5,K10): add(f"day>={lo} then {e}",lambda s,x,st,lo=lo,e=e: e if s.pnl>=lo else S10); 
for e in(S5,T5): add(f"cushion 1..11 {e}",lambda s,x,st,e=e: e if 1<=s.pnl<=11 else S10)
add("book",lambda s,x,st: S10 if x.book=="apex_edge" else T15)
add("book K10",lambda s,x,st: S10 if x.book=="apex_edge" else K10)
for h1,h2 in((60,200),(105,240),(45,285)):
  add(f"hours {h1},{h2} own/15/10",lambda s,x,st,h1=h1,h2=h2: S10 if s.min<h1 else T15 if s.min<h2 else T10)
  add(f"hours {h1},{h2} own/K10/15",lambda s,x,st,h1=h1,h2=h2: S10 if s.min<h1 else K10 if s.min<h2 else T15)
for e in(W10,W5,T10,T15,S5,'wait for +10, no stop'):
  add(f"exp {e}",lambda s,x,st,e=e: e if s.facts['expiry'] else S10); add(f"eve {e}",lambda s,x,st,e=e: e if s.facts['eve'] else S10); add(f"exp+eve {e}",lambda s,x,st,e=e: e if s.facts['eve'] or s.facts['expiry'] else S10)
for c in(9,10,11,12,14):
  for e in(T10,T15,K10): add(f"calm rv<{c} {e}",lambda s,x,st,c=c,e=e: e if g(x,'rv15_spot',10)<c else S10)
for c in(15,16,17):
  for a,b in((T15,S10),(S10,T15),(T10,S10),(S10,T10)): add(f"vix>{c} {a} else {b}",lambda s,x,st,c=c,a=a,b=b: a if g(x,'vix',16)>c else b)
for c in(-3,-1,0,1):
  for a,b in((T15,S10),(S10,T15),(T10,S10),(S10,T10)): add(f"strad15<{c} {a} else {b}",lambda s,x,st,c=c,a=a,b=b: a if strad(s)<c else b)
if __name__=="__main__":
    base=None; R=[]
    for n,(f,b) in V.items():
        r=frun(mk(f,b),b); a=B.stat(r); R.append((a['score'],n,a,B.stat(r,H)['score'],B.stat(r,Z)['score']))
    print(len(R))
    for sc,n,a,h,z in sorted(R,key=lambda q:-q[0]): print(f"{n[:52]:52} {sc:+.2f} [{h:+.2f} {z:+.2f}] lost {a['lost']}/{a['n']} days {a['dwon']}-{a['dlost']} worst {a['worst']:+.0f} money {a['money']:+.2f} no3 {a['no3']:+.2f}")
