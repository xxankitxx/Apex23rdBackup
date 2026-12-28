"""Agent 03. THE COUNTED RECORD: red just after buying, the two live books only.
DESIGN, fixed on 25 Dec before any outcome of these cells was looked at:
 trades   every closed trade of apex_edge (Pullback) and spot_orb45 (Opening range) in the dated paper ledgers, 23 Oct to 24 Dec;
          the same contract bought by both within 5 s would count once (there is none).
 paid     the book's recorded price; result = recorded sale less charges on both legs, in % of the price paid; won = above zero.
 red      what a sale at the best bid would leave after both legs' charges, at 30, 60, 120 s; the last quote at most 3 s old, trade still open.
 depth    0 to 2, 2 to 5, over 5 % of the price paid.
 left out only when depth cannot be measured: no fresh quote, or the archive's last price in the second of purchase is over 1 % away from the recorded price.
 ranges   whole days drawn with replacement, 10,000 times, 95 % (and 90 %, which is what the page prints).
 checks   (a) without trades that had a feed pause, (b) the document's screen, (c) bought at the ask and sold at the bid instead of the book's prices,
          (d) last 30 sessions (12 Nov on), (e) each book alone, (f) full quantity on the bid.
"""
from core import *
from collections import defaultdict
B=10000
def rng_(x,seed=5):
    """x: (day,value) -> 95 and 90 % range of the mean, days resampled"""
    d=defaultdict(list)
    for a,v in x: d[a].append(v)
    k=sorted(d)
    if len(k)<2: return (float('nan'),)*4+(len(k),)
    s=np.array([sum(d[i]) for i in k]);n=np.array([len(d[i]) for i in k]);r=np.random.default_rng(seed).integers(0,len(k),(B,len(k))); m=s[r].sum(1)/n[r].sum(1)
    return (*np.percentile(m,[2.5,97.5]),*np.percentile(m,[5,95]),len(k))
L=load(lambda m:m['book'] in('apex_edge','spot_orb45'))
def quotes(t):                                        # check (c): the ask at the purchase, the bid at the sale (ledger's own quotes)
    a,b=fl(t.m['entry_ask']),fl(t.m['exit_bid'])
    if not a or not b: return None
    fee=leg(a,t.q,t.day,True); net=(b-a)*t.q-fee-leg(b,t.q,t.day,False); return a,fee,net
def cell(v):
    d=-v
    return 'not red' if v>=0 else '0-2' if d<2 else '2-5' if d<5 else '>5'
def table(name,keep,basis='book',full=False,show=True):
    out={}
    if show: print('==',name)
    for h in (30,60,120):
        g=defaultdict(list)
        for t in L:
            if not keep(t): continue
            if basis=='book':
                v=at(t,h,full); v=None if v is None else 100*v/t.cost; net=100*t.net/t.cost
            else:
                z=quotes(t); k=np.where((t.t<=h)&(t.full if full else True))[0]
                if z is None or t.to-t.ti<h or not len(k) or t.t[k[-1]]<h-3: v=None
                else: a,fee,n=z; b=t.b[k[-1]]; v=100*((b-a)*t.q-fee-leg(b,t.q,t.day,False))/(a*t.q); net=100*n/(a*t.q)
            if v is None: continue
            g[cell(v)].append((t.day,net,v,t.book)); 
        g['red']=[z for c in('0-2','2-5','>5') for z in g[c]]; g['all']=g['red']+g['not red']
        for c in ('0-2','2-5','>5','red','not red','all'):
            x=g[c]
            if not x: continue
            w=[(d,100.*(n>0)) for d,n,_,_ in x]; r=rng_(w); a=rng_([(d,n) for d,n,_,_ in x]); out[h,c]=(sum(n>0 for _,n,_,_ in x),len(x),r,np.mean([n for _,n,_,_ in x]),a)
            if show: print(f'{h:3d}s {c:8s} lost {sum(n<=0 for _,n,_,_ in x):3d} won {sum(n>0 for _,n,_,_ in x):3d} of {len(x):3d}  days {r[4]:2d}  won {np.mean([v for _,v in w]):5.1f} % (95 % {r[0]:.0f}-{r[1]:.0f}; 90 % {r[2]:.0f}-{r[3]:.0f})  average result {np.mean([n for _,n,_,_ in x]):+6.2f} % ({a[0]:+.1f} to {a[1]:+.1f})  stood at {np.mean([v for _,_,v,_ in x]):+.1f} %')
    return out
ok=lambda t:abs(t.near)<=1
if __name__=='__main__':
    for b in('apex_edge','spot_orb45'):
        x=[t for t in L if t.book==b]; print(b,'trades',len(x),'lost',sum(t.net<=0 for t in x),'won',sum(t.net>0 for t in x),'days',len({t.day for t in x}),'average',round(np.mean([100*t.net/t.cost for t in x]),2),'%')
    print('left out, price does not match:',sum(not ok(t) for t in L),' closed before 30/60/120 s:',[sum(t.to-t.ti<h for t in L if ok(t)) for h in(30,60,120)],'of them won',[sum(t.to-t.ti<h and t.net>0 for t in L if ok(t)) for h in(30,60,120)])
    table('MAIN',ok)
