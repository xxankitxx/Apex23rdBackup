"""spot_pb45 on two earlier years (study M's loader): its own exits, with and without an option limit. Resumable -> two.jsonl"""
import sys,types,os,json,time;LIM=float(sys.argv[1])
HERE='D:/ApexOptions/research/books25dec/agents/12_work/';M='D:/ApexOptions/research/live23dec/M/';sys.path.insert(0,M);sys.dont_write_bytecode=True
src=open(M+'sim.py',encoding='utf-8').read().replace('"8996"','"9820"').replace(r'scratchpad\M\data',r'scratchpad\a12\data');m=types.ModuleType('sim');m.__file__=M+'sim.py';sys.modules['sim']=m;exec(compile(src,M+'sim.py','exec'),m.__dict__)
import idx_error;m.spot_from_fut=idx_error.anchored;s0=m;import numpy as np
from apex import config;from apex.engine import paper
END=s0.END;f=HERE+'two.jsonl';done={json.loads(l)['day'] for l in open(f,encoding='utf-8')} if os.path.exists(f) else set()
def out(P,sp,i0,e,d,pb,L,end):
    seg=P[i0+1:end+1];ss=sp[i0+1:end+1];n=np.arange(len(seg));st=pb['origin'];tg=pb['ext_px']+d*1.0*pb['rng'];ev=[(len(seg)-1,9,'TIME')]
    z=np.flatnonzero((ss-st)*d<=0);  z.size and ev.append((min(z[0]+1,len(seg)-1),0,'ORIGIN'))
    z=np.flatnonzero((ss-tg)*d>=0);  z.size and ev.append((min(z[0]+1,len(seg)-1),0,'TARGET'))
    run=np.fmax.accumulate(np.r_[e,seg])[1:];z=np.flatnonzero((run>=e*1.18)&(seg<=run*.9)); z.size and ev.append((min(z[0]+1,len(seg)-1),1,'LOCK'))
    if L: z=np.flatnonzero(seg<=e*(1-L/100)); z.size and ev.append((min(z[0]+1,len(seg)-1),2,'LIMIT'))
    t,_,w=min(ev);return int(i0+1+t),round(100*(float(seg[t])/e-1),2),w
def day(d):
    s=s0.load_hist(d)
    if isinstance(s,str): return dict(day=d,skip=s)
    iw=s0.ImpulseWindow(config.PB_WINDOW_S);p=config.VARIANTS['spot_pb45'];bk=paper.Book('spot_pb45',p,d);sp=s.spot;tr=[];busy=-1;end=min(END-1,345*60-1)
    for i in range(330*60):
        x=float(sp[i]);iw.add(i,x)
        if i<600 or i<=busy: continue
        v=iw.view(i)
        if not v['ok'] or v['rng']<60.0: continue
        ctx=dict(spot=x,spot_age=0.0,now_s=float(i),now_dt=s.t0+s0.dt.timedelta(seconds=i),w0=s.exp,day={},pb=v,spot_hi=None,spot_lo=None)
        fire,why=paper.evaluate_spot_breakout(bk,ctx)
        if not fire: continue
        g=bk.ctl['dir'];rr='CE' if g>0 else 'PE';ctx['options']=s0.options(s,i,rr);ctx['edge']={'v_min30':s0.vmin30(sp,i)};o,msg=paper.choose_contract(ctx,g,bk)
        if o is None: continue
        k=(o['strike'],rr);e=float(s.P[k][i+1]);pb=dict(bk.ctl['pb_trade']);r={}
        for L in (0,10,15): r[str(L)]=out(s.P[k],sp,i+1,e,g,pb,L,end)
        tr.append(dict(i=i,rr=rr,K=k[0],e=round(e,2),r=r));busy=r['0'][0]
        for q in('dir','fire_id','ep_type','pb_trade','trig_str','trig_unit'): bk.ctl.pop(q,None)
    return dict(day=d,exp=s.exp==d,tr=tr)
t0=time.time();lim=LIM;ds=[json.loads(l)['day'] for l in open(M+'out2/hist.jsonl',encoding='utf-8') if '"skip"' not in l]
with open(f,'a',encoding='utf-8') as fh:
    for d in ds:
        if d in done: continue
        if time.time()-t0>lim: break
        try: r=day(d)
        except Exception as x: r=dict(day=d,skip=repr(x)[:150])
        fh.write(json.dumps(r)+'\n');done.add(d)
print(len(done),'of',len(ds),round(time.time()-t0))
