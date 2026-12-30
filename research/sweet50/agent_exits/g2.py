from g1 import *
import g1; V=g1.V; V.clear()
N0='wait for +10, no stop'
def two(n,cond,tight=(T15,T10,K10,T8),base=S10,books=PAIR):
    for e in tight: add(f"{n} -> {e}",lambda s,x,st,e=e: e if cond(s,x,st) else base,books)
def med(v): return float(np.median(v)) if len(v) else None
def rng(a): a=a[np.isfinite(a)]; return a.max()-a.min() if len(a) else 0
two("after a loss",lambda s,x,st: bool(s.mine) and s.mine[-1].r<=0)
two("after a win",lambda s,x,st: bool(s.mine) and s.mine[-1].r>0)
two("two losses running",lambda s,x,st: streak(s)>=2,(T15,T10,T8,T5,W10))
two("first trade only",lambda s,x,st: not s.mine)
two("trade 3+",lambda s,x,st: len(s.mine)>=2)
two("trade 4+",lambda s,x,st: len(s.mine)>=3)
add("ladder own,15,10,8",lambda s,x,st:[S10,T15,T10,T8][min(3,len(s.mine))]); add("ladder own,own,10,5",lambda s,x,st:[S10,S10,T10,T5][min(3,len(s.mine))])
def pw(s,win): v=[r for r in paper(s,win) if r>0]; return med(v) if len(v)>=5 else None
for c in(6,8,10): two(f"paper winners med<{c}",lambda s,x,st,c=c:(pw(s,3600) or 99)<c,(T15,T10))
def pl(s,win): v=paper(s,win); return np.mean([r<=0 for r in v]) if len(v)>=8 else .5
for c in(.55,.65): two(f"paper losing>{c}",lambda s,x,st,c=c:pl(s,3600)>c,(T15,T10,S5))
def big(s): v=paper(s,99999); return np.mean([r>=15 for r in v]) if len(v)>=20 else .1
for c in(.05,.1,.15): two(f"few big wins<{c}",lambda s,x,st,c=c:big(s)<c,(T15,T10))
def same(s,x): return [t for t in s.done if t.book==x.book]
def hold(s): v=[(t.o-t.i)/60 for t in s.done if t.o>=s.t-3600 and t.r>0]; return med(v) if len(v)>=5 else None
for c in(8,12,18): two(f"winners slow>{c}m",lambda s,x,st,c=c:(hold(s) or 0)>c,(T15,T10))
def avg(s,x,n): v=pastr(s,x.book,n); return np.mean([r>=15 for r in v]) if len(v)>=n else .35
for n in(8,12): 
  for c in(.2,.35): two(f"book big wins last{n}<{c}",lambda s,x,st,n=n,c=c:avg(s,x,n)<c,(T15,T10))
def wr(s,x,n): v=pastr(s,x.book,n); return np.mean([r>0 for r in v]) if len(v)>=n else .5
for n,c in((6,.5),(10,.5),(10,.6)): two(f"book won last{n}<{c}",lambda s,x,st,n=n,c=c:wr(s,x,n)<c,(T15,T10)); two(f"book won last{n}>={c}",lambda s,x,st,n=n,c=c:wr(s,x,n)>=c,(T15,T10))
two("same side as last win",lambda s,x,st: bool(s.mine) and s.mine[-1].r>0 and s.mine[-1].rr==x.rr)
two("turned side",lambda s,x,st: bool(s.mine) and s.mine[-1].rr!=x.rr)
two("same side again",lambda s,x,st: bool(s.mine) and s.mine[-1].rr==x.rr)
for c in(50,100): two(f"big gap>{c}",lambda s,x,st,c=c:abs(s.facts['gap'] or 0)>c); two(f"small gap<{c}",lambda s,x,st,c=c:abs(s.facts['gap'] or 0)<=c)
for c in(.8,1): two(f"range<{c}",lambda s,x,st,c=c:g(x,'range_vs_norm',1.1)<c); 
for c in(1.1,1.4): two(f"range>{c}",lambda s,x,st,c=c:g(x,'range_vs_norm',1)>c,(T15,T10,K10,W10))
two("weak 5m move",lambda s,x,st:abs(g(x,'mv300',20))<15,(T15,T10,T8,S5)); two("strong 5m",lambda s,x,st:abs(g(x,'mv300',0))>30)
two("alone",lambda s,x,st:g(x,'agree_same')<3); two("crowd",lambda s,x,st:g(x,'agree_same')>=3)
two("against vwap",lambda s,x,st:x.f.get('vwap_side_with') is False,(T15,T10,T8,S5)); two("with vwap",lambda s,x,st:x.f.get('vwap_side_with') is True)
two("dampen",lambda s,x,st:x.f.get('gex_regime')=='DAMPEN'); two("not dampen",lambda s,x,st:x.f.get('gex_regime')!='DAMPEN')
two("exh/range",lambda s,x,st:x.f.get('regime') in('EXHAUSTION','RANGE'),(T15,T10,T8,S5)); two("directional",lambda s,x,st:x.f.get('regime')=='DIRECTIONAL'); two("compression",lambda s,x,st:x.f.get('regime')=='COMPRESSION')
two("er<.15",lambda s,x,st:g(x,'er60',.3)<.15); two("er>.2",lambda s,x,st:g(x,'er60',.1)>.2)
two("spread>.2",lambda s,x,st:g(x,'spread_pct',.2)>.2); two("spread<.17",lambda s,x,st:g(x,'spread_pct',.2)<.17)
two("breadth<.2",lambda s,x,st:g(x,'breadth_dir',.3)<.2); two("breadth>.5",lambda s,x,st:g(x,'breadth_dir',.3)>.5)
two("with day",lambda s,x,st:g(x,'day_move')*sg(x)>0); two("against day",lambda s,x,st:g(x,'day_move')*sg(x)<0)
def lv(s,x): return sum(o.rr==x.rr for o in s.live),sum(o.rr!=x.rr for o in s.live)
two("live opp more",lambda s,x,st:lv(s,x)[1]>lv(s,x)[0]); two("live same more",lambda s,x,st:lv(s,x)[1]<lv(s,x)[0])
def rc(s,x): return sum(o.rr==x.rr for o in s.recent),sum(o.rr!=x.rr for o in s.recent)
two("recent opp more",lambda s,x,st:rc(s,x)[1]>rc(s,x)[0]); two("recent same more",lambda s,x,st:rc(s,x)[1]<rc(s,x)[0])
for c in(20,30,40): two(f"last30 range<{c}",lambda s,x,st,c=c:rng(s.spot[-30:])<c,(T15,T10,T8))
def ext(s,x): a=s.spot[np.isfinite(s.spot)]; return 99 if not len(a) else (a.max()-a[-1] if x.rr=='CE' else a[-1]-a.min())
two("near day extreme<15",lambda s,x,st:ext(s,x)<15); two("far from extreme>40",lambda s,x,st:ext(s,x)>40)
def rn(s,x,w=50): 
    a=s.spot[np.isfinite(s.spot)]
    if not len(a): return 99
    m=a[-1]%w; return w-m if x.rr=='CE' else m
two("round 50 ahead<15",lambda s,x,st:rn(s,x)<15); two("round 100 ahead<25",lambda s,x,st:rn(s,x,100)<25)
two("last trade died <5m",lambda s,x,st:bool(s.mine) and s.mine[-1].r<=0 and s.mine[-1].o-s.mine[-1].i<300,(T15,T10,T8,S5)); two("last trade held 25m+",lambda s,x,st:bool(s.mine) and s.mine[-1].o-s.mine[-1].i>=1500)
def pk(s): 
    c=p=1
    for m in s.mine: c*=1+m.r/100; p=max(p,c)
    return 100*(p-1),100*(p-c)
two("gave back>8 from peak>5",lambda s,x,st:pk(s)[0]>5 and pk(s)[1]>8); two("fresh peak>5",lambda s,x,st:pk(s)[0]>5 and pk(s)[1]<1,(T15,T10,T8,T5))
two("30m+ rest since last",lambda s,x,st:bool(s.mine) and s.t-s.mine[-1].o>1800); two("quick reentry<15m",lambda s,x,st:bool(s.mine) and s.t-s.mine[-1].o<900)
def ypair(s): 
    if not s.past: return 0
    b=s.past[-1][2]; return sum(b.get("apex_edge",[]))+sum(b.get("spot_orb45",[]))
two("yesterday lost",lambda s,x,st:ypair(s)<0); two("yesterday won",lambda s,x,st:ypair(s)>0)
def sp(s): a,b=s.straddle,s.spot; a=a[np.isfinite(a)]; b=b[np.isfinite(b)]; return 100*a[-1]/b[-1] if len(a) and len(b) else 1
for c in(.6,.8,1,1.2): two(f"straddle<{c}% of spot",lambda s,x,st,c=c:sp(s)<c,(T15,T10,W10)); 
def dec(s): a=s.straddle[np.isfinite(s.straddle)]; return 100*(a[-1]/a[:5].mean()-1) if len(a)>5 else 0
for c in(-10,-5,0): two(f"straddle since open<{c}",lambda s,x,st,c=c:dec(s)<c,(T15,T10)); two(f"straddle since open>={c}",lambda s,x,st,c=c:dec(s)>=c,(T15,T10))
for w in range(5): two(f"weekday {w}",lambda s,x,st,w=w:s.facts['weekday']==w,(T15,T10,W10))
def sw(s): 
    a=s.spot[-20:]; a=a[np.isfinite(a)]; d=np.diff(a); return np.mean(d[1:]*d[:-1]<0) if len(d)>3 else .5
two("choppy minutes>.55",lambda s,x,st:sw(s)>.55); two("smooth minutes<.45",lambda s,x,st:sw(s)<.45)
def rot(seq): 
    def f(s,x,st):
        k=st.get("k",0)
        if s.mine and st.get("seen")!=(s.day,len(s.mine)):
            st["seen"]=(s.day,len(s.mine)); 
            if s.mine[-1].r<=0: k=(k+1)%len(seq)
            st["k"]=k
        return seq[k]
    return f
add("switch exit on loss 10/15/20",rot([S10,T15,T10])); add("switch exit on loss own/10",rot([S10,T10])); add("switch exit on loss own/15",rot([S10,T15])); add("switch K10",rot([S10,K10]))
if __name__=="__main__":
    R=[]
    for n,(f,b) in V.items():
        r=frun(mk(f,b),b); a=B.stat(r); R.append((a['score'],n,a,B.stat(r,H)['score'],B.stat(r,Z)['score']))
    print(len(R))
    for sc,n,a,h,z in sorted(R,key=lambda q:-q[0]): print(f"{n[:48]:48} {sc:+.2f} [{h:+.2f} {z:+.2f}] {a['lost']}/{a['n']} d {a['dwon']}-{a['dlost']} w {a['worst']:+.0f} m {a['money']:+.2f} no3 {a['no3']:+.2f}")
