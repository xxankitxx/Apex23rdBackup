"""Rebuild once per day and keep: 45-min window, 12-min range, range mode (own code)."""
import numpy as np,os,sys
from collections import deque
from pb import rebuild,B,S0
os.makedirs('c',exist_ok=True)
for day in B.days():
    p=f'c/{day}.npz'
    if os.path.exists(p): continue
    r=rebuild(day); x=r['sp']; n=len(x)
    from pandas import Series
    s=Series(x); r['h12']=s.shift(1).rolling(720,min_periods=700).max().values; r['l12']=s.shift(1).rolling(720,min_periods=700).min().values
    ro=np.zeros(n,bool); hi=lo=None; on=False; th=tl=0
    for i in range(S0+1,n):
        v=x[i]
        if v!=v: continue
        if hi is None: hi=lo=v; th=tl=i
        if v>hi: hi,th,on=v,i,False
        if v<lo: lo,tl,on=v,i,False
        leg=hi-lo
        if not on and leg>=100 and ((hi-v)/leg if th>tl else (v-lo)/leg)>=.618: on=True
        ro[i]=on
    np.savez_compressed(p,ro=ro,age=B.day(day).age[B.day(day).ix[B.SPOT]],base=B.day(day).base,**r)
print('done')
