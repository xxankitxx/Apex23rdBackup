from rules import *; rng=np.random.default_rng(9)
A=run({nm(s):dict(rule=s[0],x=s[1]) for s in SET}); pickle.dump(A,open('res.pkl','wb'))
def rngs(rows,k):
    D=sorted({r['day'] for r in rows}); ix={d:i for i,d in enumerate(D)}; s=np.zeros(len(D));c=np.zeros(len(D))
    for r in rows: s[ix[r['day']]]+=r['o'][k][0]-r['o']['base'][0]; c[ix[r['day']]]+=1
    I=rng.integers(0,len(D),(4000,len(D))); return np.percentile(s[I].sum(1)/c[I].sum(1),[.5,99.5])
def table(n,rows):
    b=np.array([r['o']['base'][0] for r in rows]); D=sorted({r['day'] for r in rows}); odd=np.array([D.index(r['day'])%2==0 for r in rows])
    print('\n==',n,len(rows),'trades',len(D),'days | base lost',(b<=0).sum(),'mean %+.2f'%b.mean(),'sum %+.0f'%b.sum()); G={}
    for s in SET[1:]:
        k=nm(s); a=np.array([r['o'][k][0] for r in rows]); ch=a-b; G[k]=ch; lo,hi=rngs(rows,k)
        print(f"{k:8} changed {(abs(ch)>.05).sum():4} lost {(b<=0).sum()}->{(a<=0).sum()} | losers saved {((b<=0)&(a>0)).sum():3} winners lost {((b>0)&(a<=0)).sum():3} winners cut {((b>0)&(a>0)&(ch<-.05)).sum():3} grown {((b>0)&(ch>.05)).sum():3} | gain a trade {ch.mean():+.2f} ({lo:+.2f} to {hi:+.2f}) sum {ch.sum():+.0f} | on losers {ch[b<=0].sum():+.0f} winners {ch[b>0].sum():+.0f} | odd {ch[odd].mean():+.2f} even {ch[~odd].mean():+.2f}")
    for f in('N1','N2','N3','N4','N5'):
        ks=[k for k in G if k.startswith(f)]; o=max(ks,key=lambda k:G[k][odd].mean()); e=max(ks,key=lambda k:G[k][~odd].mean()); print(f,'odd picks',o,'even gives %+.2f'%G[o][~odd].mean(),'| even picks',e,'odd gives %+.2f'%G[e][odd].mean())
L=[r for r in A if r['set']=='live']; BK=[r for r in A if r['set']=='book']
print('base equals stored:',sum(abs(r['o']['base'][0]-r['stored'])<.6 for r in BK),'of',len(BK))
table('LIVE',L); table('LIVE without 8 Dec',[r for r in L if r['day']!='2026-12-08']); table('TWO YEARS',BK); table('CONTROL',[r for r in A if r['set']=='any'])
print('\nlive trades'); 
for r in L: print(r['day'][5:],r['tm'],r['c'],'rec %+.1f'%r['rec'],'| best %+.1f'%r['pk'][0],'today ladder %+.1f %s %.0fm'%(r['o']['base'][0],r['o']['base'][2],r['o']['base'][1]/60),'|',' '.join(f"{k.replace(' ','_')}:{v[0]:+.1f}" for k,v in r['o'].items() if k!='base' and abs(v[0]-r['o']['base'][0])>.05))
