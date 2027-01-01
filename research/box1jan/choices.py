import pickle, numpy as np
T={k:pickle.load(open(f"D:/ApexOptions/research/box1jan/{k}.pkl","rb")) for k in("older","recent")}
T["since 24 Dec"]=[x for x in T["recent"] if x[0]>="2026-12-24"]; T["9 Nov-23 Dec"]=[x for x in T.pop("recent") if x[0]<"2026-12-24"]
def walk(q,books,maxloss=99,maxn=99,pbstop=99,ok=lambda t:1):
    free=-1;L=n=pl=0;r=[]
    for t in q:
        if t['b'] not in books or t['i']<=free or L>=maxloss or n>=maxn or not ok(t): continue
        if t['b']=='apex_edge' and pl>=pbstop: continue
        r.append(t['ret']); n+=1; free=t['o']
        if t['ret']<=0: L+=1; pl+=t['b']=='apex_edge'
    return r
P=('apex_edge','spot_orb45')
V={'live today: both books':dict(books=P),'Opening range alone':dict(books=P[1:]),'Pullback alone':dict(books=P[:1]),
'both, stop after 1 loss':dict(books=P,maxloss=1),'both, stop after 2 losses':dict(books=P,maxloss=2),'both, stop after 3 losses':dict(books=P,maxloss=3),'both, Pullback rests after its 1st loss':dict(books=P,pbstop=1),'both, Pullback rests after its 2nd loss':dict(books=P,pbstop=2),
'first trade of the day only':dict(books=P,maxn=1),'first two trades only':dict(books=P,maxn=2)}
for k,v in T.items():
    print(f"\n{k}: {len(v)} sessions")
    for n,a in V.items():
        D=[walk(q,**a) for d,x,q in v]; al=np.array([r for z in D for r in z]); dr=np.array([100*(np.prod([1+r/100 for r in z])-1) for z in D])
        g=np.random.default_rng(1); b=[g.choice(dr,len(dr)).mean() for _ in range(2000)]
        print(f"{n:40} trades {len(al):4} lost {(al<=0).sum():4} ({100*(al<=0).mean():2.0f}%) | days lost {(dr<0).sum():3} won {(dr>0).sum():3} none {sum(not z for z in D):3} | a trade {al.mean():+5.2f} | day avg {dr.mean():+5.2f} ({np.percentile(b,2.5):+.1f} to {np.percentile(b,97.5):+.1f}) worst {dr.min():+.0f}")
