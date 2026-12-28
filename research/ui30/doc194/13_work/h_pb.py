"""Pullback, two years: A and C with random buys as control. Resumable; arg seconds"""
import time; T0=time.time(); from core import *; import importlib.util,os,sys; sys.path.insert(0,R+'loss30/agents/01_work'); from feat import feat
s_=importlib.util.spec_from_file_location('b10',R+'live24dec/agents/10_work/bench.py'); b=importlib.util.module_from_spec(s_); s_.loader.exec_module(b); LIM=float(sys.argv[1])
W=R+'ui30/doc194/13_work/'; f=W+'hp.jsonl'; done={json.loads(l)['day'] for l in open(f)} if os.path.exists(f) else set()
Hs=[json.loads(l) for l in open(os.path.join(b.M,'out2','hist.jsonl'))]; Hs=[h for h in Hs if not h.get('skip') and '2024-11-14'<=h['day']<'2026-10-17' and h['apex_edge:path'] and h['exp']!=h['day']]; o=open(f,'a'); n=0
for h in Hs:
    if h['day'] in done: continue
    if time.time()-T0>LIM: break
    s=b.S(h['day'],h['exp']); S=np.asarray(s.spot,float); rng=np.random.default_rng(zlib.crc32(h['day'].encode())); L=[]
    def go(i,d,K,org,kind,m):
        q=np.asarray(s.P[(K,'CE' if d>0 else 'PE')],float); w=np.asarray(s.P[(K,'PE' if d>0 else 'CE')],float)
        if not(np.isfinite(q[i+1]) and q[i+1]>5): return 0
        q=(q,q,q); r=play(q,S,i+1,d,'pb',{},.51)
        if r is None: return 0
        r=dict(kind=kind,day=h['day'],n=m,d=d,i=i,**r)
        for P in(3,5,8):
            t=sign_a(q,(w,w,w),S,i,d,P,org); z=play(q,S,t+1,d,'pb',{},.51,False) if t else None; r[f'A{P}']=z['base'] if z else None; r[f'dp{P}']=float(q[0][t+1]/q[0][i+1]-1)*100 if z else None
        L.append(r); return 1
    for m,t in enumerate(h['apex_edge:path']):
        i=t['i']; d=1 if t['rr']=='CE' else -1; x=feat(S,i); go(i,d,t['K'],float(S[x['org']]) if x['d']==d else None,'real',m); off=t['K']-S[i]
        for j in rng.integers(900,LAST,3): j=int(j); go(j,d,50.*round((S[j]+off)/50),None,'rand',m)
    o.write(json.dumps(dict(day=h['day'],L=L),default=lambda v:v.item())+'\n'); n+=1
o.close(); print('did',n,'of',len(Hs),'done',len(done)+n,round(time.time()-T0),flush=True)
