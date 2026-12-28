from c import *; import glob
A=pd.concat([pd.read_pickle(f) for f in glob.glob(W+'a[012].pkl')])
for nm,m in(('from 21 Nov',A.day>='2026-11-21'),('before',A.day<'2026-11-21')):
    for b in('c20_9y','c20_9x'):
        for k in('real','rebuilt','random'):
            x=A[m&(A.book==b)&(A.kind==k)]; u=x[x.peak>=5]; v=x[x.peak>=10]; print(nm,b,k,len(x),'up5',len(u),'lost %.0f%%'%(100*(u.cost<=0).mean()),'up10',len(v),'lost %.0f%%'%(100*(v.cost<=0).mean()))
# pooled share of all trades: how the losers lost, random against real
for k in('real','random'):
    x=A[(A.kind==k)&(A.day>='2026-11-12')]; g=x.groupby('book').apply(lambda t:pd.Series(dict(n=len(t),straight=((t.cost<=0)&(t.peak<1)).mean(),small=((t.cost<=0)&(t.peak>=1)&(t.peak<5)).mean(),u5=((t.cost<=0)&(t.peak>=5)&(t.peak<10)).mean(),u10=((t.cost<=0)&(t.peak>=10)).mean()))).round(3); print(k); print(g)
