import numpy as np,pickle,re
W='D:/ApexOptions/research/live24dec/agents/13_work/'; O=pickle.load(open(W+'bench.pkl','rb')); T,_=pickle.load(open(W+'t.pkl','rb')); rng=np.random.default_rng(3); C=.51
print('tape price against journal entry, median gap %.2f %%, 95th pct %.2f %%'%tuple(np.percentile([abs(o['tape']/o['e']-1)*100 for o in O],[50,95])))
def cmp(n,v,real,j):
    x=np.array([real(o) for o in v],float); ok=np.isfinite(x)&np.array([np.isfinite(o['R'][:,j]).any() for o in v]); v=[o for o,k in zip(v,ok) if k]; x=x[ok]
    if len(x)<3: print(n,'too few',len(x)); return
    P=[o['R'][:,j][np.isfinite(o['R'][:,j])] for o in v]; dr=np.mean([rng.choice(p,4000) for p in P],0); a=np.concatenate(P)
    lr=np.mean([(p-C<0).mean() for p in P])
    print(f"{n:46s} n {len(x):3d} days {len(set(o['day'] for o in v)):2d} | real lost {(x-C<0).mean()*100:3.0f}% mean net {x.mean()-C:+.2f} | random lost {lr*100:3.0f}% mean net {dr.mean()-C:+.2f} (95% {np.percentile(dr,2.5)-C:+.2f} to {np.percentile(dr,97.5)-C:+.2f}) | random at or above real {(dr>=x.mean()).mean():.3f}")
A=O; E=[o for o in O if o['exp']]; N=[o for o in O if not o['exp']]
for nm,v in (('all',A),('expiry',E),('other days',N)):
    print('\n--',nm); cmp('real sale vs random entry, same hold',v,lambda o:o['ret'],0)
    for i,m in enumerate((5,10,15,30)): cmp(f'fixed {m} min hold, no exits',v,lambda o,i=i:o['fix'][i],1+i)
    cmp("copy of the Leader's exits on both",v,lambda o:o['bk'],5)
print('\ncopy check: real entries, copied exits mean gross %+.2f; ts records'%np.nanmean([o['bk'] for o in O]))
ts={(t['day'],t['tin']):t['ret'] for t in T['ts_c20_9y']}; pr=[(o['bk'],ts[o['day'],o['tin']]) for o in O if (o['day'],o['tin']) in ts]; p=np.array(pr); print('matched',len(p),'copy %+.2f recorded %+.2f corr %.2f, same winner/loser %d'%(p[:,0].mean(),p[:,1].mean(),np.corrcoef(p.T)[0,1],((p[:,0]>C)==(p[:,1]>C)).sum()))
days=sorted({o['day'] for o in O}); mid=days[len(days)//2]
def S(n,x): 
    x=np.array(x,float)-C; print(f"  {n:30s} n {len(x):3d} lost {(x<0).sum():3d} ({100*(x<0).mean() if len(x) else 0:.0f}%) mean {x.mean() if len(x) else 0:+.2f} sum {x.sum():+.1f}")
def idea(n,v,keep,ret=lambda o:o['ret'],base=lambda o:o['ret'],j=0):
    print('\n##',n); 
    for h,q in (('all',v),('first half',[o for o in v if o['day']<mid]),('second half',[o for o in v if o['day']>=mid]),('expiry',[o for o in v if o['exp']]),('other',[o for o in v if not o['exp']])):
        if not q: continue
        print(' ',h); S('as it is',[base(o) for o in q]); k=[o for o in q if keep(o)]; S('kept',[ret(o) for o in k]); S('refused (their real result)',[base(o) for o in q if not keep(o)])
    k=[o for o in v if keep(o)]; cmp('kept vs random entries',k,ret,j)
    x=np.array([base(o) for o in v]); kk=np.array([keep(o) for o in v]); 
    if ret(v[0]) is not None and j==0: q=[rng.permutation(x)[:kk.sum()].mean() for _ in range(4000)]; print('  refusing the same number at random does as well: %.2f'%np.mean(np.array(q)>=x[kk].mean()))
def vv(o): return int(re.search(r'v=([+-]\d+)',o['w']).group(1))*(1 if o['side']=='CE' else -1)
idea('1 FADED MOVE, normal days',N,lambda o:vv(o)>=20)
idea('2 WAIT ONE MINUTE',O,lambda o:o['hold']>60 and np.isfinite(o['late']) and o['c60']>0,ret=lambda o:o['late'],j=6)
idea('3 LATE IN THE DAY MOVE',O,lambda o:o['dayMv']<.5)
# what -10 % does, from the record itself (lowest the option price reached)
print('\n-10 % sale, from the journal low (sold at -10.5):')
for b in T:
    for nm,q in (('all',T[b]),('expiry',[t for t in T[b] if t['exp']]),('other',[t for t in T[b] if not t['exp']])):
        h=[t for t in q if t['low']<=-10]; l=[t for t in h if t['ret']<C]; w=[t for t in h if t['ret']>=C]; ns=sum(t['ret'] for t in q); 
        print(b,nm,'trades',len(q),'touched -10:',len(h),'| losers',len(l),'better %+.1f'%sum(-10.5-t['ret'] for t in l),'| winners cut',len(w),'cost %+.1f'%sum(-10.5-t['ret'] for t in w),'| net %+.1f'%sum(-10.5-t['ret'] for t in h),'sum before %+.1f'%ns)
        if nm=='all': print('   winners cut:',[(t['day'],t['tin'],round(t['low'],1),round(t['ret'],1)) for t in w])
