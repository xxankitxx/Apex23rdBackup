import json,glob,numpy as np,collections
rng=np.random.default_rng(4); H=[json.loads(l) for f in sorted(glob.glob('h_*.jsonl')) for l in open(f)]; LV=json.load(open('live.json'))
G={'R1':['R1_0','R1_1','R1_2','R1_4'],'R2':['R2_5','R2_10','R2_15'],'R3':['R3_5','R3_7.5','R3_10'],'R4':['R4_itm','R4_otm']}
def val(r,k,m): v=r['o'][k]; return None if v=='nostrike' else (0. if v is None else v[m])
def cmp(R,k,m=0):
    d=collections.defaultdict(list); f=[]; wm=lm=0; ws=ls=0
    for r in R:
        v=val(r,k,m); b=r['o']['base'][m]
        if v is None: continue
        d[r['day']].append((v-b,v,b)); 
        if r['o'][k] is None: wm+=b>0; lm+=b<=0; ws+=b*(b>0); ls+=b*(b<=0)
        else: f.append(v)
    a=np.array([x for q in d.values() for x in q]); s=np.array([sum(x[0] for x in q) for q in d.values()]); n=np.array([len(q) for q in d.values()])
    i=rng.integers(0,len(s),(4000,len(s))); q=np.percentile(s[i].sum(1)/n[i].sum(1),[.5,99.5])
    return dict(n=len(a),chg=a[:,0].mean(),lo=q[0],hi=q[1],per=a[:,1].mean(),base=a[:,2].mean(),fill=len(f),ftrade=np.mean(f),lost=sum(x<=0 for x in f),blost=int((a[:,2]<=0).sum()),wm=wm,ws=ws,lm=lm,ls=ls)
def show(k,z): print(f"  {k:7} n {z['n']:4} base {z['base']:+.2f} (lost {z['blost']}) rule per signal {z['per']:+.2f} | change {z['chg']:+.2f} ({z['lo']:+.2f} to {z['hi']:+.2f}) | bought {z['fill']} at {z['ftrade']:+.2f}, lost {z['lost']} | winners missed {z['wm']} ({z['ws']:+.0f}) losers avoided {z['lm']} ({z['ls']:+.0f})")
book=[r for r in H if r['kind']=='book']; ctl=[r for r in H if r['kind']=='any']; live=[r for r in LV if r['kind']=='book']
D=sorted({r['day'] for r in book}); mid=D[len(D)//2]; A=[r for r in book if r['day']<mid]; Z=[r for r in book if r['day']>=mid]
print('two years',len(book),'signals',len(D),'days; control',len(ctl))
mv=np.array([r['o']['mv'] for r in book]); cv=np.array([r['o']['mv'] for r in ctl]); print('move after the buy 30/60/120/300 s, rise in 60 s before: book',mv.mean(0).round(2),'median',np.median(mv,0).round(2),'control',cv.mean(0).round(2))
i=rng.integers(0,len(mv),(4000,len(mv))); print(' 95% ranges',[tuple(np.percentile(mv[i][:,:,c].mean(1),[2.5,97.5]).round(2)) for c in range(4)])
for n,R in(('TWO YEARS path',book),('TWO YEARS first half',A),('second half',Z),('LIVE ALL',live),('LIVE without 8 Dec +92',[r for r in live if not(r['day']=='2026-12-08')])):
    print(n); [show(k,cmp(R,k)) for g in G.values() for k in g]
print('TWO YEARS pessimistic'); [show(k,cmp(book,k,1)) for g in G.values() for k in g]
print('CONTROL'); [show(k,cmp(ctl,k)) for g in G.values() for k in g]
print('by jump size before'); 
for a,b in((-99,2),(2,5),(5,7.5),(7.5,99)):
    q=[r for r in book if a<=r['o']['mv'][4]<b]; print(a,b,len(q),'base',np.mean([r['o']['base'][0] for r in q]).round(2),'pess',np.mean([r['o']['base'][1] for r in q]).round(2),'lost',sum(r['o']['base'][0]<=0 for r in q),'after 60/120/300',np.mean([r['o']['mv'][1:4] for r in q],0).round(2))
print('odd/even choice')
for S,R in(('two years',book),('live',live)):
    ds=sorted({r['day'] for r in R}); o=set(ds[::2])
    for g,ks in G.items():
        for nm,tr,te in(('odd>even',[r for r in R if r['day'] in o],[r for r in R if r['day'] not in o]),('even>odd',[r for r in R if r['day'] not in o],[r for r in R if r['day'] in o])):
            k=max(ks,key=lambda k:cmp(tr,k)['chg']); z=cmp(te,k); print(S,g,nm,'chose',k,'train %+.2f test %+.2f (%+.2f to %+.2f)'%(cmp(tr,k)['chg'],z['chg'],z['lo'],z['hi']))
print('R5 buy before the break')
for nm,R in(('two years',H),('live',LV)):
    B={r['day']:r['tr'] for r in R if r['kind']=='R5_0'}
    for g in(0,3,5,10):
        T={r['day']:[x for x in r['tr'] if x[0]!='nostrike'] for r in R if r['kind']==f'R5_{g}'}; ns=sum(x[0]=='nostrike' for r in R if r['kind']==f'R5_{g}' for x in r['tr'])
        x=[v for q in T.values() for v in q]; day=np.array([sum(v[0] for v in T[d])-sum(v[0] for v in B[d] if v[0]!='nostrike') for d in B]); i=rng.integers(0,len(day),(4000,len(day))); q=np.percentile(day[i].mean(1),[.5,99.5])
        br=[v[0] for v in x if v[-1]]; nb=[v[0] for v in x if not v[-1]]
        print(nm,'gap',g,'trades',len(x),'no strike',ns,'mean %+.2f'%np.mean([v[0] for v in x]),'pess %+.2f'%np.mean([v[1] for v in x]) if nm=='two years' else '','lost',sum(v[0]<=0 for v in x),'| broke while held',len(br),'%+.2f'%np.mean(br) if br else '','never broke',len(nb),'%+.2f'%np.mean(nb) if nb else '','| change per day %+.2f (%+.2f to %+.2f)'%(day.mean(),*q))
