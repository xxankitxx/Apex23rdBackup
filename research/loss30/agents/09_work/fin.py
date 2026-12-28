"""NB-RETEST and SQ-TRAP against their bases (day gains), and the retest's own control: the same breaks bought after the same waits but shuffled between breaks, still outside, whatever the distance. arg tape|bench. Writes rows for rules.csv"""
import sys; sys.argv=[sys.argv[0],sys.argv[1]]; tape=sys.argv[1]=='tape'; import pickle; sys.path.insert(0,'D:/ApexOptions/research/loss30/agents/09_work')
from lib09 import *
W='D:/ApexOptions/research/loss30/agents/09_work/w/'; R,used=pickle.load(open(W+f'new_{sys.argv[1]}.pkl','rb')); sp=spots(); bd=jband() if tape else bands(sp); rng=np.random.default_rng(21); ROW=[]
def firsts(S,band):
    w,pc,_=band; op=S.f[0]; up,dn=max(op,pc)*(1+w),min(op,pc)*(1-w); c=S.mc; st=0; o=[]
    for b in range(5,345):
        s=1 if c[b]>up[b] else -1 if c[b]<dn[b] else 0
        if s and s!=st:
            d10=None
            for q in range(b+1,min(345,b+31)):
                g=(c[q]-up[q]) if s>0 else (dn[q]-c[q])
                if g<=0: break
                if g<=10: d10=q-b; break
            o.append((b,s,d10,[(c[q]-up[q] if s>0 else dn[q]-c[q])>0 for q in range(b,min(345,b+31))]))
        st=s
    return o
ev=[]; 
for d in used:
    S=Tape(d) if tape else Mins(d); b=bd.get(d)
    if S.dte0 or b is None: continue
    ev.append((d,firsts(S,b)))
D=[x[2] for _,E in ev for x in E if x[2]]; print('breaks',sum(len(E) for _,E in ev),'with a retest inside 30 min',len(D),'median wait',np.median(D)); C=[[] for _ in range(5)]
for d,E in ev:
    S=Tape(d) if tape else Mins(d); per=60//S.st
    for r in range(5):
        sig=[]
        for b,s,_,ok in E:
            w=int(rng.choice(D))
            if w<len(ok) and all(ok[:w+1]): sig.append(((b+w+1)*per-1,s,None))
        C[r]+=seq(S,sorted(sig),LADN,46)
for r in range(5): x=frame(C[r]); print('waits shuffled',r,len(x),f"avg {x.cost.mean():+.2f} lost {(x.cost<=0).mean()*100:.0f}%")
def dd(x,ds): return Q.daily(x).reindex(ds).fillna(0)
K=['day','t_in','strike','sg']
for base,names,book,idea in (('sq base',['sqtrap 10','sqtrap 20','sqtrap 40'],'sq_expand','5 SQ-TRAP (new book alone)'),('nb base',['nbtrap 10','nbtrap 20','nbtrap 40'],'noise_brk','6 NB-TRAP (new book alone)'),('nb base',['nbretest 5','nbretest 10','nbretest 15'],'noise_brk','7 NB-RETEST')):
    for n in names:
        for lab,ds in ((('30',Q.L30),('E16',Q.E16)) if tape else (('2y',used),)):
            ds=list(ds); o=frame(R[base]); w=frame(R[n]); o,w=o[o.day.isin(ds)],w[w.day.isin(ds)]; a,b=dd(o,ds),dd(w,ds); alone=idea[0] in '56'
            z=(b.values if alone else (b-a).values); r=np.random.default_rng(1); m=z[r.integers(0,len(z),(3000,len(z)))].mean(1); c=w.groupby('day').size().reindex(ds).fillna(0)
            print(f"{idea} {n} {lab}: day {a.mean():+.2f}>{b.mean():+.2f} gain {z.mean():+.2f} ({np.percentile(m,5):+.2f},{np.percentile(m,95):+.2f}) odd {z[::2].mean():+.2f} even {z[1::2].mean():+.2f} no best {(z.sum()-z.max())/(len(z)-1):+.2f} losing days {(a<0).sum()}>{(b<0).sum()}")
            for d in ds:
                if c[d] or (not alone and a[d]!=0): ROW.append((idea,n.split()[1],book+' (rebuilt)',d,0. if alone else round(a[d],3),round(b[d],3),int(c[d])))
pickle.dump(ROW,open(W+f'rows_fin_{sys.argv[1]}.pkl','wb'))
