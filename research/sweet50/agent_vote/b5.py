exec(open('D:/ApexOptions/research/sweet50/agent_vote/mech.py').read().split('# ---- mechanisms')[0])
def S(n,g,ex="own",who=LEAD): add("S "+n,"",panel(*PAIR,(who,g,ex)))
def quiet(n=3,m=5): return lambda v,x:len(v.rf(opp(x.rr),m))<=n
def last(v,b=LEAD):
    L=[y for y in v.s.done+v.s.live if y.book==b]; return max(L,key=lambda y:y.i).rr if L else None
def lead_ok(v,x): return last(v) in(None,x.rr)
net=lambda k:lambda v,x:v.net(x.rr)>=k
rise=lambda k,m=10:lambda v,x:v.net(x.rr)>=v.netat(x.rr,m)+k
AND=lambda *g:lambda v,x:all(q(v,x) for q in g)
OR=lambda *g:lambda v,x:any(q(v,x) for q in g)
GL=both(lead_ok)
def C(n,g,pg=GL,who=LEAD): add("C "+n,"",panel(*pg,(who,g,"own")))
C("lead_ok + quiet3",quiet()); C("lead_ok + net3",net(3)); C("lead_ok + quiet3&net2",AND(quiet(),net(2))); C("lead_ok + quiet3&rise3",AND(quiet(),rise(3))); C("lead_ok+quiet10",quiet(3,10))
S("quiet3&net2",AND(quiet(),net(2))); S("quiet3&rise2",AND(quiet(),rise(2)))
S("2 of 3 quiet net rise",lambda v,x:quiet()(v,x)+net(3)(v,x)+rise(3)(v,x)>=2)
C("2 of 3 quiet net rise + lead_ok",lambda v,x:quiet()(v,x)+net(3)(v,x)+rise(3)(v,x)>=2)
for b in("c20_9y","c20_9x","t28_ts","lvl_trail_rx","spot_ft_prem10","t28_cheapK","edge_bracket_only"): S(f"quiet3 {b}",quiet(),who=b)
for q in("c20_9y","c20_9x","t28_ts","fx_c20_9y","spot_dc12_t12","edge_bracket_only"): add(f"G last call of {q}","",panel(*both(lambda v,x,q=q:last(v,q) in(None,x.rr))))
# delayed confirmation
def delayed(ok,wait,strict):
    def make():
        st={}
        def p(s):
            v=V(s)
            if st.get("d")!=s.day: st.clear(); st["d"]=s.day; st["arm"]={}
            for w in (APEX,ORB):
                for k,x in enumerate(s.sigs):
                    if x.book==w:
                        if ok(v,x): return k,"own"
                        st["arm"][x.rr]=s.t
            for k,x in enumerate(s.sigs):
                if s.t-st["arm"].get(x.rr,-9e9)<=wait*60 and fam(x.book) in strict and ok(v,x): st["arm"].pop(x.rr); return k,"own"
            return None
        return p
    return make
add("D wait for net>=0 up to 10m","",delayed(net(0),10,{"pull","break","c20","t28","level"}))
add("D wait lead_ok 15m","",delayed(lead_ok,15,{"c20","pull"}))
def twokey(F,m):
    def ok(v,x): return any(y.rr==x.rr and fam(y.book)!=fam(x.book) and fam(y.book) in F for y in v.s.recent if y.i>=v.s.t-60*m)
    return ok
add("two keys pull+c20 5m","",panel(*PAIR,(inf("pull","c20"),lambda v,x:({"pull","c20"}-{fam(x.book)})<=v.rf(x.rr,5),"own")))
add("two keys break+c20 5m","",panel(*PAIR,(LEAD,lambda v,x:"break" in v.rf(x.rr,5),"own")))
add("two keys leader and ORB fam/mom","",panel(*PAIR,(inf("mom"),lambda v,x:"c20" in v.rf(x.rr,15),"own")))
