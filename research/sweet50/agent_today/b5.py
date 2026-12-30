from core import *
from b4 import lv,o43,sav,obk
import zlib
C=[]
def P(n,f=None,**k): C.append((n,policy2(pair=f,**k)))
L=lambda m,s,x,b:lv(m)
def pers(k,c):
    def f(m,s,x,b):
        t=s.t//1800*1800
        if t<1800*c or not b: return None
        if any(sum(q.sum>T[x.book].sum for q in T.values())>=k if x.book in T else True for T in (m.asof(t-1800*j) for j in range(c))): return None
        return b.sum
    return f
for k,c in ((5,3),(10,3),(15,3),(10,2),(10,4),(20,3)): P(f'L10+persist top{k} x{c}',L,join=lambda m,s,x,b,f=pers(k,c):lv(m) and f(m,s,x,b),maxj=1)
for sd in range(6): P(f'CONTROL L10+random book after 10:45 seed{sd}',L,join=lambda m,s,x,b,sd=sd:lv(m) and s.min>=90 and zlib.crc32(f'{sd}{x.book}{s.day}'.encode())%12==0 and 1,maxj=1)
P('persist10x3 opp43',lambda m,s,x,b:lv(m) and o43(m,s,x,b),join=lambda m,s,x,b,f=pers(10,3):lv(m) and f(m,s,x,b),maxj=1)
P('persist10x3 sideavg',lambda m,s,x,b:lv(m) and sav(0)(m,s,x,b),join=lambda m,s,x,b,f=pers(10,3):lv(m) and f(m,s,x,b),maxj=1)
P('persist two',L,join=lambda m,s,x,b,f=pers(10,3):lv(m) and f(m,s,x,b),maxj=2)
