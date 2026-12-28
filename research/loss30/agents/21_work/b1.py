from lib21 import *
F=L.facts(); bad={'random_entry','futures_only','straddle_spike'}
B=[b for b in F.book.unique() if not b.startswith(('conductor','trial_')) and '_ctl' not in b and b not in bad and not b.startswith('spot_orb45')]
G={}
for b in B:
    for d in L.ALL:
        r=L.legs(b,d)
        if r: G[b,d]=[(x['a'],x['z'],x['cost'],x['rr'],x['strike']) for x in r]
for d in L.ALL:
    r=L.legs('orb_right',d)
    if r: G['orb_right',d]=[(x['a'],x['z'],x['cost'],x['rr'],x['strike']) for x in r]
B.append('orb_right'); n={b:sum(len(G.get((b,d),())) for d in L.ALL) for b in B}; dd={b:sum((b,d) in G for d in L.ALL) for b in B}
def same(p,q):
    c=0
    for d in L.ALL:
        X=G.get((p,d),()); Y=list(G.get((q,d),()))
        for x in X:
            for i,y in enumerate(Y):
                if x[3]==y[3] and x[4]==y[4] and abs(x[0]-y[0])<=60 and abs(x[1]-y[1])<=60: c+=1; Y.pop(i); break
    return c/min(n[p],n[q])
order=sorted(B,key=lambda b:(b!='apex_edge',-dd[b],-n[b])); rep={}; fam={}
for b in order:
    for r in fam:
        if same(r,b)>=.5: rep[b]=r; fam[r].append(b); break
    else: rep[b]=b; fam[b]=[b]
for r,m in fam.items(): print(r,dd[r],n[r],'|',' '.join(m[1:]))
print(len(B),'books ->',len(fam)); pd.to_pickle(({k:[x[:3] for x in v] for k,v in G.items()},fam,G),W+'panel.pkl')
