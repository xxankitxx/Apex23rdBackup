"""Agent 01: rules R1-R4 on the 950 Pullback trades of the two earlier years (24 Dec report 10's rebuilt seconds). Resumable, ~80 s a run."""
import sys,json,time,os,importlib.util,zlib,numpy as np; T0=time.time()
os.chdir('D:/ApexOptions/research/books25dec/agents/01_work'); sp_=importlib.util.spec_from_file_location('b10','D:/ApexOptions/research/live24dec/agents/10_work/bench.py'); b=importlib.util.module_from_spec(sp_); sp_.loader.exec_module(b)
S=[('R1',x,t) for x in(1,2,3) for t in(30,60,120)]+[('R2',x,t) for x in(1,2,3) for t in(30,60,120)]+[('R3',u,t) for u in(.5,1,2) for t in(60,120,300)]+[('R4',p,t) for p in(1,2,3) for t in(60,120,300)]+[('wait',0,t) for t in(15,30,60,120)]
def net(s,k,j,e,d): t,x,w=b.sim.leave(s,'apex_edge',k,j,e,d,None,'path'); return 100*(x/e-1)-.51
def one(s,k,i,d):
    P=s.P[k]; i0=i+1; e=float(P[i0]); r={'base':net(s,k,i0,e,d)}; c={}
    r['lo']=[100*(float(P[i0+1:i0+1+h].min())/e-1) for h in(60,120)]; r['av']=[100*(float(P[i0+h])/e-1) for h in(60,120,300)]
    for q in S:
        n,x,t=q; T=i0+t
        if n in('R1','R2'):
            L=e*(1-x/100); z=np.flatnonzero(P[i0+1:T+1]<=L)
            if len(z): j,p=i0+1+int(z[0]),L
            elif n=='R1': r[str(q)]=None; continue
            else: j,p=T,float(P[T])
        elif n=='wait': j,p=T,float(P[T])
        else:
            z=P[i0:T+1] if n=='R3' else d*s.spot[i0:T+1]; m=np.minimum.accumulate(z); g=np.flatnonzero(z>=(m*(1+x/100) if n=='R3' else m+x)); j=(i0+int(g[0]) if len(g) else T)+1; p=float(P[j])
        if (j,p) not in c: c[(j,p)]=net(s,k,j,p,d)
        r[str(q)]=round(c[(j,p)],3)
    return r
out='hist.jsonl'; done={json.loads(l)['day'] for l in open(out)} if os.path.exists(out) else set()
H=[json.loads(l) for l in open(os.path.join(b.M,'out2','hist.jsonl'))]; H=[h for h in H if not h.get('skip') and '2024-11-14'<=h['day']<'2026-10-17' and h['apex_edge:path']]; f=open(out,'a'); n=0
for h in H:
    if h['day'] in done: continue
    if time.time()-T0>80: break
    s=b.S(h['day'],h['exp']); rng=np.random.default_rng(zlib.crc32(h['day'].encode()))
    for t in h['apex_edge:path']:
        i=t['i']; d=1 if t['rr']=='CE' else -1; k=(t['K'],t['rr']); r=one(s,k,i,d); f.write(json.dumps(dict(r,day=h['day'],kind='real',chk=t['ret']))+'\n'); off=k[0]-s.spot[i]
        for j in rng.integers(900,330*60-1,3):
            j=int(j); kk=(50*round((s.spot[j]+off)/50),t['rr']); p=s.P[kk][j+1]
            if np.isfinite(p) and p>5: f.write(json.dumps(dict(one(s,kk,j,d),day=h['day'],kind='rand'))+'\n')
    n+=1
f.close(); print('did',n,'of',len(H),'done',len(done)+n,round(time.time()-T0,1))
