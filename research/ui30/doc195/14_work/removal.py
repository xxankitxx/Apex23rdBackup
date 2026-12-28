"""Does it change anything when levels not finished or not confirmed at the purchase are taken out?"""
from stats import *
pd.set_option('display.width',220)
v=pd.read_csv(H+'visits_checked.csv')[['q','sw_diff','sw_later_diff','sw_known_age','day_off','or_off','traded']]
allv=pd.read_csv(H+'visits_checked.csv'); rows=[]; rng=np.random.default_rng(7)
def flags(c):
    L=c.label.fillna(''); early=L.str.contains('OR ')&(c.sec<1800)
    sw=L.str.contains('swing'); nopiv=sw&~(c.sw_diff<=c.w); 
    false_day=L.str.contains('day ')&(c.day_off>.01*c.level)
    young=(sw&(c.sw_known_age<300)&~L.str.contains('prior'))|(L.str.contains('day ')&~sw&(c.ext_age<300))
    return early,nopiv,false_day,young
E,Np,F,Y=flags(allv); con=allv.state=='contact'
print('observations 11,749: opening range before 09:30',int(E.sum()),'| swing without a confirmed pivot within one width',int(Np.sum()),'| false day extreme',int(F.sum()),'| younger than 5 min',int(Y.sum()))
for nm in ('base','d_1_2_180','d_1_3_90'):
    c=pd.read_csv(H+f'res_{nm}.csv').merge(v,on='q',how='left'); days=sorted(c.day.unique()); e,n,f,y=flags(c); r=c.o.isin(['held','broke'])
    if nm=='base':
        print('contacts resolved: early OR',int((e&r).sum()),'held',int((e&(c.o=='held')).sum()),'| no pivot',int((n&r).sum()),'held',int((n&(c.o=='held')).sum()),'| false day',int((f&r).sum()),'| young',int((y&r).sum()))
    for t,k in (('all',r),('without early opening range',~e),('without unconfirmed swings',~n),('without both',~(e|n)),('and without false day extremes',~(e|n|f)),('only levels 5 min old or more',~(e|n|f|y)),('only the young ones',y)):
        rows.append(dict(definition=nm,set=t,**line(c[k],days,rng)))
t=pd.DataFrame(rows); print(t.drop(columns=['slo','shi','rlo','rhi']).round(2).to_string(index=False)); t.round(3).to_csv(H+'table_removal.csv',index=False)
