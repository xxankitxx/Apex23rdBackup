"""Corrected second half of section 4 of docs/195: numbers come straight from D.pkl.gz (my own recount of the ledgers and the quote archive)."""
import hdr, numpy as np, pandas as pd
D=pd.read_pickle('D.pkl.gz'); D['end']=D.t_out.fillna(D.hold_s); s=D.st=='seen'; D['hi5']=D.hi.round(5)>=5
arch=s&(D['align'].abs().round(5)<=1)&(D.share.round(5)>=.8)&(D.gapmax<=10)&(D.first_s.round(5)<=5)
SIX=[('apex_edge','Pullback'),('spot_orb45','Opening range'),('conductor','Live account, under all its changing rules'),('noise_brk','Breakout'),('ts_c20_9y','Leader'),('random_entry','Compare random (random moment, side of the last minute)')]
L=['| Book | Trades | Lost | Were 5 % up and still lost | Losers that never showed a sale above cost | Days traded |','|---|---:|---:|---:|---:|---:|']
for b,n in SIX:
    x=D[D.book==b]; y=x[x.st=='seen']; l=y.res<0; L.append(f'| {n} | {len(x)} | {int((x.res<0).sum())} | {int((l&y.hi5).sum())} of {int(y.hi5.sum())} | {int((l&(y.best_net<=0)).sum())} | {x.day.nunique()} |')
U=D.drop_duplicates(['day','key','t_in','end']); u=U[U.st=='seen']; l=u.res<0; a=arch[u.index]
par=(f'All 46 sessions, every trade, lost ones first. These are **not matched experiments**. The books have different horizons, eligibility, dates and exits, and they overlap: 131 of the Live account\'s 193 purchases are also in the rows of the four named books. '
 f'The {len(D):,} ledger records are {len(U):,} different trades when the same purchase and sale counts once, whatever the number of units or the price basis. {len(u):,} of them have saved quotes. {int(l.sum()):,} lost, {int((l&(u.best_net<=0)).sum()):,} of these never showed a sale above cost and {int((l&u.hi5).sum()):,} ({100*(l&u.hi5).sum()/l.sum():.0f} %) had been 5 % up on the bid. '
 'An earlier version of this table counted only trades that passed a quality screen. That screen used the engine\'s own pause mark, which 83 of the 170 books can never carry, so it was not the same test for every book. No pooled book balance represents investable capital.')
print('\n'.join(L)); print(par); print('archive-only screen on different trades:',int(a.sum()),'lost',int((l&a).sum()),'never',int((l&a&(u.best_net<=0)).sum()),'5 %',int((l&a&u.hi5).sum()))
P='D:/ApexOptions/docs/195_FULL_PERIOD_TRADES_AND_DYNAMIC_LEVELS_25DEC.md'; t=open(P,encoding='utf-8',newline='').read(); nl='\r\n' if '\r\n' in t else '\n'; R=t.split(nl)
i=next(k for k,v in enumerate(R) if v.startswith('| Actual saved book | Rows')); j=next(k for k,v in enumerate(R) if v.startswith('These are **not matched experiments**')); assert 0<j-i<12 and R[j-1]==''
R[i:j+1]=L+['',par]; open('195_section4_fixed.md','w',encoding='utf-8',newline='').write(nl.join(R))
