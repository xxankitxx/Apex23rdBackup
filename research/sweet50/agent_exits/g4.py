from g3 import *
import g1; V=g1.V; V.clear()
for lo in(1,2,3,4,6,7): 
    for e in(T8,T10): add(f"G lo{lo} {e}",ch(green(e,lo))); add(f"C+G lo{lo} {e}",ch(cov(),green(e,lo)))
for m in(0,2,3,5): add(f"C{m}+G",ch(cov(m),green()))
for c in(10,12,18,20): add(f"W{c}+G",ch(weak(c),green())); add(f"X+W{c}+G",ch(exp(),weak(c),green()))
for e in(W5,W10,'wait for +8, stop -30','wait for +8, no stop','wait for +5, no stop',T10): add(f"X {e}+C+G",ch(exp(e),cov(),green()))
ex=lambda s,x,st: N0 if s.facts['expiry'] and not s.mine else None
add("first on expiry only N0 +C+G",ch(ex,cov(),green()))
add("exp calm-start",ch(lambda s,x,st: W10 if s.facts['expiry'] and s.min<120 else None,cov(),green()))
add("same side win T8+C",ch(cov(),lambda s,x,st:T8 if s.mine and s.mine[-1].r>0 and s.mine[-1].rr==x.rr else None))
add("same side again T8+C",ch(cov(),lambda s,x,st:T8 if s.mine and s.mine[-1].rr==x.rr else None))
add("dec<-10 T10 +C+G",ch(lambda s,x,st:T10 if dec(s)<-10 else None,cov(),green()))
add("big gap T15 +C+G",ch(cov(),green(),lambda s,x,st:T15 if abs(s.facts['gap'] or 0)>50 else None))
add("vwap against S5+C+G",ch(cov(),green(),lambda s,x,st:S5 if x.f.get('vwap_side_with') is False else None))
add("exh S5+C+G",ch(lambda s,x,st:S5 if x.f.get('regime') in('EXHAUSTION','RANGE') else None,cov(),green()))
add("H+C+G",ch(green(),cov(),mid)); add("eve S5+C+G",ch(cov(),green(),lambda s,x,st:S5 if s.facts['eve'] else None))
add("exh S5",ch(lambda s,x,st:S5 if x.f.get('regime') in('EXHAUSTION',) else None)); add("range S5",ch(lambda s,x,st:S5 if x.f.get('regime') in('RANGE',) else None))
if __name__=="__main__":
    for n,(f,b) in V.items(): 
        r=frun(mk(f,b),b); a=B.stat(r); print(f"{n[:48]:48} {a['score']:+.2f} [{B.stat(r,H)['score']:+.2f} {B.stat(r,Z)['score']:+.2f}] {a['lost']}/{a['n']} d {a['dwon']}-{a['dlost']} w {a['worst']:+.0f} m {a['money']:+.2f} no3 {a['no3']:+.2f}")
    print("expiry days, every main book: own / +10 stop-30 / +10 no stop / s10")
    for flag in('expiry','eve'):
      for d in P['days']:
        if P['data'][d]['facts'][flag]:
            w=np.array([[r[3][B.EI[e]] for e in(O,W10,N0,S10,T10)] for r in P['data'][d]['rows'] if r[0]<21600]); print(flag,len(w),np.round(w.mean(0),1),"lost N0",round((w[:,2]<0).mean(),2))
