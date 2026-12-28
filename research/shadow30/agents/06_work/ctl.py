"""control for ideas 1, 4, 6: the same exits on random_entry's purchases"""
from simx import *
T=pd.read_pickle('T.pkl'); T=T[T.book=='random_entry']; O=[]
S=dict(X); S.update({'tt8+mh15':dict(X['tt8'],mh=900),'tt8+ts':dict(X['tt8'],ts=240)})
for day,g in T.groupby('day'):
    D=B.day(day)
    for r in g.itertuples():
        r=r._replace(kind='ret'); w=dict(day=day,per=r.per,live=r.cost)
        for k,o in S.items(): w[k]=run(D,r,o)[0]
        for k,f,o in (('f10/7',(10,7),{}),('f15/7',(15,7),{}),('f20/10',(20,10),{}),('ftrail',(999,999),dict(X['tt8'],hs=7.))): w[k]=run(D,r,o,f)[0]
        O.append(w)
O=pd.DataFrame(O); O.to_pickle('ctl.pkl'); print(O.groupby('per').size()); print(O.drop(columns='day').groupby('per').mean().round(2).T.to_string())
