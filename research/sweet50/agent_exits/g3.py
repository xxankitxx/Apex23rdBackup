from g2 import *
import g1; V=g1.V; V.clear()
def green(e=T8,lo=5): return lambda s,x,st: e if s.pnl>=lo else None
def weak(c=15,e=S5): return lambda s,x,st: e if abs(g(x,'mv300',20))<c else None
def exp(e=N0): return lambda s,x,st: e if s.facts['expiry'] else None
def cov(m=1): return lambda s,x,st: (lambda q:q if q!=S10 else None)(cover(s,x,st,m)) if s.pnl<0 else None
def orb15(s,x,st): return T15 if x.book!="apex_edge" else None
def mid(s,x,st): return K10 if 60<=s.min<200 else T15 if s.min>=200 else None
def ch(*f):
    def q(s,x,st):
        for a in f:
            e=a(s,x,st)
            if e: return e
        return S10
    return q
for c in(8,10,12,18,20,25): add(f"weak5m<{c} S5",ch(weak(c)))
for c in(10,15,20): add(f"weak5m<{c} skip-proxy sell3",ch(weak(c,'sell +3')))
def wk15(s,x,c): a=s.spot; return len(a)>15 and np.isfinite(a[-1]-a[-15]) and abs(a[-1]-a[-15])<c
for c in(8,15,25): 
  for e in(S5,T8,T15): add(f"weak15m<{c} {e}",lambda s,x,st,c=c,e=e:e if wk15(s,x,c) else S10)
def wk1(s,x,c): a=s.spot; return len(a)>6 and np.isfinite(a[-1]-a[-6]) and abs(a[-1]-a[-6])<c
for c in(8,12,16): add(f"weak last 5 min spot<{c} S5",lambda s,x,st,c=c:S5 if wk1(s,x,c) else S10)
W={"G":green(),"W":weak(),"X":exp(),"C":cov(),"B":orb15,"H":mid,"G10":green(T10,5),"G5":green(T5,5),"X30":exp(W10),"Xe":lambda s,x,st:W10 if s.facts['expiry'] or s.facts['eve'] else None}
for c in["C G","W G","W C G","G W C","X G","X W G","X W C G","G X","B G","B C G","H G","H C","W C","X C G","X30 G","X30 W G","Xe G","W G10","W G5","W G5 C","G10 C","G5 C"]: add("+".join(c.split()),ch(*[W[i] for i in c.split()]))
A=PAIR
for bs in(A+("m2.0_s0.6",),A+("ch_break",),A+("edge_gate_trail",),A+("sq_expand",),A+("c20_9s",),A+("m2.0_s0.6","ch_break"),("apex_edge",),("spot_orb45","apex_edge")):
    for c in["","G","W G","C G","G10","G5"]:
        add("SET "+"+".join(bs)[10:]+" "+c,ch(*[W[i] for i in c.split()]),bs)
for bk in("c20_9s","c20_9y","ch_break"):
  bs=A+(bk,)
  add(f"trend {bk} own, green stop5",lambda s,x,st:(S5 if s.pnl>=5 else O) if x.book not in A else S10,bs)
  add(f"trend {bk} green>=5 T10",lambda s,x,st:(T8 if s.pnl>=5 else O) if x.book not in A else (T8 if s.pnl>=5 else S10),bs)
  add(f"trend {bk} only stop5",lambda s,x,st:S5 if x.book not in A else S10,bs)
for t in(195,240,285):
  add(f"late>{t} red wait10",lambda s,x,st,t=t:W10 if s.min>=t and s.pnl<0 else S10); add(f"late>{t} red own; green T5",lambda s,x,st,t=t:T5 if s.min>=t and s.pnl>0 else S10)
  add(f"late>{t} T15",lambda s,x,st,t=t:T15 if s.min>=t else S10)
def bookday(s,x): v=[t.r for t in s.done if t.book==x.book]; return v
for e in(T8,T10,T15,K10): add(f"book paper-won last today {e}",lambda s,x,st,e=e:e if (bookday(s,x) or [-1])[-1]>0 else S10); add(f"book paper-lost last today {e}",lambda s,x,st,e=e:e if (bookday(s,x) or [1])[-1]<=0 else S10)
def sideday(s,x): v=[t.r for t in s.done if t.rr==x.rr and t.o>=s.t-3600]; return np.mean(v) if len(v)>=5 else 0
for e in(T10,T15,S5): add(f"side losing on paper 60m {e}",lambda s,x,st,e=e:e if sideday(s,x)<0 else S10); add(f"side winning on paper 60m {e}",lambda s,x,st,e=e:e if sideday(s,x)>0 else S10)
def need(s,room): return room
for tgt in(10,15,20):
  def f(s,x,st,tgt=tgt):
    n=100*((1+tgt/100)/(1+s.pnl/100)-1)
    return T5 if n<=5 else T8 if n<=8 else T10 if n<=10 else T15 if n<=15 else S10
  add(f"aim day {tgt}",f)
def wday(s):
    v=[]
    for d,f,b in s.past[-5:]: v+=b.get("apex_edge",[])+b.get("spot_orb45",[])
    return np.mean(v) if v else 0
for e in(T15,T10): add(f"cold 5 days {e}",lambda s,x,st,e=e:e if wday(s)<2 else S10); add(f"hot 5 days {e}",lambda s,x,st,e=e:e if wday(s)>=4 else S10)
def past_exp(s): return 1
def losers(s): return sum(m.r<=0 for m in s.mine)
for k in(1,2): 
  for e in(T8,T10,T15): add(f"exact losers>=wins, >={k} {e}",lambda s,x,st,k=k,e=e:e if losers(s)>=k and s.pnl<0 else S10)
for e in(T5,T8,T10): add(f"two wins today {e}",lambda s,x,st,e=e:e if len(s.mine)-losers(s)>=2 else S10); add(f"won first trade {e}",lambda s,x,st,e=e:e if s.mine and s.mine[0].r>0 else S10)
def mvv(s,x):
    a=s.spot[-30:]; b=s.straddle; a=a[np.isfinite(a)]; b=b[np.isfinite(b)]
    return (a.max()-a.min())/(b[-1]) if len(a) and len(b) else .2
for c in(.1,.15,.2): 
  for e in(T15,T10,S5): add(f"range30/straddle<{c} {e}",lambda s,x,st,c=c,e=e:e if mvv(s,x)<c else S10); 
if __name__=="__main__":
    R=[]
    for n,(f,b) in V.items():
        r=frun(mk(f,b),b); a=B.stat(r); R.append((a['score'],n,a,B.stat(r,H)['score'],B.stat(r,Z)['score']))
    print(len(R))
    for sc,n,a,h,z in sorted(R,key=lambda q:-q[0]): print(f"{n[:48]:48} {sc:+.2f} [{h:+.2f} {z:+.2f}] {a['lost']}/{a['n']} d {a['dwon']}-{a['dlost']} w {a['worst']:+.0f} m {a['money']:+.2f} no3 {a['no3']:+.2f}")
