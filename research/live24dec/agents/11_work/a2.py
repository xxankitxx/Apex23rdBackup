"""Follow-up to A4 (written after A4 showed the widest 61 opening ranges lose just as much): which of the two is it? And first-minute g, live-style."""
from a import *
W=[r for r in P if r['w']>=.6]; print('cross table, wide = opening range 0.6 % or more of Nifty')
for wn,wf in(('wide',lambda r:r['w']>=.6),('not wide',lambda r:r['w']<.6)):
    for gn,gf in(('far >=0.5',lambda r:r['g']>=.5),('near',lambda r:r['g']<.5)):
        q=[r for r in P if wf(r) and gf(r)]; print(wn,gn,len(q),'lost',L(q),'mean %+.2f'%M(q) if q else '')
line('wide >=0.6 against the rest',W,[r for r in P if r['w']<.6]); line('inside wide only',*sp5(W))
w2=[r for r in P if r['w']>=.78]; line('inside widest 61',*sp5(w2))
print('correlation of distance and width %.2f'%np.corrcoef([r['g'] for r in P],[r['w'] for r in P])[0,1])
print('rule per year: refused trades and what they made'); 
for y in('2024','2025','2026'):
    q=[r for r in P if r['g']>=.5 and r['day'][:4]==y]; print(y,len(q),'sum %+.0f'%sum(r['net'] for r in q),'winners refused',sum(r['net']>0 for r in q),'sum %+.0f'%sum(r['net'] for r in q if r['net']>0))
