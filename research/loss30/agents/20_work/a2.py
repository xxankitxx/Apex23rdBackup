
from sim import *; import time,pickle,json,itertools as it
w=sys.argv[1]; t=time.time(); K,c=world(w); E=events(K,L.ALL); i16=[L.ALL.index(d) for d in L.E16]; i30=[L.ALL.index(d) for d in L.L30]
print(w,'books kept',len(K),'copies',len(c),{a:b for a,b in c.items()})
R=small(E); print('small',time.time()-t); R[4]=quads(E,R,i30); print('quads',len(R[4][0]),time.time()-t)
pickle.dump((K,{k:(P,M) for k,(P,M) in R.items() if k<4}),open(f'mat_{w}.pkl','wb'),4)
OUT={}
def disp(pool,tag):
    a=L.acct(pool); s=L.show(a); e=L.show(L.acct(pool,L.E16)); g=a['days'].values; o=np.argsort(g)[:-3]
    s['fresh_wo3']=int(g[o].sum()*1000); s['grow_wo3']=round(float(np.prod(1+g[o]/100)),2); s['odd/even']=(round(g[::2].sum()),round(g[1::2].sum()))
    print(tag,s); print('     early16:',{x:e.get(x) for x in('losing_days','no_trade_days','trades','lost','avg_trade','rs_fresh_lakh_each_day','lakh_growing','without_best3')}); return s
for k,(P,M) in R.items():
    for o,f in OBJ.items():
        v=f(M[:,i30]); r=int(v.argmax()); pool=[K[i] for i in P[r]]
        best=max(it.permutations(pool),key=lambda p:f(L.acct(p)['days'].values[None])[0])
        print('\n##',k,o,'groups',len(P),'positive on 30:',round((FR(M[:,i30])>0).mean(),3),'median fresh',round(float(np.median(FR(M[:,i30])))),'before ordering',round(float(v[r]),1)); OUT[f'{k}_{o}']=best; disp(list(best),'HINDSIGHT')
        top=np.argsort(-v)[:100]; print('     top100 groups mean on 30:',round(float(FR(M[top][:,i30]).mean())),' on early16:',round(float(FR(M[top][:,i16]).mean())),'share>0',float((FR(M[top][:,i16])>0).mean()),'| all groups early16',round(float(FR(M[:,i16]).mean())))
json.dump(OUT,open(f'best_{w}.json','w'))
disp(['apex_edge','orb_right'],'LIVE PAIR corrected'); disp(['apex_edge','spot_orb45'],'LIVE PAIR recorded'); disp(['c20_9y'],'yardstick'); disp(['apex_edge'],'apex'); disp(['random_entry'],'random')
print(time.time()-t)
