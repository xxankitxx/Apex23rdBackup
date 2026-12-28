import pandas as pd,numpy as np,sys
d=pd.read_pickle('rows.pkl'); d=d[d.n.isin(d[(d.s==('base',0,0))&d.net.notna()].n)]
days=sorted(d.day.unique()); odd={x for j,x in enumerate(days) if j%2==0}
g0=d[(d.kind=='real')&(d.s==('base',0,0))].copy(); g0['b']=(g0.i//10); keep=g0.drop_duplicates(['g','day','rr','K','b']).n
rng=np.random.default_rng(1)
def tab(x,name,full=True):
    # n not unique for random draws: use order inside (n)
    x=x.copy(); x['u']=x.groupby(['n','s'],sort=False).cumcount().astype(str)+'_'+x.n.astype(str)
    b=x[x.s==('base',0,0)].set_index('u'); W=x.pivot(index='u',columns='s',values='net').loc[b.index]; Wt=x.pivot(index='u',columns='s',values='wait').loc[b.index]; base=W[('base',0,0)]
    o=b.day.isin(odd); dy=b.day.to_numpy(); ud,inv=np.unique(dy,return_inverse=True); I=rng.integers(0,len(ud),(2000,len(ud))); R=[]
    for s in W.columns:
        if s[0]=='base': continue
        c=W[s]-base; sk=Wt[s].isna(); S=np.bincount(inv,c.to_numpy(),len(ud)); N=np.bincount(inv,minlength=len(ud)); q=S[I].sum(1)/N[I].sum(1)
        R.append(dict(s=s,all=c.mean(),lo=np.percentile(q,2.5),hi=np.percentile(q,97.5),odd=c[o].mean(),even=c[~o].mean(),skipped=int(sk.sum()),skW=int((base[sk]>0).sum()),skBig=int((base[sk]>=15).sum()),skAvg=base[sk].mean(),takenAvg=W[s][~sk].mean(),savedL=int(((base<=0)&(W[s]>0)).sum()+((base<=0)&sk).sum()),lostW=int(((base>0)&(W[s]<=0)).sum())))
    R=pd.DataFrame(R); print(f"\n== {name}: trades {len(b)} days {len(ud)} lost {(base<=0).sum()} mean {base.mean():+.2f} | odd {base[o].mean():+.2f} even {base[~o].mean():+.2f}")
    if full: print(R.round(2).to_string(index=False))
    for r in('R1','R2','R3','R4','R5'):
        z=R[R.s.map(lambda s:s[0])==r]; a=z.loc[z.odd.idxmax()]; e=z.loc[z.even.idxmax()]; print(r,'odd pick',a.s,f"{a.odd:+.2f} -> even {a.even:+.2f}",'| even pick',e.s,f"{e.even:+.2f} -> odd {e.odd:+.2f}")
    return R.set_index('s')['all'].rename(name)
r=d[(d.kind=='real')&d.n.isin(keep)]; pb=r.ep=='SPOT-PULLBACK'; out=[]
out.append(tab(r[r.g=='apex_edge'],'apex_edge all'))
out.append(tab(r[(r.g=='apex_edge')&pb],'apex_edge pullback only',False))
for g in('edge_bracket_only','spot_pb45','t28'): out.append(tab(r[(r.g==g)&pb],g+' pullback',g=='spot_pb45'))
out.append(tab(r[(r.g=='edge_bracket_only')&~pb],'edge_bracket_only retest',False)); out.append(tab(r[(r.g=='t28')&~pb],'t28 retest+fill',False))
x=d[d.g=='edge_bracket_only']
for k in('rand','fall'): out.append(tab(x[x.kind==k],'bracket '+k,False))
out.append(tab(d[(d.g=='spot_pb45')&(d.kind=='rand')],'pb45 rand',False)); out.append(tab(r[r.g=='random_entry'],'random_entry',False))
print(pd.concat(out,axis=1).round(2).to_string())
