import sys,os,json,time,types; T0=time.time(); sys.dont_write_bytecode=True
from core import *
import importlib.util
_s=importlib.util.spec_from_file_location('b10','D:/ApexOptions/research/live24dec/agents/10_work/bench.py'); b10=importlib.util.module_from_spec(_s); _s.loader.exec_module(b10); con=b10.con
H='D:/ApexOptions/research/loss30/agents/04_work/two.jsonl'; done={json.loads(l)['day'] for l in open(H)} if os.path.exists(H) else set()
J=[json.loads(l) for l in open('D:/ApexOptions/research/shadow30/agents/04_work/two.jsonl')]; J=[j for j in J if not j.get('skip')]
days=sorted(d for (d,) in con.execute("select day from expiries")); PREV=dict(zip(days[1:],days)); EXP={}
HH=[json.loads(l) for l in open('D:/ApexOptions/research/live23dec/M/out2/hist.jsonl')]; EXP={h['day']:h['exp'] for h in HH if h.get('exp')}
def prior(p):
    if not p: return {}
    a=con.execute("select max(h),min(l) from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts between ? and ?",(p+" 09:15",p+" 15:29:59")).fetchone()
    c=con.execute("select c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts between ? and ? order by ts desc limit 1",(p+" 09:15",p+" 15:29:59")).fetchone()
    return dict(hi=a[0],lo=a[1],close=c[0]) if a[0] else {}
fh=open(H,'a'); n=0; agree=[]
for j in J:
    d0=j['day']
    if d0 in done: continue
    if time.time()-T0>205: break
    out=dict(day=d0,tr=[])
    try:
        s=b10.S(d0,EXP[d0]); sp=s.spot; pr=prior(PREV.get(d0)); zero=j['exp']
        for t in j['tr']:
            i=t['i']; d=t['d']; k=(t['K'],'CE' if d>0 else 'PE'); q=(t['K'],'PE' if d>0 else 'CE'); px=s.P[k]
            try: opp=s.P[q]; opp=opp if np.isfinite(opp).sum()>1000 else None
            except Exception: opp=None
            pb=None; L0=None
            if not zero:
                w=sp[max(0,i-2700):i+1]; hi,lo=float(np.nanmax(w)),float(np.nanmin(w)); pb=dict(d=d,origin=lo if d>0 else hi,ext_px=hi if d>0 else lo,rng=hi-lo)
            else:
                # the broken 12-min level: last first-crossing within 5 minutes before the buy
                r=pd.Series(sp[:i+1]).shift(1).rolling(720,min_periods=715); hh=(r.max() if d>0 else r.min()).to_numpy(); z=np.flatnonzero((sp[max(0,i-305):i]-hh[max(0,i-305):i])*d>0)
                if len(z):
                    for a in z:
                        c=hh[max(0,i-305)+a]
                        if -3<=(sp[i]-c)*d<=2.01: L0=float(c); break
            o=sp[:min(i+1,2700)]; lv=ladder(float(np.nanmax(sp[:i+1])),float(np.nanmin(sp[:i+1])),float(np.nanmax(o)),float(np.nanmin(o)),pr,float(sp[i+1]),d)
            e=float(px[i+1]); f=facts(sp,px,opp,e,i+1,d,zero,pb['ext_px'] if pb else None,0)
            v=variants(sp,px,i+1,e,d,pb,lv,zero,L0,f,lambda a,b:100*(px[b+1]/px[a]-1)-.51,345*60)
            out['tr'].append(dict(i=i+1,d=d,zero=zero,L0=L0,f={a:(None if b!=b else round(float(b),3)) for a,b in f.items()},v=v)); agree.append((v['LT:base'][0]+.51,t['ret']))
    except Exception as x: out['skip']=repr(x)[:150]
    fh.write(json.dumps(out)+'\n'); n+=1
fh.close(); a=np.array(agree); print(n,'days, total',len(done)+n,'of',len(J)); print('same result as last night within 0.3 %:',np.mean(np.abs(a[:,0]-a[:,1])<.3) if len(a) else '', a.mean(0) if len(a) else '')
