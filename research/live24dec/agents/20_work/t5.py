"""Report 14 with my own statistics, from the raw trade rows. Costs 0, 0.16 (its own measured gap), 0.51. Day-level sign test and day bootstrap; bad end tested against luck too."""
import pickle,numpy as np,collections
W='D:/ApexOptions/research/live24dec/agents/14_work/';R=[r for f in('rows0','rows1') for r in pickle.load(open(W+f+'.pkl','rb')) if r.get('entry') and r.get('exit') is not None]
A,Z=1798095808,1798096833;R=[r for r in R if not(r['t_in']<=A+5 and r.get('t_out',0)>=Z-2 and r['day']=='2026-12-24')]
rng=np.random.default_rng(4);days=sorted({r['day'] for r in R});di={d:i for i,d in enumerate(days)}
G=collections.defaultdict(list)
for r in R:G[r['book']].append((di[r['day']],100*(r['exit']/r['entry']-1)))
bk=[b for b in G if len(G[b])>=10 and len({x[0] for x in G[b]})>=5];print(len(R),'trades',len(bk),'books')
S=np.zeros((len(days),len(bk)));N=S.copy()
for j,b in enumerate(bk):
    for d,x in G[b]:S[d,j]+=x;N[d,j]+=1
g=(N>0).sum(0);n=N.sum(0)
ix=rng.integers(0,len(days),(4000,len(days)));C=np.zeros((4000,len(days)));np.add.at(C,(np.arange(4000)[:,None],ix),1)
for c in(0,.16,.51):
    s=S-c*N;m=s.sum(0)/n;se=np.sqrt(((s-m*N)**2).sum(0)*g/(g-1))/n;t=m/se
    with np.errstate(all='ignore'):z=((C@s)/(C@N)-m)/se
    mx=np.nanmax(z,1);mn=np.nanmin(z,1);j=t.argmax()
    print('cost %.2f: all trades %+.2f, books up %d; best %s mean %+.2f t %.2f chance of luck %.3f; t<-2: %d books; worse than luck reaches 5 in 100 (t<%.2f): %d books: %s'%(c,s.sum()/n.sum(),(m>0).sum(),bk[j],m[j],t[j],(mx>=t[j]).mean(),(t<-2).sum(),np.quantile(mn,.05),(t<np.quantile(mn,.05)).sum(),[bk[k] for k in np.argsort(t)[:12] if t[k]<np.quantile(mn,.05)]))
# Pullback against its own twins, same entry matched one by one
T=collections.defaultdict(dict)
for r in R:
    if r['book'] in('apex_edge','edge_gate_trail','edge_gate_only','edge_bracket_only'):T[r['book']][r['day'],int(r['t_in']),r['strike'],r['rr']]=r
for b in('edge_gate_trail','edge_gate_only'):
    p=[]
    for (d,ti,k,rr),r in T['apex_edge'].items():
        q=[x for (d2,t2,k2,r2),x in T[b].items() if (d2,k2,r2)==(d,k,rr) and abs(t2-ti)<=60]
        if q:p.append((100*(r['exit']/r['entry']-1),100*(q[0]['exit']/q[0]['entry']-1)))
    p=np.array(p);print('Pullback v',b,'same entries',len(p),'of',len(T['apex_edge']),'Pullback %+.2f twin %+.2f; Pullback on its unmatched entries %+.2f'%(p[:,0].mean(),p[:,1].mean(),(sum(100*(r['exit']/r['entry']-1) for r in T['apex_edge'].values())-p[:,0].sum())/max(1,len(T['apex_edge'])-len(p))))
for d1,d2 in(('2026-10','2026-11-27'),('2026-11-27','2026-12-02'),('2026-12-02','2027')):
    for b in('apex_edge','spot_orb45'):
        x=[100*(r['exit']/r['entry']-1)-.51 for r in R if r['book']==b and d1<=r['day']<d2];print(b,d1,d2,len(x),'lost',sum(v<=0 for v in x),'mean %+.2f'%(np.mean(x) if x else 0))
print('exit reasons apex_edge',collections.Counter((r.get('reason') or '')[:16] for r in R if r['book']=='apex_edge').most_common(12))

x=sorted([(100*(r['exit']/r['entry']-1)-.51) for r in R if r['book']=='spot_orb45' and r['day']>='2026-12-02']);print('ORB under the present 10 pct stop:',len(x),'best',x[-1],'mean without it',np.mean(x[:-1]))
