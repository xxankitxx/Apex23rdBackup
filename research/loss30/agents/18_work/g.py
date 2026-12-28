"""Focus: 'option above its own 10-minute average' by book, two years against the tape; and the right opening range"""
from a import *
import glob
Y=pd.concat([pd.read_pickle(f) for f in glob.glob(W+'fam[0-3].pkl')]); Y=Y[Y.cost.notna()&Y.avg10.notna()]; D=sorted(Y.day.unique()); Y['o']=Y.day.map({d:i%2 for i,d in enumerate(D)}); Y['h']=Y.day<D[len(D)//2]
X,F=load(); BK=X[X.kind=='book'].drop(columns=['period']); J=F.drop_duplicates(['trade','book'])[['trade','book','period']].merge(BK,on='trade'); ODD={d:i%2 for i,d in enumerate(L.ALL)}; J['o']=J.day.map(ODD)
# the right opening range on the tape
G=[]
for d in L.ALL:
    for t in L.legs('orb_right',d):
        z=L.B.day(d); ks=[k for k in z.ix if k.endswith(f"|{int(t['strike'])}|{t['rr']}")]
        if not ks: continue
        exp=[k.split('|')[2] for k in ks]; k=z.ix[ks[int(np.argmin(exp))]]; i=t['a']+0; b=900 if t['a']<22500 else 0
        i=int(t['a'])     # seconds from 09:00
        l=z.ltp[k]; G.append(dict(book='orb_right',day=d,exp=min(exp)==d,cost=t['cost'],avg10=(l[i]/np.nanmean(l[i-600:i])-1)*100,run60=(l[i]/l[i-60]-1)*100,period='last30' if d in L.L30 else 'early16',o=ODD[d],i=i))
G=pd.DataFrame(G); J=pd.concat([J,G]); print(G.groupby(['period','exp']).cost.agg(['size','mean']).round(2)); a=lambda x:f"{len(x)}/{(x.cost>0).sum()}w {x.cost.mean():+.2f}"
for b in ('apex_edge','spot_pb45','edge_bracket_only','edge_breakout','edge_gate_only','spot_dc12_t12','spot_dc12_t12_first','spot_dual','orb_right','spot_orb45','sq_expand','noise_brk','ch_break','c20_9y','t28_gap'):
    yb={'edge_gate_only':'apex_edge','spot_dc12_t12_first':'spot_dc12_t12','c20_9y':'leader_expiry','spot_orb45':'orb_right'}.get(b,b)
    for e in (True,False):
        y=Y[(Y.book==yb)&(Y.exp==e)]; j=J[(J.book==b)&(J.exp==e)]
        for T in ((0,10,20,35) if e else (0,3,6.8,9.8,12.7)):
            if not len(j): continue
            f=y.avg10>=T; g=j.avg10>=T; l=j.period=='last30'; k=lambda x,f:' '.join(f"{x[f&m].cost.mean():+.1f}/{x[~f&m].cost.mean():+.1f}" for m in (x.o==1,x.o==0))
            print(f"{b:18s} {'EXP' if e else 'oth'} >= {T:4} | two years dear {a(y[f])} rest {a(y[~f])} odd,even {k(y,f) if len(y) else ''} halves {y[f&y.h].cost.mean():+.1f}/{y[~f&y.h].cost.mean():+.1f} {y[f&~y.h].cost.mean():+.1f}/{y[~f&~y.h].cost.mean():+.1f} | last30 dear {a(j[g&l])} rest {a(j[~g&l])} odd,even {k(j[l],g[l])} | early {a(j[g&~l])} rest {a(j[~g&~l])}")
