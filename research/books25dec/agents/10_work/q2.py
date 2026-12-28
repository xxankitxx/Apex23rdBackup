from sim import *
L=fam(); L=L[~L.book.isin(['c20_9x_r002','c20_9x_r004','pm_c20_9y'])]; L['exp']=L.dte==0; L['sig2']=(L.sort_values(['day','rr','strike','expiry','t_in']).groupby(['day','rr','strike','expiry']).t_in.diff().fillna(99)>3).cumsum()
L['j']=[bad(r.day,int(r.t_in)-B.day(r.day).base,int(r.t_out)-B.day(r.day).base) for r in L.sort_values('day').itertuples()] if False else False
bks=[b for b in 'c20_8x c20_9e c20_9h c20_9t c20_9v c20_9s c20_9x fr_c20_9y fx_c20_9y lw_c20_9y pgb_c20_9y rx_c20_9y st15_c20_9y tp_c20_9y ts_c20_9y'.split()]
L['x']=L.net
P=L.pivot_table(index=['day','exp','sig2'],columns='book',values='x',aggfunc='first').reset_index(); K=L.pivot_table(index=['day','exp','sig2'],columns='book',values='peak_bid',aggfunc='max').max(axis=1)
print('vs c20_9x (or c20_9y when the twin is of y): same buy within 3 s')
for ex in(True,False):
  for lab,f in(('all',P.day>'0'),('before 21 Nov',P.day<'2026-11-21'),('from 21 Nov',P.day>='2026-11-21')):
    print('\nEXPIRY' if ex else '\nOTHER',lab)
    for b in bks:
        ref='c20_9y' if '9y' in b else 'c20_9x'
        if b=='c20_9x': ref='c20_9y'
        z=P[(P.exp==ex)&f&P[b].notna()&P[ref].notna()]
        if len(z)<5: continue
        d=z[b]-z[ref]; ds=d.groupby(z.day).sum()
        print('%-12s vs %-7s n %3d days %2d | lost %3d vs %3d | mean %+6.2f vs %+6.2f | sum change %+6.0f, w/o best 2 %+6.0f | changed %3d better %3d worse %3d | days up %d down %d | losers turned %d winners lost %d'%(b,ref,len(z),z.day.nunique(),(z[b]<=0).sum(),(z[ref]<=0).sum(),z[b].mean(),z[ref].mean(),d.sum(),d.sum()-np.sort(d)[-2:].sum(),(abs(d)>1).sum(),(d>1).sum(),(d<-1).sum(),(ds>1).sum(),(ds<-1).sum(),((z[ref]<=0)&(z[b]>0)).sum(),((z[ref]>0)&(z[b]<=0)).sum()))
