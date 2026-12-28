from g import *
M,T,bk,ac=pickle.load(open(H+'M.pkl','rb')); J=json.load(open(H+'U.json')); U=J['U']
one=lambda p,ds:(pd.DataFrame({'one':ser(p,ds)}),pd.DataFrame({'one':traded(p,ds)}))
two=lambda p,ds:(M.loc[ds,p],T.loc[ds,p])
def overflow(p,ds):
    a={};b={};ta={};tb={}
    for d in ds:
        S=sorted((r['a'],n,r) for n,x in enumerate(p) for r in [dict(q) for q in L.legs(x,d)] for n in [n]) if 0 else sorted([(r['a'],n,r) for n,x in enumerate(p) for r in L.legs(x,d)],key=lambda x:x[:2])
        f=[-1,-1]; m=[1.,1.]; c=[0,0]
        for s,n,r in S:
            for k in (0,1):
                if s>=f[k]: f[k]=r['z']; m[k]*=1+r['cost']/100; c[k]+=1; break
        a[d],b[d]=[(v-1)*100 for v in m]; ta[d],tb[d]=c[0]>0,c[1]>0
    return pd.DataFrame({'a':a,'b':b}),pd.DataFrame({'a':ta,'b':tb})
def trades(p,ds): 
    x=[r['cost'] for b in p for d in ds for r in L.legs(b,d)]; return len(x),sum(c<=0 for c in x)
for nm,ds in (('last30',L30),('early16',E16)):
    R=[]
    P=['apex_edge','orb_right']; Pr=['apex_edge','spot_orb45']; idle=M.loc[ds,['apex_edge']]*0
    for lab,(S,t) in {
      'Pullback alone':two(['apex_edge'],ds),'Opening range alone':two(['orb_right'],ds),'Leader c20_9y alone':two(['c20_9y'],ds),
      'PAIR one account':one(P,ds),'A pair as two accounts':two(P,ds),'A overflow account':overflow(P,ds),
      'pair one acct, recorded ranges':one(Pr,ds),'A two accounts, recorded ranges':two(Pr,ds),
      }.items(): R.append(rep(S,t,lab))
    pr=one(P,ds)
    def plus(*bs): 
        S=pd.concat([pr[0]]+[M.loc[ds,[b]] for b in bs],axis=1); t=pd.concat([pr[1]]+[T.loc[ds,[b]] for b in bs],axis=1); return S,t
    R.append(rep(pr[0].assign(idle=0.),pr[1].assign(idle=False),'pair + IDLE account'))
    R.append(rep(*plus('random_entry'),'pair + random_entry'))
    R.append(rep(*plus('c20_9y'),'D pair + Leader')); R.append(rep(*one(P+['c20_9y'],ds),'   same as ONE account'))
    R.append(rep(*plus('c20_9y','spot_dc12_t12'),'D pair + Leader + 12-min')); 
    R.append(rep(*two(['apex_edge','orb_right','c20_9y'],ds),'Pullback | Opening | Leader'))
    F7=['apex_edge','orb_right','spot_dc12_t12','t28_gap','c20_9y','sq_expand','m2.0_s0.5']; R.append(rep(*two(F7,ds),'D seven families'))
    for g in ('edge_gate_only','edge_gate_trail','edge_breakout'): R.append(rep(*two(['apex_edge',g],ds),'G Pullback | '+g))
    print('\n',nm); tab(R)
    print('trades,lost pair two accounts',trades(P,ds),'pair one',L.show(L.acct(P,ds)))
C=M.loc[L30,['apex_edge','orb_right','c20_9y','spot_dc12_t12','t28_gap','sq_expand','m2.0_s0.5','spot_orb45']]; print(C.corr(method='spearman').round(2)); print(C.corr().round(2)); print(len(U),U)
print(M.loc[L30,['apex_edge','orb_right','c20_9y']].assign(pair=one(['apex_edge','orb_right'],L30)[0]['one']).round(1).to_string())
