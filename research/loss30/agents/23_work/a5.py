from g import *
# two years
D='D:/ApexOptions/research/shadow30/agents/'; rng=np.random.default_rng(5); K={}
for l in open(D+'01_work/hist.jsonl'):
    r=json.loads(l)
    for b in ('apex_edge','edge_gate_only','edge_gate_trail','edge_bracket_only','edge_breakout','spot_pb45','spot_dc12_t12','spot_dual'): K.setdefault(b,{})[r['day']]=[(x[0],x[1],float(x[4])) for x in r['c'].get(b,[])]
for f in glob.glob(D+'02_work/h_*.pkl'):
    R,_,ds=pickle.load(open(f,'rb'))
    for n,k in (('orb','right'),('orbfade',('I7','far'))):
        for d in ds: K.setdefault(n,{}).setdefault(d,[])
        for t in R.get(k,[]): K[n][t['day']].append((t['t_in'],t['t_out'],float(t['cost'])))
K['Leader copy']={}
a=pickle.load(open(D+'07_work/two_exp.pkl','rb'))[0]['base']; b=pickle.load(open(D+'07_work/two_norm.pkl','rb'))[0]['PB9s']
for r in a+b: K['Leader copy'].setdefault(r[0],[]).append((r[1]*60,r[1]*60+60,float(r[3])))
ds=sorted(set(K['apex_edge'])&set(K['orb'])); print(len(ds),ds[0],ds[-1],{b:sum(len(K[b].get(d,[])) for d in ds) for b in K})
c0={b:np.mean([t[2] for d in ds for t in K[b].get(d,[])]) for b in K}; print({b:round(v,2) for b,v in c0.items()})
def one(pool,sh={}):
    o={}
    for d in ds:
        f=-1; m=1.
        for a,n,z,c in sorted((t[0],n,t[1],t[2]+sh.get(b,0)) for n,b in enumerate(pool) for t in K[b].get(d,[])):
            if a<f: continue
            f=z; m*=1+c/100
        o[d]=(m-1)*100
    return pd.Series(o)
def out(g,lab):
    w=g.groupby(np.arange(len(g))//30).mean(); print('%-46s losing days %3d of %d | day %+.2f (odd %+.2f even %+.2f, 1st half %+.2f 2nd %+.2f) | Rs %8d per lakh fresh | bad day (1 in 10) %.1f worst %.1f'%(lab,(g<0).sum(),len(g),g.mean(),g[::2].mean(),g[1::2].mean(),g[:len(g)//2].mean(),g[len(g)//2:].mean(),g.sum()*1000,g.quantile(.1),g.min()))
RW=[]
for sh,l in (({},'as rebuilt'),({'apex_edge':1.4},'Pullback +1.4 % a trade (the known harshness)')):
    print('==',l); S={b:one([b],sh) for b in K}; P=one(['apex_edge','orb'],sh); out(P,'PAIR one account')
    G=[('Pullback alone',[S['apex_edge']]),('Opening range alone',[S['orb']]),('A two accounts',[S['apex_edge'],S['orb']]),('pair + idle',[P,P*0])]+[('pair + '+b,[P,S[b]]) for b in K if b not in('apex_edge','orb')]+[('Pullback|Opening|Leader copy',[S['apex_edge'],S['orb'],S['Leader copy']]),('G Pullback|gate_only',[S['apex_edge'],S['edge_gate_only']]),('G Pullback|gate_trail',[S['apex_edge'],S['edge_gate_trail']]),('G Pullback|breakout',[S['apex_edge'],S['edge_breakout']]),('Pullback|Opening|12-min|Leader',[S['apex_edge'],S['orb'],S['spot_dc12_t12'],S['Leader copy']])]
    for n,x in G:
        g=pd.concat(x,axis=1).mean(axis=1); out(g,n)
        if not sh: RW+=[('two years',n,'',d,round(P[d],3),round(g[d],3),'') for d in ds]
    if not sh: print(pd.DataFrame(S).corr(method='spearman').round(2).to_string())
pickle.dump(RW,open(H+'row5.pkl','wb'))
