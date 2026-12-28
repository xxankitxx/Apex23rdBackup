"""All numbers quoted in 14.md, printed once from the saved results."""
from lib import *
t=pd.read_csv(H+'table_definitions.csv'); g=t[~t.group.str.startswith('(')]
print('comparisons',len(g),'95 % range without zero',g[(g.lo>0)|(g.hi<0)][['definition','group','diff','lo','hi']].values.tolist())
b=pd.read_csv(H+'table_base.csv'); print('stricter range without zero in the base table',int(((b.slo>0)|(b.shi<0)).sum()),b[['group','slo','shi']].round(1).values.tolist())
print(t[t.group=='all'][['definition','n','real','none','diff','lo','hi']].round(1).to_string(index=False))
v=pd.read_csv(H+'visits_checked.csv'); L=v.label; E=L.str.contains('OR ')&(v.sec<1800); print('OR early',int(E.sum()),'also day extreme or swing',int((E&(L.str.contains('day ')|L.str.contains('swing'))).sum()),'of OR',int(L.str.contains('OR ').sum()))
s=v[L.str.contains('swing')]; print('swings',len(s),'match a known one within a width',int((s.sw_diff<=s.w).sum()),'rest',int((~(s.sw_diff<=s.w)).sum()),'of the rest equal to a later one',int(((~(s.sw_diff<=s.w))&(s.sw_later_diff<=.051)).sum()))
d=v[L.str.contains('day ')]; print('day extremes',len(d),'not the day extreme by over 1 %',int((d.day_off>.01*d.level).sum()))
