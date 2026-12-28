import sys,json,time,os,importlib.util,zlib,numpy as np; T0=time.time()
sp_=importlib.util.spec_from_file_location('b10','D:/ApexOptions/research/live24dec/agents/10_work/bench.py'); b=importlib.util.module_from_spec(sp_); sp_.loader.exec_module(b)
from math import log,sqrt; from scipy.special import ndtr
W='D:/ApexOptions/research/books25dec/agents/06_work/hist.jsonl'
def dl(p,F,K,T,cp):
    lo,hi=.01,3.
    for _ in range(30):
        m=(lo+hi)/2; v=m*sqrt(T); a=log(F/K)/v+v/2; x=cp*(F*ndtr(cp*a)-K*ndtr(cp*(a-v))); lo,hi=(m,hi) if x<p else (lo,m)
    return abs(ndtr(cp*a)) if .011<lo<2.9 else None
def leave(s,k,i0,d):
    P=s.P[k]; e=float(P[i0])
    if not e>5: return None
    t,x,w=b.sim.leave(s,'apex_edge',k,i0,e,d,None,'path'); return round(100*(x/e-1)-.51,3)
def one(s,k,i,d):
    r={}; T=max((22500-i),60)/3.15576e7 if s.exp==s.day else None
    F=s.spot[i]
    if T: c=s.P[(50*round(F/50),'CE')][i]; p=s.P[(50*round(F/50),'PE')][i]; F=50*round(F/50)+c-p if np.isfinite(c-p) else F
    for q in(-2,-1,0,1,2):
        kk=(k[0]-50*d*q,k[1]); 
        try: r[q]=leave(s,kk,i+1,d)
        except Exception: r[q]=None
        if T and r[q] is not None: r[f'd{q}']=dl(float(s.P[kk][i]),F,kk[0],T,d)
    return r
done={json.loads(l)['day'] for l in open(W)} if os.path.exists(W) else set()
H=[json.loads(l) for l in open(os.path.join(b.M,'out2','hist.jsonl'))]; H=[h for h in H if not h.get('skip') and '2024-11-14'<=h['day']<'2026-10-17' and h['apex_edge:path']]; f=open(W,'a'); n=0
for h in H:
    if h['day'] in done: continue
    if time.time()-T0>85: break
    s=b.S(h['day'],h['exp']); rng=np.random.default_rng(zlib.crc32(h['day'].encode()))
    for t in h['apex_edge:path']:
        i=t['i']; d=1 if t['rr']=='CE' else -1; k=(t['K'],t['rr']); f.write(json.dumps(dict(one(s,k,i,d),day=h['day'],exp=h['exp']==h['day'],kind='real',chk=t['ret']-.51))+'\n'); off=k[0]-s.spot[i]
        for j in rng.integers(900,330*60-1,3 if h['exp']!=h['day'] else 8):
            j=int(j); kk=(50*round((s.spot[j]+off)/50),t['rr']); f.write(json.dumps(dict(one(s,kk,j,d),day=h['day'],exp=h['exp']==h['day'],kind='rand'))+'\n')
    n+=1
f.close(); print('did',n,'done',len(done)+n,'of',len(H),round(time.time()-T0))
