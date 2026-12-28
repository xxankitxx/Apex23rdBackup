"""E: every book as the third book of the pair, waits its turn, holds its slot. Base = pair with today's stop."""
from lib import *; import pickle
N=pd.read_pickle(W+'N.pkl'); keep=['day','book','rr','strike','expiry','t_in','t_out','trig','cost','ret','key']; N=N[keep]; base=pd.read_pickle(W+'base.pkl'); P=['apex_edge','spot_orb45']; L=Q.L30; E=Q.E16; rows=[]; res=[]; Z={}
g=N[N.day.isin(L)].groupby('book').day.nunique()
C=[b for b in g.index if g[b]>=15 and b not in P and not b.startswith(('conductor','trial','spot_orb45','edge_'))]; short=[b for b in g.index if g[b]<15 and not b.startswith(('conductor','trial'))]
for b in C+['noise_brk']:
    x=walk(N,P+[b]); o=cmp(base,x,L,'pair+3rd',rows,'E',b,n=500); t=x[(x.book==b)&x.day.isin(L)]; e=cmp(base,x,E,'e',n=200)
    has=N[(N.book==b)&N.day.isin(E)].day.nunique()
    o.update(book=b,added=len(t),added_lost=int((t.cost<=0).sum()),added_avg=t.cost.mean(),early=e['gain'],early_days=has); res.append(o); Z[b]=dayv(x[x.day.isin(L)],L)-dayv(base[base.day.isin(L)],L)
R=pd.DataFrame(res).set_index('book'); R.round(3).to_csv(W+'third.csv'); pickle.dump(rows,open(W+'rows_E.pkl','wb'))
c=['added','added_lost','added_avg','gain','lo','hi','odd','even','h1','h2','nobest','better','worse','losedays','oldlosedays','early','early_days']
print('tried',len(R),'too few days in 30, not tried:',short); print(R.sort_values('gain',ascending=False)[c].round(2).to_string())
print('gain positive on',(R.gain>0).sum(),'odd and even both',((R.odd>0)&(R.even>0)).sum(),'also without best day',((R.odd>0)&(R.even>0)&(R.nobest>0)).sum(),'also early',((R.odd>0)&(R.even>0)&(R.nobest>0)&(R.early>0)).sum())
for a,q in(('odd','even'),('even','odd')):
    s=R.sort_values(a,ascending=False); print('best on',a,':',[(b,round(s.loc[b,a],2),round(s.loc[b,q],2)) for b in s.index[:6]],'mean of the best six on the other half %.2f, all books %.2f'%(s[q][:6].mean(),R[q].mean()))
print('rank link odd/even',round(R.odd.rank().corr(R.even.rank()),2))
M=np.array([Z[b] for b in R.index]); r=np.random.default_rng(3); sd=M.std(1)/np.sqrt(30)+1e-9
t0=M.mean(1)/sd; S=r.choice([-1,1],(4000,30)); mx=np.array([((M*s).mean(1)/sd).max() for s in S]); b=t0.argmax(); print('best by t:',R.index[b],round(t0[b],2),'chance luck gives a best this good',(mx>=t0[b]).mean()); mg=np.array([(M*s).mean(1).max() for s in S]); i=M.mean(1).argmax(); print('best by gain',R.index[i],'chance',(mg>=M.mean(1)[i]).mean())
