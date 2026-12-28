"""Do the LIVE call's readings, as recorded live, separate winners from losers? Writes results.md / results.json here."""
import pickle,collections,json,sys,bisect
import numpy as np
D='D:/ApexOptions/research/live23dec/L/'
sys.path.insert(0,'D:/ApexOptions')
from apex.engine.agree import is_voice
T=pickle.load(open(D+'slim.pkl','rb')); FC,PB=pickle.load(open(D+'fc.pkl','rb'))
PAIR=('apex_edge','spot_orb45'); rng=np.random.default_rng(23)
T=[t for t in T if t['t_in'] and t['ret_pct'] is not None and t['entry'] and is_voice(t['book'])]
for t in T:
    a,b=t['entry_ask'],t['exit_bid']
    ok=a and b and a>0 and b>0 and abs(a/t['entry']-1)<.05
    t['ret']=100*(b/a-1) if ok else t['ret_pct']         # bought at the ask, sold at the bid; charges (about 0.4) not in
    t['d']=1 if t['rr']=='CE' else -1
byday=collections.defaultdict(lambda:collections.defaultdict(list))
for t in T: byday[t['day']][t['book']].append(t)
for d in byday:
    for b in byday[d]: byday[d][b].sort(key=lambda t:t['t_in'])
def view(tr,w,excl,sold):
    """the side a book showed strictly before the entry second: holding, or (sold) entered within 10 minutes"""
    for t in reversed(tr):
        if t['t_in']>w: continue
        if t['t_out'] is None or t['t_out']>w: return t['rr']
        if sold and w-t['t_in']<=600: return t['rr']
        return None
    return None
prior=collections.defaultdict(lambda:[0,0]); rate={}
for day in sorted(byday):
    for b,tr in byday[day].items():
        n,w=prior[b]; rate[(day,b)]=100*w/n if n>=10 else None
    for b,tr in byday[day].items():
        prior[b][0]+=len(tr); prior[b][1]+=sum(x['ret']>0 for x in tr)
memo={}
def books(t,lag):
    k=(t['day'],t['book'],t['rr'],round(t['t_in']),lag)
    if k in memo: return memo[k]
    a=o=0
    for b,tr in byday[t['day']].items():
        if b in (t['book'],t['src']): continue
        v=view(tr,t['t_in']-lag,None,lag==0)
        if v==t['rr']:a+=1
        elif v:o+=1
    memo[k]=(a,o); return a,o
for s in FC.values(): s.sort(key=lambda r:r[0])
PBK={(x[0],x[1],x[2],x[3],round(x[4]/5)):x for x in PB}
sgn=lambda v,l:0 if v is None else 1 if v>=l else -1 if v<=-l else 0
def readings(t):
    r={}; w=t['w']
    r['winchance (rebuilt: book win share on earlier days)']=rate[(t['day'],t['book'])]
    c=t['chips']
    if c and len(c)==3 and t['conv_v'] and t['conv_v'].startswith('first_passage') and c[1][1] is not None and c[2][1] is not None:
        r['reach (target first minus stop first)']=float(c[1][1])-float(c[2][1])
    s=FC.get((t['day'],float(t['strike']),t['rr']))
    if s:
        i=bisect.bisect_right([x[0] for x in s],t['t_in'])-1
        if i>=0 and t['t_in']-s[i][0]<=60: r['forecast (up minus down, 5 min)']=100*(s[i][1]-s[i][2])
    if t['day']>='2026-11-09' and w.get('fmv300') is not None and t['fut_in']:
        bn=w.get('bn300'); bn=None if bn is None else bn/100*t['fut_in']
        r['conditions COUSIN (4 of its 5 inputs)']=sgn(w['fmv300'],10)+sgn(bn,5)+sgn(w.get('breadth_net'),.5)+sgn(w.get('vwap_ext'),5)
    if w.get('vwap_ext') is not None:
        o=w.get('or45_pos'); x=0 if o is None else (1 if o>1 else -1 if o<0 else 0)*t['d']
        r['side-now COUSIN (2 of its 4 inputs)']=x+sgn(w['vwap_ext'],10)
    a,o=books(t,0); r['books agree (screen rule, share)']=(a-o)/(a+o) if a+o else None
    r['books agree (screen rule, count)']=a-o
    a,o=books(t,5); r['books already holding 5 s before (count)']=a-o
    r['opposite-side books already holding']=o
    if w.get('held_same') is not None: r['books held, as journalled at the trigger (count)']=w['held_same']-w['held_other']
    return r
for t in T: t['r']=readings(t)
names=list(dict.fromkeys(k for t in T for k in t['r']))
def distinct(ts):
    """one row per (day, contract, entry minute): the books are near-copies of each other"""
    g=collections.defaultdict(list)
    for t in ts: g[(t['day'],t['key'],int(t['t_in']//60))].append(t)
    out=[]
    for (d,k,m),v in g.items():
        r={}
        for n in names:
            x=[z['r'][n] for z in v if z['r'].get(n) is not None]
            if x:r[n]=float(np.mean(x))
        out.append(dict(day=d,ret=float(np.mean([z['ret'] for z in v])),r=r))
    return out
def stat(lab,win,ret,W):
    o=[]
    for g in (0,2):
        m=W*(lab==g); n=m.sum()
        o.append((float((m*win).sum()/n),float((m*ret).sum()/n)) if n else (np.nan,np.nan))
    return o[1][0]-o[0][0],o[1][1]-o[0][1]
res=[]
def run(ts,name,grp,B=2000):
    ts=[t for t in ts if t['r'].get(name) is not None]
    if len(ts)<20: print(grp,name,len(ts),'too few'); return
    x=np.array([t['r'][name] for t in ts],float); ret=np.array([t['ret'] for t in ts]); win=(ret>0)*100.
    q1,q2=np.quantile(x,[1/3,2/3])
    lab=np.where(x<=q1,0,np.where(x>q2,2,1))
    if (lab==2).sum()<.1*len(x): lab=np.where(x<q1,0,np.where(x>=q2,2,1))
    days=np.array([t['day'] for t in ts]); u=sorted(set(days)); idx={d:i for i,d in enumerate(u)}; di=np.array([idx[d] for d in days])
    one=np.ones(len(x)); base=stat(lab,win,ret,one)
    bs=[]
    for _ in range(B):
        bs.append(stat(lab,win,ret,np.bincount(rng.integers(0,len(u),len(u)),minlength=len(u))[di].astype(float)))
    bs=np.array(bs); 
    def ci(j):
        z=bs[:,j]; z=z[np.isfinite(z)]
        return np.quantile(z,.05),np.quantile(z,.95),min(1.,2*max(1/len(z),min((z<=0).mean(),(z>=0).mean())))
    h=len(u)//2; half=[stat(lab,win,ret,(di<h).astype(float)),stat(lab,win,ret,(di>=h).astype(float))]
    cells=[(int((lab==g).sum()),float(win[lab==g].mean()) if (lab==g).any() else None,float(ret[lab==g].mean()) if (lab==g).any() else None,
            (float(x[lab==g].min()),float(x[lab==g].max())) if (lab==g).any() else None) for g in (0,1,2)]
    res.append(dict(grp=grp,name=name,days=len(u),first=u[0],n=len(ts),cells=cells,dwin=base[0],dret=base[1],cw=ci(0),cr=ci(1),half=half))
pair=[t for t in T if t['book'] in PAIR]; live=[t for t in T if t['day']>='2026-11-09']
for n in names: run(pair,n,'pair')
allu=distinct(T)
for n in names: run(allu,n,'all books, distinct entries')
json.dump(res,open(D+'results.json','w'),indent=1)
m=len(res)*2
P=sorted([(r['cw'][2],r,'win') for r in res]+[(r['cr'][2],r,'avg') for r in res],key=lambda z:z[0])
adj=0
for i,(p,r,k) in enumerate(P): adj=max(adj,min(1,p*(m-i))); r['holm_'+k]=adj
with open(D+'results.md','w',encoding='utf-8') as f:
    f.write(f'{m} comparisons; corrected chance = Holm over all of them\n\n')
    for r in res:
        c=r['cells']; s=lambda z:'none' if z[1] is None else f'{z[0]} trades, {z[1]:.0f} % won, avg {z[2]:+.1f} % [{z[3][0]:.2f}..{z[3][1]:.2f}]'
        f.write(f"## {r['grp']}: {r['name']} — {r['days']} days from {r['first']}, {r['n']} trades\nLOW {s(c[0])}\nMID {s(c[1])}\nHIGH {s(c[2])}\n"
          f"high-low win {r['dwin']:+.1f} pts (90% {r['cw'][0]:+.1f}..{r['cw'][1]:+.1f}, p {r['cw'][2]:.3f}, corrected {r['holm_win']:.2f}); "
          f"avg {r['dret']:+.1f} (90% {r['cr'][0]:+.1f}..{r['cr'][1]:+.1f}, p {r['cr'][2]:.3f}, corrected {r['holm_avg']:.2f})\n"
          f"halves win {r['half'][0][0]:+.1f} / {r['half'][1][0]:+.1f}; avg {r['half'][0][1]:+.1f} / {r['half'][1][1]:+.1f}\n\n")
print(open(D+'results.md',encoding='utf-8').read())
