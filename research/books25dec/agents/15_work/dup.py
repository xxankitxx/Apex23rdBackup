import pickle,itertools,collections
P=pickle.load(open('pres.pkl','rb')); days=[d for d in sorted(P) if d>='2026-10-19']
B=sorted({b for d in days for b in P[d]}); z=lambda t:round(t or 0)
S={}
for d in days:
    for b in P[d]:
        S[b,d,1]={(t[0],t[1],z(t[2]),z(t[3])) for t in P[d][b]['tr']}; S[b,d,0]={x[:3] for x in S[b,d,1]}
full,ent=[],[]
for a,b in itertools.combinations(B,2):
    c=[d for d in days if (a,d,1) in S and (b,d,1) in S]
    if len(c)<4: continue
    na=sum(len(S[a,d,1]) for d in c); nb=sum(len(S[b,d,1]) for d in c)
    if max(na,nb)<4: continue
    r=sum(len(S[a,d,1]&S[b,d,1]) for d in c)/max(na,nb); e=sum(len(S[a,d,0]&S[b,d,0]) for d in c)/max(na,nb)
    if r>=.9: full.append((round(r,3),a,b,len(c),na,nb))
    elif e>=.9: ent.append((round(e,3),round(r,2),a,b,len(c),na,nb))
pickle.dump((full,ent),open('dup.pkl','wb'))
print('SAME'); [print(*x) for x in sorted(full,reverse=True)]
par={b:b for b in B}
def f(x):
    while par[x]!=x: x=par[x]
    return x
for th,rows in(('same trades >=90%',full),('same entries >=90%',full+[(x[0],)+x[2:] for x in ent])):
    par={b:b for b in B}
    for x in rows: par[f(x[1])]=f(x[2])
    g=collections.defaultdict(list); [g[f(b)].append(b) for b in B]
    print('CLUSTERS',th); [print('  ',len(v),v) for v in sorted(g.values(),key=len,reverse=True) if len(v)>1]; print('  groups',len(g),'of',len(B))
# distinct trades overall in the last 10 days
L=days[-10:]; print('last 10 days rows',sum(len(S[b,d,1]) for b,d,m in S if m==1 and d in L),'distinct entries',len({(d,)+x for b,d,m in S if m==0 and d in L for x in S[b,d,0]}))
