import sys; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec','D:/ApexOptions/research/shadow30/agents/19_work']
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from luck import *
print('exact copies'); key=pd.Series([tuple(np.round(z,1)) for z in Z]); 
for i in np.flatnonzero(M.dup): j=key[key==key[i]].index[0]; print('  ',M.ag[i],M.idea[i][:28],'|',M.setting[i][:34],'|',M.book[i],'= ',M.ag[j],M.idea[j][:20],'|',M.setting[j][:34],'|',M.book[j])
print('no change',M[M.nochange].groupby(['ag','idea']).size().to_dict())
od=old.values.mean(1); calm=use&(M.chdays>=10).values&(np.abs(od)<5); keep=~np.isin(days,['2026-11-17','2026-12-08'])
for nm,dy in(('all',np.ones(30,bool)),('without two days',keep)):
    X=Z[calm][:,dy]; l=M[calm].reset_index(drop=True); g=test(X,'CALM BOOKS (old average day within 5 %), day gain, '+nm,l,True); print(g.head(8).round(3).to_string()); test(np.clip(X,-10,10),'CALM capped, '+nm,l)
nf=use&(M.chdays>=10).values&~M.ag.isin(['12','13','16']).values; l=M[nf].reset_index(drop=True); g=test(Z[nf],'AGENTS 01-11, 14, 15 only',l,True); print(g.head(16).round(3).to_string())
import bench30 as Q
T=Q.t30(); L=Q.L30; r=np.random.default_rng(7)
def arr(b): g=T[T.book==b].groupby('day').cost; return g.sum().reindex(L).fillna(0).values,g.size().reindex(L).fillna(0).values
def stat(s,m): mu=s.sum(-1)/m.sum(-1); e=(s-mu[...,None]*m)/m.mean(-1)[...,None]; return mu,e.std(-1,ddof=1)/np.sqrt(s.shape[-1])
for b in('apex_edge','edge_bracket_only','edge_gate_only','spot_orb45','c20_9y'):
    s,m=arr(b); mu,se=stat(s,m); k=r.integers(0,30,(40000,30)); mb,sb=stat(s[k],m[k]); t=(mb-mu)/sb; tr=mu/se; x=(s,m); W=s[m>0]/m[m>0]
    f=r.choice([-1,1],(40000,30)); print(b,'avg',round(mu,2),'score',round(tr,2),'alone, spread redone in each draw',round((t>=tr).mean(),4),'sign flip',round(((f*s).sum(1)>=s.sum()).mean(),4),'range 90 %',np.percentile(mb,[5,95]).round(2),'days up',int((s>0).sum()),'of',int((m>0).sum()),'10-day thirds',[round(s[i:i+10].sum()/max(m[i:i+10].sum(),1),2) for i in(0,10,20)])
E_=Q.early(); g=E_[E_.book=='apex_edge']; print('apex early',len(g),round(g.cost.mean(),2),'days',g.day.nunique())
print('design: how much days move together'); rows=[]
for b in T.book.unique():
    if b.startswith(('conductor','trial_')): continue
    s,m=arr(b); n=m.sum()
    if n<20 or (m>0).sum()<10: continue
    v=T[T.book==b].cost.std(); mu,se=stat(s,m); rows.append((b,n/30,v,(se*np.sqrt(30))**2*(n/30)/v**2))
R=pd.DataFrame(rows,columns='book perday sd deff'.split()); R['c']=pd.cut(R.perday,[.6,1.6,4.5,9]); print(R.groupby('c')[['sd','deff']].quantile([.25,.5,.75]).unstack().round(2).to_string())
for sd in(12,14):
    print('one-trade spread',sd,{k:[round(2.486**2*sd**2*d/k) for d in(1,1.3,2)] for k in(1,3,6)})
def power(b,n,add=1.,N=4000):
    s,m=arr(b); mu=s.sum()/m.sum(); s=s-(mu-add)*m; k=r.integers(0,30,(N,n)); a,e=stat(s[k],m[k]); return (a/e>1.645).mean()
for b,ns in(('m1.5_s0.4',(300,870,1100)),('spot_orb45',(1000,3500)),('apex_edge',(100,193,300)),('t28_gap',(80,150,250)),('c20_9y',(150,300,632))): print('checked by drawing days:',b,{n:round(float(power(b,n)),2) for n in ns})
