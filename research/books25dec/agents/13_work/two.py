"""usage two.py hist|rec|deg seconds. Changes C1 C2 C3 C5 on study M's own trades (middle order). Resumable. deg = taped days, trades and paths from rebuilt seconds; drt = same deg trades, true seconds"""
import sys,types,os,json,time;MODE=sys.argv[1];LIM=float(sys.argv[2])
HERE='D:/ApexOptions/research/books25dec/agents/13_work/';M='D:/ApexOptions/research/live23dec/M/';sys.path.insert(0,M);sys.dont_write_bytecode=True
src=open(M+'sim.py',encoding='utf-8').read().replace('"8996"','"9830"').replace(r'scratchpad\M\data',r'scratchpad\a13\data');m=types.ModuleType('sim');m.__file__=M+'sim.py';sys.modules['sim']=m;exec(compile(src,M+'sim.py','exec'),m.__dict__)
import idx_error;m.spot_from_fut=idx_error.anchored;s0=m;import numpy as np
END=s0.END;f=HERE+f'two_{MODE}.jsonl';done={json.loads(l)['day'] for l in open(f,encoding='utf-8')} if os.path.exists(f) else set()
def first(q): q=np.flatnonzero(q); return int(q[0]) if len(q) else 10**9
def orb_pos(s,i,d):
    sp=s.spot; ds=s0.DayState(s.day,s.prior)
    for q in range(i+1): ds.add(q,float(sp[q]),555+q//60)
    x1=float(sp[i+1]); t=next((a for a,_ in ds.ahead(x1,d) if (a-x1)*d>=s0.config.VARIANTS['spot_orb45']['orb_gap']),None)
    lo,hi=float(sp[:2701].min()),float(sp[:2701].max()); return dict(stop=lo if d>0 else hi,tgt=t)
def after(s,book,t):
    k=(t['K'],t['rr']);P=s.P[k];i,j,e=t['i']+1,t['o'],t['e'];o={};lim=END-1
    r=lambda q:100*(float(P[min(q,lim)])/e-1)
    if book=='apex_edge' and t['why']=='TIME' and j-i>=1799:
        end=min(i+3600,lim);p=(P[j:end+1]/e-1)*100;a,b=first(p>=20),first(p<=-10); o['C1']=20. if a<b else -10. if b<a else r(end)
    if t['why']=='STOP':
        end=min(j+300,lim);p=(P[j+1:end+1]/e-1)*100
        if len(p): a,b=first(p>=-5),first(p<=-15); o['C2']=-5. if a<b else -15. if b<a else r(end)
        if book=='spot_orb45':
            d=1 if t['rr']=='CE' else -1;L=s0.leave;ps=orb_pos(s,t['i'],d)
            # same exits as study M, the premium stop moved from -10 to -20 %
            tt,px,w=L20(s,book,k,i,e,d,ps,'path'); o['C5']=100*(px/e-1); o['C5why']=w
    if book=='apex_edge' and t['why']=='TARGET':
        end=min(j+1800,lim);p=(P[j:end+1]/e-1)*100;p[0]=20.;pk=np.maximum.accumulate(p);a=first(p<=pk-5);o['C3']=r(min(j+a+1,end)) if a<10**9 else r(end)
    P2=P[:lim+1];o['f']=[None if j+h>lim else round(100*(float(P[j+h])/t['x']-1),2) for h in(300,600,1800)]
    sg=np.array([100*(P2[h:]/P2[:-h]-1).mean() for h in(300,600,1800)]);o['c']=[round(float(v),3) for v in sg]
    return o

def trail(s,i,d,K):
    """buy second i+1, 12-point index trail, sale one second after; then C4. returns (sale second, result, result with C4, second of the C4 sale)"""
    sp=s.spot;k=(float(K),'CE' if d>0 else 'PE');P=s.P.get(k)
    if P is None or not P[i+1]>5: return None
    e=float(P[i+1]);ss=sp[i+1:END]*d;bst=np.maximum.accumulate(ss);a=first(bst-ss>=12)
    if a>=10**9: return None
    j=i+1+a+1
    if j+302>=END: return None
    q=P[j:j+301];t=min(first(q<=q[0]*.9),300);n=j+t+1
    return j,round(100*(float(P[j])/e-1),3),round(100*(float(P[n])/e-1),3),n
def c4(s):
    import pandas as pd
    sp=s.spot[:END];hi=pd.Series(sp).shift(1).rolling(720).max().to_numpy();lo=pd.Series(sp).shift(1).rolling(720).min().to_numpy();out={'br':[],'coin':[]};i=720
    while i<330*60:
        d=1 if sp[i]>hi[i] else -1 if sp[i]<lo[i] else 0
        r=trail(s,i,d,round(sp[i]/50)*50) if d else None
        if r is None: i+=1; continue
        out['br'].append((i,d)+r);i=r[0]+1
    for i in range(900,330*60,900):
        for d in(1,-1):
            r=trail(s,i,d,round(sp[i]/50)*50)
            if r: out['coin'].append((i,d)+r)
    return out
import inspect;ns=dict(s0.__dict__);code=inspect.getsource(s0.leave) if 0 else src[src.index('def leave('):src.index('def play(')];exec(code.replace('def leave','def L20').replace('stop, tgt = e * .9','stop, tgt = e * .8'),ns);L20=ns['L20']
assert 'e * .8' in code.replace('stop, tgt = e * .9','stop, tgt = e * .8')
F={'hist':'hist','rec':'rec','deg':'deg','drt':'deg'}[MODE]; rows=[json.loads(l) for p in ('out2','out') if os.path.exists(M+f'{p}/{F}.jsonl') for l in open(M+f'{p}/{F}.jsonl',encoding='utf-8')]
seen=set();t0=time.time();n=0
with open(f,'a',encoding='utf-8') as fh:
    for r in rows:
        d=r['day']
        if d in seen or 'skip' in r: continue
        seen.add(d)
        if d in done: continue
        if time.time()-t0>LIM: n+=1; continue
        try:
            s=s0.load_hist(d) if MODE=='hist' else s0.load_rec(d,MODE=='deg')
            out=[]
            if isinstance(s,str): raise ValueError(s)
            for bk in('apex_edge','spot_orb45'):
                for t in r[bk+':path']: out.append(dict(t,book=bk,exp0=r['exp']==d,**after(s,bk,t)))
            row=dict(day=d,tr=out,**c4(s))
        except Exception as x: row=dict(day=d,skip=repr(x)[:200])
        fh.write(json.dumps(row)+'\n')
print(MODE,'left',n,round(time.time()-t0))
