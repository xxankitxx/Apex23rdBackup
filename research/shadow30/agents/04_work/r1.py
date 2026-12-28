import sys; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']
from rep import *
for b,bk in(('RG','spot_dual_rg'),('LT','lvl_trail')):
    for per,ds in(('30',Q.L30),('early',Q.E16)):
        x=X[X.day.isin(ds)&(X.books.str.split().apply(lambda v:bk in v))] if per=='30' else X[X.day.isin(ds)]
        print('==',b,per,'trades',len(x),'expiry',x.exp.sum())
        for s in 'A1 A2 A3'.split(): print(f'{s:4}',cmp(x,b+':none',f'{b}:{s}'))
        R=np.array(x[b+':rand'].tolist()); ch=np.array(x[b+':randb'].tolist()); a=x[b+':none'].values
        g=(R-a[:,None]).sum(0); print('  random levels: sum of change, middle %.1f, 5 to 95 %%: %.1f to %.1f; level sales per draw %.0f; real A1 beats %.0f %% of draws'%(np.median(g),*np.percentile(g,[5,95]),ch.sum(0).mean(),100*(g<(x[b+':A1']-x[b+':none']).sum()).mean()))
        for s in 'B15 B25 B40 G D3 D6 D9 E16 E20 E30'.split(): print(f'{s:4}',cmp(x,b+':A1',f'{b}:{s}'))
