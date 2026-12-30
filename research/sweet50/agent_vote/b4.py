exec(open('D:/ApexOptions/research/sweet50/agent_vote/mech.py').read().split('# ---- mechanisms')[0])
import numpy as np
def S(n,g,ex="own"): add("S "+n,"",panel(*PAIR,(LEAD,g,ex)))
def G(n,g,ex="own"): add("G "+n,"",panel(*both(g,ex)))
# learned co-siding between families, from everything seen so far (signals of the last 15 minutes at each call)
def learned(use):
    def make():
        same=Counter(); tot=Counter(); seen=set()
        def p(s):
            v=V(s)
            A={r:v.lf(r) for r in("CE","PE")}; key=(s.day,s.t//600)
            def coside(a,b): k=tuple(sorted((a,b))); return (same[k]+2)/(tot[k]+4)
            r=None
            for who,gate in ((APEX,None),(ORB,None),(LEAD,use)):
                for k,x in enumerate(s.sigs):
                    if x.book==who and r is None and (gate is None or gate(v,x,coside,A)): r=(k,"own")
            if key not in seen:
                seen.add(key); fs=sorted(A["CE"]|A["PE"])
                for i,a in enumerate(fs):
                    for b in fs[i+1:]:
                        sa={q for q in A if a in A[q]}; sb={q for q in A if b in A[q]}
                        if len(sa)==len(sb)==1: tot[(a,b)]+=1; same[(a,b)]+=sa==sb
            return r
        return p
    return make
def rare(v,x,c,A): F=A[x.rr]-{"c20"}; return sum(1-c("c20",f) for f in F)-sum(c("c20",f) for f in A[opp(x.rr)]-{"c20"})
for k in(0,.5,1): add(f"S surprise weighted votes>{k}","",learned(lambda v,x,c,A,k=k:rare(v,x,c,A)>k))
def indep(v,x,c,A):
    F=sorted(A[x.rr]-{"c20"}); return any(c(a,b)<.5 for i,a in enumerate(F) for b in F[i+1:])
add("S two usual rivals agree","",learned(indep))
def eff(F,c): F=sorted(F); return 0 if not F else len(F)**2/sum((1 if a==b else max(0,2*c(a,b)-1)) for a in F for b in F)
for k in(1,1.5,2): add(f"S independent voices net>={k}","",learned(lambda v,x,c,A,k=k:eff(A[x.rr],c)-eff(A[opp(x.rr)],c)>=k))
# agreement scorecard
def card(need,mn):
    def make():
        st={}
        def p(s):
            v=V(s)
            if st.get("d")!=s.day: st.clear(); st.update(d=s.day,open=[],w=[])
            for k,x in enumerate(s.sigs):
                if x.book in(APEX,ORB):return k,"own"
            for q in st["open"][:]:
                for y in s.done:
                    if (y.book,y.i)==q: st["w"].append(y.r>0); st["open"].remove(q); break
            r=None
            for k,x in enumerate(s.sigs):
                if x.book==LEAD and v.net(x.rr)>=2:
                    st["open"].append((LEAD,s.t)); w=st["w"][-4:]
                    if len(w)<mn or np.mean(w)>=need: r=(k,"own")
            return r
        return p
    return make
add("S scorecard 50","",card(.5,2)); add("S scorecard 34","",card(.34,3))
def lastpair(v):
    L=[y for y in v.s.done if y.book in(APEX,ORB)]+[y for y in v.s.live if y.book in(APEX,ORB)]
    return max(L,key=lambda y:y.i).rr if L else None
S("same side as last pair signal",lambda v,x:lastpair(v)==x.rr)
S("not against last pair signal",lambda v,x:lastpair(v) in(None,x.rr))
S("pair book open same side",lambda v,x:any(y.book in(APEX,ORB) for y in v.lv(x.rr)))
def c20last(v):
    L=[y for y in v.s.done+v.s.live if y.book==LEAD]; return max(L,key=lambda y:y.i).rr if L else None
G("trend leader last call not against",lambda v,x:c20last(v) in(None,x.rr))
G("trend leader not open against",lambda v,x:"c20" not in v.lf(opp(x.rr)))
G("t28 not open against",lambda v,x:"t28" not in v.lf(opp(x.rr)))
G("mom not against",lambda v,x:not v.lf(opp(x.rr))&{"mom","thrust"})
def side45(m): return lambda v,x:(np.mean([y.r>0 for y in v.ended(x.rr,m)] or [.5]))>=(np.mean([y.r>0 for y in v.ended(opp(x.rr),m)] or [.5]))
for m in(20,30,60,90): G(f"side winning {m}",side45(m))
def famside(v,x,m=45):
    f=lambda rr:len({fam(y.book) for y in v.ended(rr,m) if y.r>0})-len({fam(y.book) for y in v.ended(rr,m) if y.r<=0})
    return f(x.rr)>=f(opp(x.rr))
G("families winning side45",famside); S("families winning side45",famside)
# impulse and calm
def imp(v,x): a=v.rec(x.rr,2); b=v.rec(opp(x.rr),2); return len({fam(y.book) for y in a})-len({fam(y.book) for y in b})
for k in(1,2,3): S(f"impulse 2m>={k}",lambda v,x,k=k:imp(v,x)>=k)
S("opp quiet fam5<=1",lambda v,x:len(v.rf(opp(x.rr),5))<=1);S("opp quiet fam5<=3",lambda v,x:len(v.rf(opp(x.rr),5))<=3);S("opp quiet fam10<=3",lambda v,x:len(v.rf(opp(x.rr),10))<=3)
S("rising2",lambda v,x:v.net(x.rr)>=v.netat(x.rr,10)+2);S("rising4",lambda v,x:v.net(x.rr)>=v.netat(x.rr,10)+4);S("rising3 20m",lambda v,x:v.net(x.rr)>=v.netat(x.rr,20)+3);S("rising3 5m",lambda v,x:v.net(x.rr)>=v.netat(x.rr,5)+3)
# time order
def first(rr,v): 
    b=[y for y in v.s.recent if y.rr==rr]; return min((y.i for y in b),default=v.s.t)
S("same side books came last",lambda v,x:(np.mean([y.i for y in v.rec(x.rr)] or [0]))>(np.mean([y.i for y in v.rec(opp(x.rr))] or [0])))
S("opp aged",lambda v,x:np.mean([y.i for y in v.lv(opp(x.rr))] or [0])<np.mean([y.i for y in v.lv(x.rr)] or [0]))
S("crowd paid",lambda v,x:len(v.lv(opp(x.rr)))<=2 and len(v.lf(x.rr))>=2)
S("mood: net leads crowd",lambda v,x:v.net(x.rr)>=1 and v.crowd(x.rr)<=0)
