from lib29 import *
M,Z=load('two'); z,o,n,P=Z['z'],Z['o'],Z['n'],Z['p']; M['old']=[o[i][P[i]].mean() for i in range(len(M))]; M['new']=[n[i][P[i]].mean() for i in range(len(M))]
M.loc[(M.ag=='03')&M.idea.str.startswith('1 best'),'use']=False; mk=M.book.eq('market')|M.setting.str.contains('sum of trades')
def go(tag,M,z,o,n,u):
    lab=M[u][K+['chg','chdays','days_given','old','new']].reset_index(drop=True); r=test(z[u],tag+' GAIN',lab,NB=10000,B=1000); s=r[r.pass10]; print('   pass: old book loses',int((s.old<0).sum()),'new positive',int((s.new>0).sum())); print(s[s.new>0].head(12).round(2).to_string())
    b,al=share(o[u],n[u]); r=test(al,tag+' BEYOND TRADING LESS',lab,NB=10000,B=1000); s=r[r.pass10]; print('   of these new positive',int((s.new>0).sum())); print(s.head(14).round(2).to_string())
    r=test(n[u],tag+' MAKES MONEY',lab,NB=10000,B=1000); print(r.head(14).round(3).to_string())
print('two years, rows by agent',M[M.use].groupby('ag').size().to_dict()); u=(M.use&(M.chdays>=10)&~mk).values; go('TWO YEARS',M,z,o,n,u); del Z,z,o,n
M,Z=load('e16'); u=(M.use&(M.chdays>=6)).values; go('EARLY 16',M,Z['z'],Z['o'],Z['n'],u)
# do the two short periods agree: same settings, 30 and early
A=pd.read_pickle(H+'M30b.pkl'); Q=np.load(H+'Z_l30.npz',allow_pickle=True)
q=A[A.use&(A.chdays>=10)].merge(M[M.use&(M.chdays>=5)],on=K,suffixes=('','_e')); from scipy.stats import spearmanr
for nm,s in(('all',q),('calm',q[(q.old>-2)&(q.old_e>-2)])):
    print(nm,len(s),'rank agreement 30 vs early: gain %.2f, own day %.2f'%(spearmanr(s.gain,s.gain_e)[0],spearmanr(s.new,s.new_e)[0])); 
    for c in('gain','new'):
        for f in(.01,.05,.1): t=s.nlargest(max(1,int(len(s)*f)),c); print(f'   {c} best {f:.0%} of 30 days ({len(t)}): {t[c].mean():+.1f} -> early {t[c+"_e"].mean():+.1f} (all {s[c+"_e"].mean():+.1f}), positive {(t[c+"_e"]>0).mean():.0%}')
