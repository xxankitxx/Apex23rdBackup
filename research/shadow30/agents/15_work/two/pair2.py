"""Two years: pair with the opening range trade on the premium plan (PP). Base = stored 'path' mode trades (M/trades_hist2.csv), pair walk as the account."""
import json,glob,csv,collections,numpy as np
H='D:/ApexOptions/research/'; X=[json.loads(l) for f in sorted(glob.glob(H+'shadow30/agents/15_work/two/ex_*.jsonl')) for l in open(f)]
B=[r for r in X if r['kind']=='book']; C=[r for r in X if r['kind']=='any']; c1,c0=np.polyfit([r['stored'] for r in B],[r['net'] for r in B],1); N=lambda v:c0+c1*v
print('book trades',len(B),'control buys',len(C),'days',len({r['day'] for r in X}))
for nm,S in(('BOOK',B),('CONTROL any late buy, same exits',C)):
    b=np.array([N(r['R']['base'][0]) for r in S]); p=np.array([N(r['R']['PP'][0]) for r in S]); h=len(b)//2; ds=[r['day'] for r in S]; D=sorted(set(ds)); ix={d:i for i,d in enumerate(D)}; s=np.zeros(len(D)); n=np.zeros(len(D))
    for d,x in zip(ds,p-b): s[ix[d]]+=x; n[ix[d]]+=1
    I=np.random.default_rng(4).integers(0,len(D),(4000,len(D))); q=s[I].sum(1)/n[I].sum(1); odd=np.array([ix[d]%2==0 for d in ds])
    print(nm,'as is lost',(b<=0).sum(),'of',len(b),'avg %+.2f -> plan lost %d avg %+.2f | change %+.2f (%+.2f to %+.2f) halves %+.2f %+.2f odd %+.2f even %+.2f | losers to winners %d, winners to losers %d'%(b.mean(),(p<=0).sum(),p.mean(),(p-b).mean(),*np.percentile(q,[5,95]),(p-b)[:h].mean(),(p-b)[h:].mean(),(p-b)[odd].mean(),(p-b)[~odd].mean(),((b<=0)&(p>0)).sum(),((b>0)&(p<=0)).sum()))
sec=lambda t:sum(int(a)*b for a,b in zip(t.split(':'),(3600,60,1)))
T=collections.defaultdict(list); PP=collections.defaultdict(list)
for r in B: PP[(r['day'],r['d'])].append(r)
for r in csv.DictReader(open(H+'live23dec/M/trades_hist2.csv')):
    if r['mode']=='path': T[r['day']].append(r)
def walk(plan):
    out={}; tr=[]
    for d,L in T.items():
        free=-1; v=1.; 
        for r in sorted(L,key=lambda r:(sec(r['time_in']),r['book']!='apex_edge')):
            a,b,n=sec(r['time_in']),sec(r['time_out']),float(r['net_ret'])
            if a<=free: continue
            if plan and r['book']=='spot_orb45':
                q=PP.get((d,1 if r['side']=='CE' else -1))
                if q: n=N(q[0]['R']['PP'][0]); b=a+q[0]['R']['PP'][1]
            free=b; v*=1+n/100; tr.append(n)
        out[d]=(v-1)*100
    return out,np.array(tr)
a,ta=walk(False); b,tb=walk(True); D=sorted(a); z=np.array([b[d]-a[d] for d in D]); av=np.array([a[d] for d in D]); bv=np.array([b[d] for d in D])
I=np.random.default_rng(1).integers(0,len(D),(4000,len(D)))
print('PAIR days',len(D),'trades',len(ta),'lost',(ta<=0).sum(),'->',len(tb),'lost',(tb<=0).sum(),'| day %+.2f -> %+.2f | change %+.2f (%+.2f to %+.2f) halves %+.2f %+.2f odd %+.2f even %+.2f without best day %+.2f | losing days %d -> %d | Rs on 1 lakh a day %+.0f'%(av.mean(),bv.mean(),z.mean(),*np.percentile(z[I].mean(1),[5,95]),z[:len(z)//2].mean(),z[len(z)//2:].mean(),z[::2].mean(),z[1::2].mean(),(z.sum()-z.max())/(len(z)-1),(av<0).sum(),(bv<0).sum(),z.sum()*1000))
