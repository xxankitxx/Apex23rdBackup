exec(open('D:/ApexOptions/research/sweet50/agent_vote/b5.py').read().split('C("lead_ok + quiet3"')[0])
import numpy as np
def trusted(k):
    def make():
        w=defaultdict(list); st={"wait":[]}
        def p(s):
            v=V(s); r=None
            for who in (APEX,ORB):
                for j,x in enumerate(s.sigs):
                    if x.book==who and r is None: r=(j,"own")
            for q in st["wait"][:]:
                if q[0]!=s.day: st["wait"].remove(q); continue
                for y in s.done:
                    if y.book==LEAD and y.i==q[1]:
                        for f,sg in q[2]: w[f].append(sg*max(-15,min(30,y.r)))
                        st["wait"].remove(q); break
            for j,x in enumerate(s.sigs):
                if x.book==LEAD:
                    b=[(f,1) for f in v.lf(x.rr)-v.lf(opp(x.rr))]+[(f,-1) for f in v.lf(opp(x.rr))-v.lf(x.rr)]
                    st["wait"].append((s.day,s.t,b)); sc=sum(sg*(sum(w[f])+10)/(len(w[f])+10) for f,sg in b)
                    if r is None and sc>k: r=(j,"own")
            return r
        return p
    return make
for k in(0,3,6): add(f"S trusted witnesses>{k}","",trusted(k))
def clusters(mn):
    def make():
        par={}; co=Counter(); n=Counter()
        def p(s):
            v=V(s); g=lambda b:par.get(b,b)
            if par.get("_d")!=s.day:
                par.clear(); par["_d"]=s.day; B=sorted(n)
                for a in B: par[a]=a
                for (a,b),c in sorted(co.items(),key=lambda z:(-z[1],z[0])):
                    if c>=.5*min(n[a],n[b]) and n[a]>=5 and n[b]>=5:
                        x,y=par[a],par[b]
                        if x!=y:
                            for q in B:
                                if par[q]==y: par[q]=x
            bs=sorted({x.book+x.rr for x in s.sigs}); bk=sorted({x.book for x in s.sigs})
            for i,a in enumerate(bk):
                n[a]+=1
                for b in bk[i+1:]: co[(a,b)]+=1
            for who in (APEX,ORB):
                for j,x in enumerate(s.sigs):
                    if x.book==who: return j,"own"
            for j,x in enumerate(s.sigs):
                if x.book==LEAD and len({g(y.book) for y in v.lv(x.rr)})-len({g(y.book) for y in v.lv(opp(x.rr))})>=mn: return j,"own"
        return p
    return make
for k in(3,5,7): add(f"S learned clusters net>={k}","",clusters(k))
def daylock(v,x):
    f=lambda rr:len({fam(y.book) for y in v.s.done if y.rr==rr and y.r>5}); return f(x.rr)>=f(opp(x.rr))
S("side with more winning families today",daylock); add("G side with more winning families today","",panel(*both(daylock)))
S("one voice against: exactly one opp family",lambda v,x:len(v.lf(opp(x.rr)))==1)
def flipday(v): return 0
S("house all in: every live trade same side fam>=3",lambda v,x:not v.lv(opp(x.rr)) and len(v.lf(x.rr))>=3)
for a in("mom","t28","level","break"): S(f"fam {a} joined last 10m",lambda v,x,a=a:a in v.rf(x.rr,10) and a not in v.rf(opp(x.rr),10))
