"""Two years: Pullback trades of the earlier study (out2, middle order), paths rebuilt with that study's own loader. Writes hist.pkl (bid stand-in = last price)."""
import sys,types,os,json,pickle,time
M='D:/ApexOptions/research/live23dec/M/'; sys.path.insert(0,M); sys.dont_write_bytecode=True
src=open(M+'sim.py',encoding='utf-8').read().replace('"8996"','"9780"'); m=types.ModuleType('sim'); m.__file__=M+'sim.py'; sys.modules['sim']=m; exec(compile(src,M+'sim.py','exec'),m.__dict__)
import idx_error; m.spot_from_fut=idx_error.anchored; sim=m; import numpy as np
os.chdir('D:/ApexOptions/research/books25dec/agents/08_work'); f='hist.pkl'; H=pickle.load(open(f,'rb')) if os.path.exists(f) else {}
LIM=50
t0=time.time(); lim=float(sys.argv[-1]) if sys.argv[-1].isdigit() else float(LIM)
for l in open(M+'out2/hist.jsonl',encoding='utf-8'):
    r=json.loads(l); d=r['day']; tr=r.get('apex_edge:path')
    if d in H or not tr: continue
    if time.time()-t0>lim: break
    s=sim.load_hist(d)
    if isinstance(s,str): H[d]=s; continue
    L=[]
    for x in tr:
        i,j=x['i']+1,x['o']; g=1 if x['rr']=='CE' else -1; b=(s.P[(x['K'],x['rr'])][i:j+3]/x['e']-1)*100; sp=g*(s.spot[i:j+3]-s.spot[i])
        L.append(dict(k=f"{d}{i}",ret=x['ret'],why=x['why'],b=b.astype(np.float32),sp=sp.astype(np.float32),n=j-i,i=i,exp=r['exp']==d))
    H[d]=L
pickle.dump(H,open(f,'wb')); print(len(H),'days',sum(len(v) for v in H.values() if isinstance(v,list)),'trades',round(time.time()-t0),'s','DONE' if time.time()-t0<=lim else 'more')
