from core import *
from collections import Counter
L=load(lambda m:m['book'] in('apex_edge','spot_orb45'))
g=[t for t in L if str(t.m['gap'])=='True']; print('gap flagged by day',sorted(Counter(t.day for t in g).items())); print('all by day',sorted(Counter(t.day for t in L).items()))
print('not flagged but price >1%',[(t.day,t.book,t.m['time_in'],round(t.near,2)) for t in L if str(t.m['gap'])!='True' and abs(t.near)>1])
print('flagged: price ok',sum(abs(t.near)<=1 for t in g),'share ok',sum(t.share>=.8 for t in g),'gapmax<=10',sum(t.gapmax<=10 for t in g)); print('flagged gapmax',sorted(t.gapmax for t in g)[-15:])
print('unflagged with gapmax>10',sum(t.gapmax>10 for t in L if str(t.m['gap'])!='True'))
print('screened (document rule)',{b:sum(t.screen for t in L if t.book==b) for b in('apex_edge','spot_orb45')})
