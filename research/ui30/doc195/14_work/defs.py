"""One line per definition and group (main comparison), and the smallest effect the test would have seen."""
from stats import *
pd.set_option('display.width',220); rows=[]
for nm,t in (('base','1 / 2 / 90'),('d_1_2_180','1 / 2 / 180'),('d_1_3_90','1 / 3 / 90'),('d_1.5_3_180','1.5 / 3 / 180')):
    c=pd.read_csv(H+f'res_{nm}.csv'); rng=np.random.default_rng(7); days=sorted(c.day.unique())
    for g,k in groups(c):
        r=line(c[np.asarray(k)],days,rng); rows.append(dict(definition=t,group=g,**r))
    q=c[c.o.isin(['held','broke'])]; 
    rows.append(dict(definition=t,group='(steps after)',**line(c,days,rng,('ah','ab')))); rows.append(dict(definition=t,group='(formula)',**line(c,days,rng,('f',None))))
t=pd.DataFrame(rows); t['seen']=2.8*t.sd; t.round(3).to_csv(H+'table_definitions.csv',index=False)
print(t.drop(columns=['slo','shi','rlo','rhi']).round(2).to_string(index=False))
