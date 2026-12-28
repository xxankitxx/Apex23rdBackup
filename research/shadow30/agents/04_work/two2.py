"""Two earlier years (loader of live23dec/M, index tied to its own minute bars). Resumable -> two.jsonl. py two.py SECONDS"""
import sys,types,os,json,time;LIM=float(sys.argv[1]);T00=time.time()
M='D:/ApexOptions/research/live23dec/M/';HERE='D:/ApexOptions/research/shadow30/agents/04_work/';sys.dont_write_bytecode=True
sys.path[:0]=[M,HERE,'D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']
src=open(M+'sim.py',encoding='utf-8').read().replace('"8996"','"9740"').replace(r'C:\Users\Ankit Madhogaria\AppData\Local\Temp\claude\s\656832260553\scratchpad\M\data',r'D:\ApexOptions\research\shadow30\agents\04_work\apexdata')
m=types.ModuleType('sim');m.__file__=M+'sim.py';sys.modules['sim']=m;exec(compile(src,M+'sim.py','exec'),m.__dict__)
import idx_error;m.spot_from_fut=idx_error.anchored;s0=m
from sets import *; from apex import config; from apex.engine import paper
F=HERE+'two.jsonl';FL=345*60
import importlib.util,sqlite3
_s=importlib.util.spec_from_file_location('b10','D:/ApexOptions/research/live24dec/agents/10_work/bench.py');b10=importlib.util.module_from_spec(_s);_s.loader.exec_module(b10);con=b10.con
def load(d,exp,prev):
    q=b10.S(d,exp);sp=q.spot;lo,hi=np.nanmin(sp)-450,np.nanmax(sp)+450;g={}
    for k,r,ts,*v in con.execute("select strike,right,ts,o,h,l,c from bars where kind='opt' and expiry=? and interval='1minute' and ts between ? and ?",(exp,d+" 09:15",d+" 15:30")):
        if lo<=k<=hi:
            m_=int(ts[11:13])*60+int(ts[14:16])-555
            if 0<=m_<375: g.setdefault((float(k),'CE' if r=='call' else 'PE'),np.full((4,375),np.nan))[:,m_]=v
    bars={}
    for k,a in g.items():
        if np.isfinite(a[3]).sum()<200: continue
        c=s0.ff(a[3]);gap=~np.isfinite(a[0])
        for z in range(3): a[z,gap]=c[gap]
        a[3]=c;bars[k]=a
    P=con.execute("select max(h),min(l) from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts between ? and ?",(prev+" 09:15",prev+" 15:29:59")).fetchone()
    c=con.execute("select c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts between ? and ? order by ts desc limit 1",(prev+" 09:15",prev+" 15:29:59")).fetchone()
    return s0.finish(s0.Sess(),d,exp,sp,bars,None,dict(day=prev,hi=P[0],lo=P[1],close=c[0]) if P[0] else {})
def day(d):
    s=load(d,EXP[d],PREV.get(d,'2000-01-01'));pb,dv,_,_=s0.context(s);sp=s.spot;rng=np.random.default_rng(int(d.replace('-',''))+5);out=[]
    for t in TR[d]:
        i=t['i'];g=t['d'];k=(t['K'],'CE' if g>0 else 'PE');px=s.P[k];u=i+1;x0=float(sp[u]);e=float(px[u]);v=pb[i];P=None
        if s.exp!=d:
            hi,lo=v['hi'],v['lo'];P=dict(origin=lo if g>0 else hi,ext_px=hi if g>0 else lo,rng=v['rng'])
        lv=ladder(dv[i]['hi'],dv[i]['lo'],dv[i]['or_hi'],dv[i]['or_lo'],s.prior,x0,g);f=lambda p,L:round(100*(px[leave(sp,px,u,e,g,P,L,p,flat=FL)[0]+1]/e-1),3);o={}
        for b,p in BASE.items():
            q=dict(p,lvl=True);o[b]=dict(none=f(p,lv),A2=f(q,real(lv)),m2=[f(q,moved(real(lv),rng,x0,g)) for _ in range(40)],m1=[f(q,moved(lv,rng,x0,g)) for _ in range(12)])
        out.append(dict(old=[t['r']['RG:none'],t['r']['RG:A2'],t['r']['LT:none'],t['r']['LT:A2']],**o))
    return dict(day=d,exp=s.exp==d,tr=out)
F=HERE+'two2.jsonl';TR={r['day']:r['tr'] for r in map(json.loads,open(HERE+'two.jsonl',encoding='utf-8')) if 'skip' not in r}
done={json.loads(l)['day'] for l in open(F,encoding='utf-8')} if os.path.exists(F) else set()
H=[json.loads(l) for l in open(M+'out2/hist.jsonl',encoding='utf-8')];H=[h for h in H if not h.get('skip') and h['day']<'2026-10-17'];EXP={h['day']:h['exp'] for h in H};A=sorted(d for (d,) in con.execute("select day from expiries"));PREV=dict(zip(A[1:],A));E_=sorted(d for d in EXP if EXP[d]==d);O_=sorted(d for d in EXP if EXP[d]!=d);ds=[]
for n in range(max(len(E_),len(O_))): ds+=[x for x in (E_[n] if n<len(E_) else None,) if x]
O2=O_[::3]+O_[1::3]+O_[2::3];ds=[x for x in [x for p in __import__('itertools').zip_longest(E_,O2) for x in p if x] if x in TR]; print('load',round(time.time()-T00),flush=True)
with open(F,'a',encoding='utf-8') as fh:
    for d in ds:
        if d in done: continue
        if time.time()-T00>LIM: break
        try: r=day(d)
        except Exception as x: r=dict(day=d,skip=repr(x)[:200])
        fh.write(json.dumps(r)+'\n');fh.flush();done.add(d)
print(len(done),'of',len(ds),round(time.time()-T00))
