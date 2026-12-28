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
def chain(s,C,book,p,use):
    """entries of `book` by the live code, busy until its own sale under rules p"""
    pb,dv,hi,lo=C;bk=paper.Book(book,config.VARIANTS[book],s.day);sp=s.spot;out=[];i=600;zero=s.exp==s.day;pull=config.VARIANTS[book].get('entry_mode')=='pullback' and not(zero and config.VARIANTS[book].get('dte0_retest'))
    while i<330*60:
        x=float(sp[i])
        if pull:
            v=pb[i]
            if not v['ok'] or v['rng']<60.: i+=1;continue
        ctx=dict(spot=x,spot_age=0.,now_s=float(i),now_dt=s.t0+s0.dt.timedelta(seconds=i),w0=s.exp,day=dv[i],pb=pb[i],spot_hi=None if hi[i]!=hi[i] else float(hi[i]),spot_lo=None if lo[i]!=lo[i] else float(lo[i]))
        fire,why=paper.evaluate_spot_breakout(bk,ctx)
        if not fire: i+=1;continue
        d=bk.ctl['dir'];rr='CE' if d>0 else 'PE';ctx['options']=s0.options(s,i,rr);ctx['edge']={'v_min30':1.};o,msg=paper.choose_contract(ctx,d,bk)
        if o is None: i+=1;continue
        k=(o['strike'],rr);px=s.P[k];e=float(px[i+1]);P=dict(bk.ctl['pb_trade']) if bk.ctl.get('pb_trade') else None
        lv=ladder(dv[i]['hi'],dv[i]['lo'],dv[i]['or_hi'],dv[i]['or_lo'],s.prior,float(sp[i+1]),d);j,w=leave(sp,px,i+1,e,d,P,lv,p,flat=FL)
        t=dict(i=i,d=d,K=k[0],e=round(e,2),ret=round(100*(px[j+1]/e-1),3),w=w,o=j+1);out.append(t);use and use(t,k,px,P,lv,why)
        seg=sp[i+1:j+2];bk.ctl['swing_last']={'d':d,'best':float(seg.max() if d>0 else seg.min())}
        for q in('dir','fire_id','ep_type','pb_trade','trig_str','trig_unit'): bk.ctl.pop(q,None)
        i=j+2
    return out
def day(d):
    s=load(d,EXP[d],PREV.get(d,'2000-01-01'))
    C=s0.context(s);sp=s.spot;exp=s.exp==d;rng=np.random.default_rng(int(d.replace('-','')))
    def use(t,k,px,P,lv,why):
        i=t['i']+1;g=t['d'];x0=float(sp[i]);L0=level0(why);r={}
        f=lambda p,L:leave(sp,px,i,t['e'],g,P,L,p,flat=FL,L0=L0)
        for (b,n),(p,L) in settings(lv,x0,g,P,exp).items():
            j,w=f(p,L);r[f'{b}:{n}']=round(100*(px[j+1]/t['e']-1),3)
            if n=='A1' and w.startswith('BOOK'):
                q0=float(w.split()[-1]);z=np.flatnonzero((sp[j+2:min(j+2+1800,330*60)]-q0)*g>=5)
                if len(z):
                    u=j+2+int(z[0])+1;dv=C[1][min(u,s0.END-1)];jj,ww=leave(sp,px,u,float(px[u]),g,P,ladder(dv['hi'],dv['lo'],dv['or_hi'],dv['or_lo'],s.prior,float(sp[u]),g),p,flat=FL)
                    r[f'{b}:C']=[u-j-2,round(100*(px[jj+1]/px[u]-1),3)]
        for b,p in BASE.items(): r[b+':rand']=[round(100*(px[f(dict(p,lvl=True),moved(lv,rng,x0,g))[0]+1]/t['e']-1),3) for _ in range(8)]
        t['r']=r
    a=chain(s,C,'lvl_trail',LT,use);b=chain(s,C,'spot_pb45',RG,None);c=chain(s,C,'spot_dc12_t12',RG,None)
    return dict(day=d,exp=exp,tr=a,pb=b,bo=c)
done={json.loads(l)['day'] for l in open(F,encoding='utf-8')} if os.path.exists(F) else set()
H=[json.loads(l) for l in open(M+'out2/hist.jsonl',encoding='utf-8')];H=[h for h in H if not h.get('skip') and h['day']<'2026-10-17'];EXP={h['day']:h['exp'] for h in H};A=sorted(d for (d,) in con.execute("select day from expiries"));PREV=dict(zip(A[1:],A));E_=sorted(d for d in EXP if EXP[d]==d);O_=sorted(d for d in EXP if EXP[d]!=d);ds=[]
for n in range(max(len(E_),len(O_))): ds+=[x for x in (E_[n] if n<len(E_) else None,) if x]
O2=O_[::3]+O_[1::3]+O_[2::3];ds=[x for p in __import__('itertools').zip_longest(E_,O2) for x in p if x]; print('load',round(time.time()-T00),flush=True)
with open(F,'a',encoding='utf-8') as fh:
    for d in ds:
        if d in done: continue
        if time.time()-T00>LIM: break
        try: r=day(d)
        except Exception as x: r=dict(day=d,skip=repr(x)[:200])
        fh.write(json.dumps(r)+'\n');fh.flush();done.add(d)
print(len(done),'of',len(ds),round(time.time()-T00))
