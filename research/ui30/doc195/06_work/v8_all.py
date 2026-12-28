"""Second look: the lines for all books together that agent 25 did not check. New code, from all_small.pkl."""
import hdr, numpy as np, pandas as pd
D=pd.read_pickle('all_small.pkl')
for c in ('day','book','key','st'): D[c]=D[c].astype(str)
D['e']=D.t_out.where(D.t_out.notna(),D.hold_s); D['ok']=D.ok.astype(bool); D['m']=D.gap.astype(str)=='True'; k=['day','key','t_in','e']
g=D.groupby(k,sort=False).agg(copies=('book','size'),books=('book','nunique'),okn=('ok','sum'),mk=('m','sum'),worst=('res','min'),best=('res','max'),seen=('st',lambda s:(s=='seen').any()),nev_lo=('best_net','max'),up_lo=('hi','min'),up_hi=('hi','max'))
s=g[g.seen]; l=s[s.worst<0]
print('different trades',len(g),'| with saved quotes',len(s),'| lost',len(l),'| never above cost, in every copy',int((l.nev_lo<=0).sum()),'| 5 % up, in every copy',int((l.up_lo.round(5)>=5).sum()),'in at least one',int((l.up_hi.round(5)>=5).sum()))
f=D.drop_duplicates(k); f=f[f.st=='seen']; q=f[f.res<0]; print('first copy only: lost',len(q),'never',int((q.best_net<=0).sum()),'5 % up',int((q.hi.round(5)>=5).sum()),f'= {100*(q.hi.round(5)>=5).mean():.0f} %')
print('trades in more than one book',int((g.books>1).sum()),'| most books with one and the same trade',int(g.books.max()),g.books.idxmax(),'| rows that are repeats',len(D)-len(g),f'= {100*(len(D)-len(g))/len(D):.0f} % of all rows')
print('pass for one book, fail for another',int(((g.okn>0)&(g.okn<g.copies)).sum()),'| of these where only the mark differs',int(((g.okn>0)&(g.okn<g.copies)&(g.mk>0)&(g.mk<g.copies)).sum()))
L=sorted(D.day.unique())[-30:]; h=g[g.index.get_level_values(0).isin(L)]; print('30 sessions: different trades',len(h),'lost',int((h.worst<0).sum()),'| docs/193: 23,332 and 13,281 lost')
