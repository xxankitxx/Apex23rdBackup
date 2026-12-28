import sys; from rebuild import *
t0,fut,bnf,spot,mins,fc=load('2026-12-24'); band=noise_brk.band_for('2026-12-24')[0]
from collections import Counter
for w in(0,.3,.5,.7,1):
  f=spot*(1-w)+fut*w
  for lag in(0,):
    mm={};bad=Counter();ok=n=0
    for r in mins:
        i=int(r['ts']-t0)-lag
        if 1300<i<11700:
            s=sidenow.read(i,f,band,mm); n+=1; ok+=s['score']==r['now']['score']
            for a,b in zip(s['readings'],r['now']['readings']): bad[a['key']]+=a['dir']!=b[1]
    print(w,lag,ok,n,dict(bad))
