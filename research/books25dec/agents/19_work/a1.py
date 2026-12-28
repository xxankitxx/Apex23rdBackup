from core import *
L=live(); json.dump({k:{d:v for d,v in x.items()} for k,x in L.items()},open('live.json','w'),default=float)
b=L['today']
for d,(rs,T) in b.items(): print(d,round(rs),' '.join(f"{t['id'][0]}{t['id'][1]} {t['net']:+.1f}{'*' if t['book']=='O' else ''}" for t in T),'| L1',round(L['10/3'][d][0]),'late',round(L['late'][d][0]),'both',round(L['10/3+late'][d][0]))
print('g',[(d,t['id'][1],round(t['g'],2)) for d,(r,T) in b.items() for t in T if t['book']=='O' and t['g'] is not None and t['g']>=.45])
print('no g',[(d,t['id'][1]) for d,(r,T) in b.items() for t in T if t['book']=='O' and t['g'] is None])
