from lib29 import *
import tools as L
print(L.L30[0],L.L30[9],L.L30[10],L.L30[19],L.L30[20],L.L30[29])
M,Z=load(); b,al=share(Z['o'],Z['n']); u=(M.use&(M.chdays>=10)).values; r=test(al[u],'beyond',M[u][K+['old','new']]); s=r[r.pass10]; print(len(s),'neighbour',s.idea.str.startswith('8').sum(),'old>-2',(s.old>-2).sum(),'old<-5',(s.old<-5).sum()); o=s[~s.idea.str.startswith('8')]; print(len(o),(o.old<-5).sum(),(o.old>-2).sum(),(o.new>0).sum())
print(s[s.old>-2].round(2).to_string()); print(o[o.new>0].round(2).to_string()); keep=~np.isin(Z['days'].astype(str),OUT)
x=o[(o.new>0)|(o.old>-2)]; ix=M.reset_index().merge(x[K],on=K)['index']
for i in ix: v=Z['n'][i]; print(M.ag[i],M.idea[i][:30],M.setting[i],M.book[i][:22],'new day',v.mean().round(2),'no3',v[keep].mean().round(2),'without best 3',np.sort(v)[:-3].mean().round(2))
