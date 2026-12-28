from sim import *
rng=np.random.default_rng(16)
for ds in('30','early'):
    F=pd.read_pickle(W+f'F{ds}.pkl'); out=[]; ctl=[]
    for d,g in F.groupby('day'):
        D=B.day(d); cache={}; ob={}
        for r in g.itertuples():
            k=D.ix.get(B.key(r)); i=D.sec(r.t_in)
            if k is None or i>=END-120: continue
            if k not in cache: cache[k]=P(D,k)
            a=D.ask[k,i]
            if not a>0: continue
            opp='PE' if r.rr=='CE' else 'CE'; kk=(opp,r.fam)
            if kk not in ob: ob[kk]=others(g,D,opp,r.fam)
            if (r.rr,r.fam) not in ob: ob[(r.rr,r.fam)]=others(g,D,r.rr,r.fam)
            e=exits(cache[k],i,a,ob[kk]); 
            if e is None: continue
            row=dict(day=d,fam=r.fam,rr=r.rr,i=i,k=k,agree=ob[(r.rr,r.fam)][i],oppn=ob[kk][i],own=r.cost,own_j=D.sec(r.t_out))
            for s,j in e.items(): row[s]=net(cache[k],j,a); row[s+'_j']=j
            out.append(row)
        ce,pe=others(g,D,'CE'),others(g,D,'PE')
        for i in rng.integers(1200,END-900,40):
            sg=rng.choice([1,-1]); k=pick(D,i,sg)
            if k is None: continue
            if k not in cache: cache[k]=P(D,k)
            e=exits(cache[k],i,D.ask[k,i],pe if sg>0 else ce); row=dict(day=d,fam='RANDOM',rr='CE' if sg>0 else 'PE',i=i,k=k,agree=(ce if sg>0 else pe)[i],oppn=(pe if sg>0 else ce)[i])
            for s,j in e.items(): row[s]=net(cache[k],j,D.ask[k,i]); row[s+'_j']=j
            ctl.append(row)
    pd.DataFrame(out).to_pickle(W+f'X{ds}.pkl'); pd.DataFrame(ctl).to_pickle(W+f'R{ds}.pkl'); print(ds,len(F),len(out),len(ctl))
