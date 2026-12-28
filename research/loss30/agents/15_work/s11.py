from lib import *
import re
src=open('D:/ApexOptions/apex/engine/conductor.py',encoding='utf8').read(); m=re.search(r'SIDE_TAPE_BOOKS\s*=\s*(\([^)]*\))',src); print(m.group(1) if m else 'computed elsewhere')
A,B=load(); f=lambda t:pd.to_datetime(t+19800,unit='s').strftime('%H:%M:%S'); e=pd.read_pickle('ev.pkl'); q=e[(e.acct=='conductor_sl')&e.why.str.contains('side lock')].groupby('day').first()
BK=eval(m.group(1)) if m else [b for b in B.book.unique() if b.startswith('c20')]
for d,r in q.iterrows():
    sd=r.key.rsplit('|',1)[-1]; x=B[(B.day==d)&B.book.isin(BK)&(B.rr==sd)&(B.t_out<=r.t)].sort_values('t_out').tail(12); print(d,f(r.t),sd,r.why[:70],'| rows',len(x),'different purchases (contract, buy within 5 s)',x.assign(b=(x.t_in//5)).drop_duplicates(['key','b']).shape[0],'net lost',int((x.cost<=0).sum()))
