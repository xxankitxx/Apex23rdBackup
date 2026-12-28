"""Part A and C(3). See PLAN.md."""
import pickle,glob,collections,bisect,sys,json
import numpy as np
sys.stdout.reconfigure(encoding='utf-8')
R='D:/ApexOptions/';W=R+'research/live24dec/agents/02_work/';sys.path.insert(0,R)
from apex.engine.agree import is_voice
rng=np.random.default_rng(24)
MID=1798083899.99-(9*3600+14*60+59);GAPS=[(MID+45208,MID+46233),(MID+53286,MID+53431)]
T=[]
for f in sorted(glob.glob(W+'d_*.pkl')): T+=pickle.load(open(f,'rb'))
T=[t for t in T if t['t_in'] and t['ret_pct'] is not None and t['entry'] and t['rr'] in('CE','PE')]
T=[t for t in T if all((t['t_out'] or t['t_in'])<a or t['t_in']>b for a,b in GAPS)]
for t in T:
    a,b=t['entry_ask'],t['exit_bid'];t['ret']=(100*(b/a-1) if a and b and a>0 and b>0 and abs(a/t['entry']-1)<.05 else t['ret_pct'])-.4
FC=pickle.load(open(R+'research/live23dec/L/fc.pkl','rb'))[0];FC=collections.defaultdict(list,FC)
for l in open(R+'data/paper/forecasts_2026-12-24.jsonl',encoding='utf-8'):
    d=json.loads(l);q=d.get('forecast') or {};p=q.get('pT') or {}
    if '300' in p: x=d['instrument'].split('|');FC[('2026-12-24',float(x[-2]),x[-1])].append((d['issued_t'],p['300'],q['pA']['300']))
FC={k:sorted((r[0],r[1],r[2]) for r in v) for k,v in FC.items()};FT={k:[r[0] for r in v] for k,v in FC.items()}
V=[t for t in T if is_voice(t['book'])]
by=collections.defaultdict(lambda:collections.defaultdict(list))
for t in V: by[t['day']][t['book']].append(t)
for d in by.values():
    for v in d.values(): v.sort(key=lambda t:t['t_in'])
prior=collections.defaultdict(lambda:[0,0]);rate={}
for d in sorted(by):
    for b in set(by[d]): n,w=prior[b];rate[d,b]=2*w/n-1 if n>=10 else None
    for b,v in by[d].items(): prior[b][0]+=len(v);prior[b][1]+=sum(x['ret']>0 for x in v)
memo={}
def books(day,book,src,rr,at):
    k=(day,book,src,rr,round(at))
    if k in memo:return memo[k]
    a=o=0
    for b,v in by[day].items():
        if b in(book,src):continue
        i=bisect.bisect_right([x['t_in'] for x in v],at)-1
        if i<0: continue
        t=v[i]
        if t['t_out'] is None or t['t_out']>at or at-t['t_in']<=600:
            if t['rr']==rr:a+=1
            else:o+=1
    memo[k]=(a-o)/(a+o) if a+o else None
    return memo[k]
def fore(day,k,rr,at):
    z=(day,float(k),rr);
    if z not in FT:return None
    i=bisect.bisect_right(FT[z],at)-1
    return max(-1,min(1,(FC[z][i][1]-FC[z][i][2])/.25)) if i>=0 and at-FT[z][i]<=60 else None
sg=lambda v,l:0 if v is None else 1 if v>=l else -1 if v<=-l else 0
def stand(t):
    w=t['w'];c=s=None
    if t['day']>='2026-11-09' and w.get('fmv300') is not None and t['fut_in']:
        bn=w.get('bn300');bn=None if bn is None else bn/100*t['fut_in']
        c=(sg(w['fmv300'],10)+sg(bn,5)+sg(w.get('breadth_net'),.5)+sg(w.get('vwap_ext'),5))/4
    if w.get('vwap_ext') is not None:
        o=w.get('or45_pos');s=((0 if o is None else 1 if o>1 else -1 if o<0 else 0)*(1 if t['rr']=='CE' else -1)+sg(w['vwap_ext'],10))/2
    return c,s
N=['winchance','reach','forecast','conditions*','sidenow*','books','total*','reach (own median)','winchance (own median)']
def rd(t):
    v={};book=t['src'] if t['book'].startswith('conductor') and t['src'] else t['book']
    v['winchance']=rate.get((t['day'],book));c=t['chips']
    if c and len(c)==3 and str(t['conv_v']).startswith('first_passage') and c[1][1] is not None and c[2][1] is not None: v['reach']=(float(c[1][1])-float(c[2][1]))/50
    v['forecast']=fore(t['day'],t['strike'],t['rr'],t['t_in']);v['conditions*'],v['sidenow*']=stand(t)
    v['books']=books(t['day'],t['book'],t['src'],t['rr'],t['t_in'])
    x=[v[k] for k in('forecast','conditions*','sidenow*','books') if v.get(k) is not None]
    if len(x)>=3:v['total*']=float(np.mean(x))
    return v
def group(ts):
    g=collections.defaultdict(list)
    for t in ts:g[t['day'],int(t['t_in']//60),t['rr']].append(t)
    o=[]
    for (d,m,s),v in g.items():
        r=[rd(t) for t in v];o.append((d,float(np.mean([t['ret'] for t in v])),[np.mean(z) if (z:=[x[k] for x in r if x.get(k) is not None]) else np.nan for k in N[:7]]))
    return o
def run(lab,ts,B=4000):
    o=group(ts);D=sorted({x[0] for x in o});di=np.array([D.index(x[0]) for x in o]);ret=np.array([x[1] for x in o]);X=np.array([x[2] for x in o],float)
    print(f'\n#### {lab}: {len(ts)} book trades, {len(o)} distinct (day, minute, side), {len(D)} days, {int((ret<=0).sum())} lost, avg {ret.mean():+.2f}')
    cols=[X[:,k] for k in range(7)]+[X[:,1]-np.nanmedian(X[:,1]),X[:,0]-np.nanmedian(X[:,0])]
    draws=np.array([np.bincount(rng.integers(0,len(D),len(D)),minlength=len(D)) for _ in range(B)],float)
    res=[];h=len(D)//2
    for k,x in enumerate(cols):
        th=.2 if N[k]=='total*' else 1e-9;a=x>=th;b=x<=-th
        def S(m,y):return np.bincount(di[m],weights=y[m],minlength=len(D))
        w=(ret>0)*100.;one=np.ones(len(ret));cell=lambda m:f'{m.sum():5d}: {int((ret[m]<=0).sum()):4d} lost {int((ret[m]>0).sum()):4d} won {100*(ret[m]>0).mean() if m.any() else 0:3.0f}% avg {ret[m].mean() if m.any() else 0:+5.2f}'
        line=f'{N[k]:22s} FOR {cell(a)} | AGAINST {cell(b)} | SILENT {cell(~a&~b)}'
        if a.sum()<8 or b.sum()<8: print(line,'| too few on one side');continue
        na,nb=S(a,one),S(b,one);q=[]
        for y in(w,ret):
            ya,yb=S(a,y),S(b,y);f=lambda c:(c@ya)/(c@na)-(c@yb)/(c@nb)
            with np.errstate(all='ignore'): z=f(draws);full=f(np.ones(len(D)));u=np.arange(len(D))<h;h1,h2=f(u*1.),f(~u*1.)
            q.append((full,z,h1,h2))
        res.append((line,q))
    if not res:return
    Z=np.array([(np.abs(z-full)/np.nanstd(z)) for _,q in res for full,z,_,_ in q]);mx=np.nanmax(Z,0)
    for line,q in res:
        s=''
        for nm,(full,z,h1,h2) in zip(('win','avg'),q):
            t=abs(full)/np.nanstd(z);s+=f' | {nm} {full:+.1f} (90% {np.nanquantile(z,.05):+.1f}..{np.nanquantile(z,.95):+.1f}) alone {np.nanmean(np.abs(z-full)/np.nanstd(z)>=t):.3f} corrected {(mx>=t).mean():.2f} halves {h1:+.1f}/{h2:+.1f}'
        print(line+s)
run('main account (conductor)',[t for t in T if t['book']=='conductor'])
run('pair, own trades',[t for t in V if t['book'] in('apex_edge','spot_orb45')])
run('all books',V)
# C(3)
mk=collections.defaultdict(list)
for t in V:
    c,s=stand(t);mk[t['day']].append((t['t_in'],t['rr'],c,s))
for v in mk.values():v.sort(key=lambda r:r[0])
MK={d:[r[0] for r in v] for d,v in mk.items()}
def at(t,when):
    i=bisect.bisect_right(MK[t['day']],when)-1;x=[]
    if i>=0 and when-MK[t['day']][i]<=60:
        r=mk[t['day']][i];q=1 if r[1]==t['rr'] else -1;x+=[q*z for z in r[2:] if z is not None]
    for z in(fore(t['day'],t['strike'],t['rr'],when),books(t['day'],t['book'],t['src'],t['rr'],when)):
        if z is not None:x.append(z)
    return float(np.mean(x)) if len(x)>=3 else None
def hold(lab,ts):
    P=collections.defaultdict(list)
    for t in ts:
        prev=at(t,t['t_in']+.5);done={0:False,20:False}
        for m in t['wh']:
            if m.get('gain_pct') is None or not m.get('hold_s') or not t['t_out']:continue
            w=t['t_in']+m['hold_s'];x=at(t,w)
            if x is None:continue
            rest=100*((1+(t['ret']+.4)/100)/(1+m['gain_pct']/100)-1)
            for lv in(0,20):
                if done[lv]:continue
                hit=prev is not None and (x<0<=prev if lv==0 else x<=-.2<prev);done[lv]=hit
                P[lv,m['mark'],hit].append((t['day'],int(w//60),t['rr'],rest,t['ret'],m['gain_pct']))
            prev=x
    for lv in(0,20):
        A=collections.defaultdict(list);tot=0
        for (l,mark,hit),v in P.items():
            if l!=lv or not hit:continue
            u=P.get((lv,mark,False),[])
            if not u:continue
            base=np.mean([z[3] for z in u]);bl=np.mean([z[4]<=0 for z in u]);bg=np.mean([z[5] for z in u])
            for z in v:A[z[:3]].append((z[3],z[3]-base,z[4],bl,z[5],bg));tot+=1
        if not A:print(lab,lv,'none');continue
        q=np.array([np.mean(v,0) for v in A.values()]);d=[k[0] for k in A];D=sorted(set(d));di=np.array([D.index(z) for z in d]);n=np.bincount(di,minlength=len(D));y=np.bincount(di,weights=q[:,1],minlength=len(D))
        c=np.array([np.bincount(rng.integers(0,len(D),len(D)),minlength=len(D)) for _ in range(4000)]);b=(c@y)/(c@n);f=q[:,1].mean()
        print(f'C3 {lab} alarm {"below 0" if lv==0 else "-20 (AWAY)"}: {tot} book cases, {len(q)} distinct, {len(D)} days; ended as loss {100*np.mean(q[:,2]<=0):.0f}% v {100*q[:,3].mean():.0f}% at same age without; gain at alarm {q[:,4].mean():+.1f} v {q[:,5].mean():+.1f}; result from alarm to exit {q[:,0].mean():+.2f} %, v same age {f:+.2f} (90% {np.quantile(b,.05):+.2f}..{np.quantile(b,.95):+.2f}) p {np.mean(np.abs(b-f)>=abs(f)):.3f}; rest negative {int((q[:,0]<0).sum())}, positive {int((q[:,0]>0).sum())}')
print();hold('main account',[t for t in T if t['book']=='conductor']);hold('pair',[t for t in V if t['book'] in('apex_edge','spot_orb45')]);hold('all books',V)
