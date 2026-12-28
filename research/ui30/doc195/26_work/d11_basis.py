"""Agent 26: the 3 lakh in which the futures side moved further than the printed Nifty: is it a print that runs a moment behind (at the purchase, at the sale),
or a lasting change of the gap between the two? Normal gap = middle value 1 to 5 minutes before and after each deal. Hindsight, a split, not a rule."""
from c import *
import json,time,collections
t0=time.time(); S={x['n']:x for v in json.load(open(W+'split.json')).values() for x in v}; T=[t for t in load() if t.acct]; D={}
for n,t in enumerate(T): t.n=n; D.setdefault(t.day,[]).append(t)
F=W+'basis.json'; out=json.load(open(F)) if os.path.exists(F) else {}
for day in sorted(D):
    if day in out: continue
    if time.time()-t0>50: print('stopped before',day); break
    with np.load(f'D:/ApexOptions/research/books25dec/px/{day}.npz',allow_pickle=False) as z: K=[str(k) for k in z['keys']]; A=z['a'].astype(np.float32); base=int(z['base'])
    ix={k:i for i,k in enumerate(K)}; SP=A[ix['NIFTY|SPOT'],:,0].astype(float); L=[]; memo={}
    def gap(ex,c):
        if (ex,c) not in memo:
            i,j=ix[f'NIFTY|OPT|{ex}|{c}|CE'],ix[f'NIFTY|OPT|{ex}|{c}|PE']; m=[]
            for q in (i,j):
                b,a=A[q,:,1].astype(float),A[q,:,3].astype(float); m.append(np.where((b>0)&(a>=b)&(a<=1.06*b),(a+b)/2,np.nan))
            memo[ex,c]=np.where(SP>0,float(c)+m[0]-m[1]-SP,np.nan)
        return memo[ex,c]
    for t in D[day]:
        x=S[t.n]
        if 'C' not in x or not x.get('basis'): continue
        ex=t.r['key'].split('|')[2]; s0=max(t.i0-1,0); s1=max(t.i1-1,s0); cs=[k.split('|')[3] for k in K if k.startswith(f'NIFTY|OPT|{ex}|') and k.endswith('CE') and k[:-2]+'PE' in ix]
        cs=sorted(cs,key=lambda c:abs(float(c)-SP[s0])); g=None
        for c in cs:
            y=gap(ex,c)
            if np.isfinite(y[s0]) and np.isfinite(y[s1]): g=y; break
        if g is None: continue
        def norm(s): w=np.r_[g[max(0,s-300):max(0,s-60)],g[s+60:s+300]]; w=w[np.isfinite(w)]; return float(np.median(w)) if len(w)>30 else None
        a,b=norm(s0),norm(s1)
        if a is None or b is None: continue
        cp=x['cp']; per=x['C'][1]/x['basis']; L.append(dict(n=t.n,win=t.net>0,scr=t.scr,entry=cp*(g[s0]-a),exit=cp*(g[s1]-b),drift=cp*(b-a),per=per,all=x['C'][1]))
    out[day]=[{k:(bool(v) if isinstance(v,(bool,np.bool_)) else float(v)) for k,v in q.items()} for q in L]
json.dump(out,open(F,'w')); print(round(time.time()-t0,1),'s',len(out),'days')
if len(out)==len(D):
    X=[dict(x,day=d) for d,v in out.items() for x in v if x['scr']]
    for nm,Y in (('losers',[x for x in X if not x['win']]),('winners',[x for x in X if x['win']])):
        f=lambda k,s=1:round(sum(s*x[k]*x['per'] for x in Y)/1e5,2); r=lambda k,s=1:(days([(x['day'],s*x[k]*x['per']) for x in Y])[0]/1e5).round(2)
        print(nm,len(Y),'futures side in all',round(sum(x['all'] for x in Y)/1e5,2),'| ran ahead at the purchase',f('entry',-1),r('entry',-1),'| ran ahead at the sale',f('exit'),r('exit'),'| lasting change of the gap',f('drift'),r('drift'),'| points: purchase',round(np.mean([x['entry'] for x in Y]),2),'sale',round(np.mean([x['exit'] for x in Y]),2))
