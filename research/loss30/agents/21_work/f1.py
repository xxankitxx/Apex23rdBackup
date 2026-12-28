from lib21 import *
import bench as BB
import pickle
G,fam,GF=pd.read_pickle(W+'panel.pkl'); F=L.facts(); PR=('apex_edge','orb_right')
X=[b for b in fam if b not in PR and sum(len(G.get((b,d),())) for d in L.L30)>=5]+['random_entry']
ex={}
for b in X:
    for d in L.ALL: ex[b,d]=[(r['a'],r['z'],r['cost'],f"NIFTY|OPT|{r['expiry']}|{int(r['strike'])}|{r['rr']}",r['ask'],r) for r in L.legs(b,d)]
rows=[]; daily=[]; tr=[]; cut_missing=0
for d in L.ALL:
    B0=dayres(PR,G,d); g0=comp(B0); D=L.B.day(d)
    for b in X:
        GG={(PR[0],d):G.get((PR[0],d),()),(PR[1],d):G.get((PR[1],d),()),(b,d):[x[:3] for x in ex[b,d]]}
        n=dayres(PR+(b,),GG,d); add=[x for x in n if x[1]==2]; ps={(x[2],x[3]) for x in n if x[1]<2}; bs={(x[2],x[3]) for x in B0}
        bl=[x for x in B0 if (x[2],x[3]) not in ps]; nw=[x for x in n if x[1]<2 and (x[2],x[3]) not in bs]
        daily.append((b,'plain',d,g0,comp(n),len(add)+len(bl)+len(nw)))
        for x in add: tr.append((b,'plain added',d,x[0]))
        for x in bl: tr.append((b,'plain blocked',d,x[0]))
        for x in nw: tr.append((b,'plain new pair',d,x[0]))
        for nm in ('hand','empty'):
            seq=[(x[2],x[3],x[0]) for x in B0]; f=-1; o=[]
            for a,z,c,k,ask,r in ex[b,d]:
                if a<f or any(s<=a<e for s,e,_ in seq): continue
                if nm=='empty' and (a<7200 or any(s<=a for s,e,_ in seq)): continue
                nx=min([s for s,e,_ in seq if s>a],default=10**9); ct=0
                if nx<z:
                    i=D.ix.get(k) if hasattr(D.ix,'get') else None; q=nx+1
                    if i is None: cut_missing+=1; continue
                    while q<nx+30 and not D.bid[i,q]>0: q+=1
                    c2=(D.bid[i,q]/ask-1)*100-.30
                    if not np.isfinite(c2): cut_missing+=1; continue
                    tr.append((b,nm+' cut: as cut',d,c2)); tr.append((b,nm+' cut: if kept',d,c)); c,z,ct=c2,nx,1
                o.append((c,a)); f=z; tr.append((b,nm+' added',d,c))
            m=(1+g0/100)*np.prod([1+c/100 for c,_ in o]); daily.append((b,nm,d,g0,(m-1)*100,len(o)))
    if hasattr(L.B.day,'cache_clear'): L.B.day.cache_clear()
Y=pd.DataFrame(daily,columns='book form day old new n'.split()); Z=pd.DataFrame(tr,columns='book kind day cost'.split()); pickle.dump((Y,Z),open(W+'fill.pkl','wb')); print('cut without price',cut_missing)
