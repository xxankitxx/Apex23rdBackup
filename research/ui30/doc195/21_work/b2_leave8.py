"""Look back: the December comparison with 8 December left out, and with each other day left out in turn."""
from core import *
from a4_band import simple
D=table(True);r=D['real'];names=D['names']
for y,f in (('S',1.12),('Fs',1.)):
    x=D[y+'1']-D[y];G=groups(D,x);v=G['20']|G['40'];W=ways(D,x);N=np.abs(r-simple(D,x,f));print('move on',{'S':'the index','Fs':'the forward'}[y])
    for k in ('a delta','c1 +decay calendar','c2 +decay engine','d page'):
        q=np.abs(r-W[k])-N;o=[];w=[]
        for d in np.unique(D['day'][v]):
            m=v&(D['day']!=d);o.append((q[m].mean(),names[int(d)]))
        m=v&(D['day']!=names.index('2026-12-08'));lo,hi=boot(D['day'][m],q[m]);mo=v&~D['exp'];l2,h2=boot(D['day'][mo],q[mo]);print(f"  {k:20s} all {q[v].mean():+.3f} | without 8 Dec {q[m].mean():+.3f} ({lo:+.3f} to {hi:+.3f}) | ordinary days only {q[mo].mean():+.3f} ({l2:+.3f} to {h2:+.3f}) | smallest when one day is left out {min(o)[0]:+.3f} (without {min(o)[1]})")
