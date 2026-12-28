import pickle,numpy as np,pandas as pd
rng=np.random.default_rng(1)
def dayv(L,ds): 
    x=pd.DataFrame([(r[0],r[3]) for r in L],columns=['d','v']); return x.groupby('d').v.apply(lambda v:((1+v/100).prod()-1)*100).reindex(ds).fillna(0)
def sums(L,ds): x=pd.DataFrame([(r[0],r[3]) for r in L],columns=['d','v']); return x.groupby('d').v.sum().reindex(ds).fillna(0)
def boot(z): m=[z[rng.integers(0,len(z),len(z))].mean() for _ in range(3000)]; return '(%.2f to %.2f)'%tuple(np.percentile(m,[5,95]))
def line(n,L,bs,ds):
    v=np.array([r[3] for r in L]); s=''
    if bs is not None:
        z=(sums(L,ds)-sums(bs,ds)).values; h=len(z)//2; c=(dayv(L,ds)-dayv(bs,ds)).values
        s='gain points/day %+.2f %s odd %+.2f even %+.2f 1st %+.2f 2nd %+.2f w/o best day %+.2f | compounded day %+.2f %s'%(z.mean(),boot(z),z[::2].mean(),z[1::2].mean(),z[:h].mean(),z[h:].mean(),(z.sum()-z.max())/(len(z)-1),c.mean(),boot(c))
    print('%-16s n %d lost %d mean %+.2f sum %+.0f day comp %+.2f losing days %d/%d %s'%(n,len(v),(v<=0).sum(),v.mean(),v.sum(),dayv(L,ds).mean(),(dayv(L,ds)<0).sum(),len(ds),s))
O,DF=pickle.load(open('two_exp.pkl','rb')); ds=sorted({r[0] for r in O['base']}|{x[0] for x in DF}); B=O['base']
line('base',B,None,ds)
for k in O:
    if k[0] in 'CFDG': line(k,O[k],B,ds)
    if k[0]=='B': line(k,O[k],None,ds)
for k in ('rnd','rndlate'): v=np.array([r[3] for r in O[k]]); print(k,len(v),v.mean().round(2))
for k in O:
    if k.startswith(('rndC','rndF')): v=pd.DataFrame(O[k]); g=v.groupby(0)[3].mean().values; print(k,'gain %+.2f'%v[3].mean(),boot(g))
b=pd.DataFrame(B,columns='d m s v'.split())
for k in O:
    if k[0] in 'DG':
        kept={(r[0],r[1],r[2]) for r in O[k]}; dr=b[[ (r.d,r.m,r.s) not in kept for r in b.itertuples()]]; r=[b.v.sample(len(dr),random_state=q).sum() for q in range(1000)]
        print(k,'refused',len(dr),'won',(dr.v>0).sum(),'lost',(dr.v<=0).sum(),'mean %.2f'%dr.v.mean(),'random drop as good %.0f%%'%(100*np.mean(np.array(r)<=dr.v.sum())))
F=pd.DataFrame(DF,columns='d sum n gap r30 straddle r30_str prevrange eff30 first range oc'.split()); od=np.arange(len(F))%2==0
print('day facts vs day sum (rank correlation) all/odd/even'); 
for c in 'gap r30 straddle r30_str prevrange eff30 first range oc'.split(): print(c,*[round(F[q][c].rank().corr(F[q]['sum'].rank()),2) for q in (od|True,od,~od)],'mean day sum low/mid/high third',F.groupby(pd.qcut(F[c],3,labels=False,duplicates='drop'))['sum'].mean().round(1).tolist())
fl=F['first']>0; print('first trade won: rest of day',(F[fl]['sum']-F[fl]['first']).mean().round(1),fl.sum(),'lost:',(F[~fl]['sum']-F[~fl]['first']).mean().round(1),(~fl).sum())
print('expiry days with sum>+30: %d of %d; top 5 days sum %.0f of total %.0f'%((F['sum']>30).sum(),len(F),F['sum'].nlargest(5).sum(),F['sum'].sum()))
O,_=pickle.load(open('two_norm.pkl','rb')); ds=sorted({r[0] for r in O['rndN']}); print('normal days',len(ds))
for k in ('E40','E60','E40 day extreme','PB'): line(k,O[k],None,ds)
line('PB9s',O['PB9s'],O['PB'],ds); v=np.array([r[3] for r in O['rndN']]); print('rndN',len(v),v.mean().round(2))
a=np.array([r[3] for r in O['PB age']]); v=np.array([r[3] for r in O['PB']]); print('old impulse >11 min n %d mean %.2f; younger %.2f'%((a>11).sum(),v[a>11].mean(),v[a<=11].mean()))
for k in ('E40','E60','E40 day extreme'):
    x=pd.DataFrame(O[k]); g=x.groupby(0)[3].sum().reindex(ds).fillna(0).values; h=len(g)//2; print(k,'points/day %.2f'%g.mean(),boot(g),'odd %.2f even %.2f first %.2f second %.2f'%(g[::2].mean(),g[1::2].mean(),g[:h].mean(),g[h:].mean()))
