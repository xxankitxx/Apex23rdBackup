import sys; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec','D:/ApexOptions/research/shadow30/agents/19_work']
import numpy as np,pandas as pd,bench30 as Q,re,warnings; warnings.filterwarnings('ignore'); pd.set_option('display.width',250)
T=Q.t30(); T=T[~T.book.str.match(r'conductor|trial_')]; L=Q.L30; n=30
S=T.groupby(['book','day']).cost.sum().unstack().reindex(columns=L).fillna(0); N=T.groupby(['book','day']).size().unstack().reindex(columns=L).fillna(0); D=T.groupby('book').apply(lambda g:Q.daily(g)).unstack().reindex(columns=L) if False else pd.DataFrame({b:Q.daily(g).reindex(L).fillna(0) for b,g in T.groupby('book')}).T
g=[l.split()[1:] for l in open('D:/ApexOptions/research/shadow30/agents/16_work/corr.txt') if re.match(r'^  \d+ \S',l)]; g=[x for x in g if x[0] in S.index]; gm={b:i for i,x in enumerate(g) for b in x}
ok=(N.sum(1)>=20)&((N>0).sum(1)>=10); B=[b for b in S.index if ok[b]]; print('books with 20+ trades on 10+ days',len(B)); rep={}
for b in B: rep.setdefault(gm.get(b,b),[]).append(b)
print('different sets of buys among them',len(rep),'| the live book and others:',{b:len(rep[gm.get(b,b)]) for b in('apex_edge','spot_orb45','c20_9y')})
s,m=S.loc[B].values,N.loc[B].values; mu=s.sum(1)/m.sum(1); I=(s-mu[:,None]*m)/m.mean(1)[:,None]; se=I.std(1,ddof=1)/np.sqrt(n); rng=np.random.default_rng(1); W=rng.multinomial(n,[1/n]*n,40000)
G=(W@I.T)/n; grp=np.array([list(rep).index(gm.get(b,b)) for b in B]); lab=pd.DataFrame(dict(book=B,trades=m.sum(1).astype(int),days=(m>0).sum(1),avg=mu,se=se,day=D.loc[B].mean(1).values))
for z0,nm in((0,'true result zero after costs'),(-.5,'true result = the cost, about -0.5 %')):
    t=(mu-z0)/se; lab['score']=t; lab['alone']=[(G[:,i]>=mu[i]-z0).mean() for i in range(len(B))]; mt=(G/se).max(1); ma=G.max(1); lab['best_by_luck']=[(mt>=x).mean() for x in t]
    print(f'\nBOOKS, if {nm}: best average by luck, middle {np.median(ma)+z0:+.1f} %, 95 % {np.percentile(ma,95)+z0:+.1f} %; best score by luck middle {np.median(mt):.2f}, 95 % {np.percentile(mt,95):.2f}; top real score {t.max():.2f}, chance {np.mean(mt>=t.max()):.2f}')
    big=m.sum(1)>=50; ma=G[:,big].max(1); print(f'   books with 50+ trades ({big.sum()}): best average by luck middle {np.median(ma)+z0:+.1f}, 95 % {np.percentile(ma,95)+z0:+.1f}; real best {mu[big].max():+.2f} {np.array(B)[big][mu[big].argmax()]}, as good by luck {np.mean(ma+z0>=mu[big].max()):.2f}')
    x=lab.sort_values('score',ascending=False).reset_index(drop=True); x.index+=1; print(x.head(12).round(2).to_string()); print(x[x.book.isin(['spot_orb45','c20_9y','apex_edge','random_entry'])].round(2).to_string())
# drop two days
k=~np.isin(L,['2026-11-17','2026-12-08'])
for b in('apex_edge','spot_orb45','c20_9y'): i=B.index(b); print(b,'without 17 Nov, 8 Dec: avg',round(s[i][k].sum()/m[i][k].sum(),2),'trades',int(m[i][k].sum()),'best two days off',end=' '); o=np.argsort(-s[i])[2:]; print(round(s[i][o].sum()/m[i][o].sum(),2))
# choose book by half
def half(a,b,nm):
    q=(m[:,a].sum(1)>=10)&(m[:,b].sum(1)>=10)&((m[:,a]>0).sum(1)>=5); A1=s[:,a].sum(1)/np.maximum(m[:,a].sum(1),1); B1=s[:,b].sum(1)/np.maximum(m[:,b].sum(1),1); d=D.loc[B].values; da,db=d[:,a].mean(1),d[:,b].mean(1)
    # one book per set of buys: the best of the set in the picking half
    R=pd.DataFrame(dict(book=B,grp=grp,a=A1,b=B1,da=da,db=db))[q]; R1=R.sort_values('a',ascending=False).drop_duplicates('grp'); R2=R.sort_values('da',ascending=False).drop_duplicates('grp')
    print(f"\n{nm}: {len(R1)} sets. Best by average: {R1.book.iloc[0]} {R1.a.iloc[0]:+.2f} -> {R1.b.iloc[0]:+.2f} %. top 5 {R1.a[:5].mean():+.2f} -> {R1.b[:5].mean():+.2f}; all {R1.a.mean():+.2f} -> {R1.b.mean():+.2f}; bottom 5 {R1.a[-5:].mean():+.2f} -> {R1.b[-5:].mean():+.2f}; rank agreement {R1.a.rank().corr(R1.b.rank()):.2f} | by day: {R2.book.iloc[0]} {R2.da.iloc[0]:+.1f} -> {R2.db.iloc[0]:+.1f} a day; top 5 {R2.da[:5].mean():+.1f} -> {R2.db[:5].mean():+.1f}, all -> {R2.db.mean():+.1f}")
    print('   top 5:',', '.join(f'{r.book} {r.a:+.1f}->{r.b:+.1f}' for r in R1[:5].itertuples())); print('   ',{b:(round(A1[B.index(b)],2),round(B1[B.index(b)],2)) for b in('apex_edge','spot_orb45','c20_9y')})
i=np.arange(30); half(i<15,i>=15,'first 15 -> last 15'); half(i>=15,i<15,'last 15 -> first 15'); half(i%2==0,i%2==1,'odd -> even'); half(i%2==1,i%2==0,'even -> odd')
# sessions needed
kpd=m.sum(1)/30; sdday=I.std(1,ddof=1); lab['perday']=kpd; lab['sd']=sdday
print('\nSESSIONS NEEDED to see +1 % a trade (one-sided 5 % test, 8 in 10 chance to see it); and for a coin-flip chance')
tr=T.groupby('book').cost.std()
for lo,hi,c in((.7,1.4,1),(2.2,4.2,3),(4.6,8,6)):
    q=(kpd>=lo)&(kpd<=hi); v=sdday[q]; nn=lambda x,z:(z*x)**2
    one=lab[q].assign(g=grp[q]).groupby('g').sd.median(); print(f'about {c} a day ({lo}-{hi}): {q.sum()} books, {len(one)} sets; spread of the per-trade average by day {np.percentile(one,25):.1f} / {one.median():.1f} / {np.percentile(one,75):.1f}; sessions 80 %: {nn(np.percentile(one,25),2.486):.0f} / {nn(one.median(),2.486):.0f} / {nn(np.percentile(one,75),2.486):.0f}; 50 %: {nn(one.median(),1.645):.0f}; single trade spread {tr[lab.book[q]].median():.1f}; with best-of-50 bar (score 3.2) 80 %: {nn(one.median(),3.2+.84):.0f}')
for b in('apex_edge','spot_orb45','c20_9y','random_entry'): i=B.index(b); print(b,'per day',round(kpd[i],1),'spread',round(sdday[i],1),'sessions for +1 % at 80 %:',round((2.486*sdday[i])**2),'; to confirm its own average:',round((2.486*sdday[i]/abs(mu[i]))**2))
