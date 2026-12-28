"""py fam.py rec|hist seconds : resumable. out: rec.jsonl / hist.jsonl, one line a day: {cfg:[[i,o,side,K,net,reason,gate ratio,reentry flag],..]}"""
import sys,os,json,time,types,datetime as dt
W='D:/ApexOptions/research/shadow30/agents/01_work/';M='D:/ApexOptions/research/live23dec/M/';sys.path.insert(0,M);sys.dont_write_bytecode=True
SRC,LIM=sys.argv[1],float(sys.argv[2])
src=open(M+'sim.py',encoding='utf-8').read().replace('"8996"','"9710"');a=src.index('SCR = r"');b=src.index('\n',a);src=src[:a]+f'SCR = r"{W}data"'+src[b:]
m=types.ModuleType('sim');m.__file__=M+'sim.py';sys.modules['sim']=m;exec(compile(src,M+'sim.py','exec'),m.__dict__)
import idx_error;m.spot_from_fut=idx_error.anchored;s0=m
import numpy as np
from apex import config;from apex.engine import paper
END=s0.END;V=config.VARIANTS;FL=15*3600-9*3600-900   # 15:00
BR=dict(tgt=20,hs=10,mh=1800)
def own(b):
    p=V[b];x=dict(book=b)
    if p.get('prem_tgt'): x.update(tgt=p['prem_tgt'],hs=p['prem_stop'],mh=p['max_hold_s'])
    else:
        x.update(idx=1,lock=1)
        if p.get('lvl_book'): x['lvl']=1
        if p.get('prem_hard_stop'): x['hs']=p['prem_hard_stop']
        if p.get('gt_arm_pct'): x['gt']=1
    x['flat']=1 if p.get('pb_flatten') else 0
    return x
def brk(b,**k): return dict(book=b,flat=own(b)['flat'],**{**BR,**k})
C={b:own(b) for b in('apex_edge','edge_gate_only','edge_gate_trail','edge_bracket_only','edge_breakout','spot_pb45','spot_dc12_t12','spot_dc12_t12_first','spot_dual','lvl_trail')}
C['A|full|spot_pb45']=brk('spot_pb45');C['A|full60|spot_pb45']=brk('spot_pb45',mh=3600);C['A|clock30|spot_pb45']=dict(own('spot_pb45'),mh=1800)
for b in('spot_dc12_t12','spot_dc12_t12_first','spot_dual','lvl_trail'): C['B|bracket|'+b]=brk(b)
for b in('apex_edge','edge_bracket_only'):
    for k in(1,1.5,2): C[f'C|{k}|{b}']=dict(own(b),vb=k)
    for w in(15,30,60): C[f'E|{w}|{b}']=dict(own(b),again=w*60)
for g in(.25,.35,.7): C[f'D|{g}|apex_edge']=dict(own('apex_edge'),gate=g)
for b in('edge_breakout','edge_bracket_only'):
    for w in(5,10,30): C[f'F|{w}|{b}']=dict(own(b),flip=w*60)
for z in(.8,.9): C[f'G|{z}|spot_pb45']=dict(own('spot_pb45'),spent=z)
for b in('edge_gate_only','edge_gate_trail'): x=own(b);x.pop('lvl');C['H|nolevel|'+b]=x
R0=dict(rand=1,flat=1)
C['R|trail']=dict(R0,idx=1,lock=1);C['R|bracket']=dict(R0,**BR);C['R|clock30']=dict(R0,idx=1,lock=1,mh=1800);C['R|full60']=dict(R0,**{**BR,'mh':3600})
for k in(1,1.5,2): C[f'R|C{k}']=dict(R0,**BR,vb=k)
for w in(15,30,60): C[f'R|E{w}']=dict(R0,**BR,again=w*60)
for w in(5,10,30): C[f'R|F{w}']=dict(R0,**BR,flip=w*60)
if SRC=='hist': C={n:c for n,c in C.items() if 't12_first' not in n and 'lvl_trail' not in n}      # two-year run: left out for time only
def first(z): 
    z=np.flatnonzero(z);return int(z[0]) if z.size else None
def leave(c,s,k,i0,e,d,pb,lv,dl,v):
    end=(FL if c.get('flat') else 375*60-60)-0
    end=min(end,NBS-3);
    if c.get('mh'): end=min(end,i0+c['mh'])
    if end<=i0+1: return i0+1,'TIME',None
    P=s.P[k][i0+1:end+1];S=s.spot[i0+1:end+1];ev=[(len(P)-1,9,'TIME')];g=(P/e-1)*100;hs,tg=c.get('hs'),c.get('tgt')
    if c.get('vb'): q=100*abs(dl)*np.sqrt(max(v or 1,1)*15)/e;hs=float(np.clip(c['vb']*q,5,30));tg=2*hs
    def add(z,o,n):
        j=first(z)
        if j is not None: ev.append((j,o,n))
    best=(np.maximum if d>0 else np.minimum).accumulate(np.r_[s.spot[i0],S])[1:]
    if hs: add(g<=-hs,2,'STOP')
    if tg: add(g>=tg,1,'TARGET')
    if c.get('idx'):
        if pb:
            st=pb['ext_px']-d*c['spent']*pb['rng'] if c.get('spent') else pb['origin']
            add((S-st)*d<=0,0,'ORIGIN');add((S-pb['ext_px']-d*pb['rng'])*d>=0,0,'IDXTGT')
        else: add((best-S)*d>=12,0,'TRAIL')
    if c.get('lvl') and lv:
        L=np.array([x[0] for x in lv]);G=(best[:,None]-L)*d;ok=G<=5;j=ok.argmax(1);h=ok.any(1);gg=G[np.arange(len(j)),j];add(h&(gg>=-5)&((best-S)*d>=10),0,'BOOK')
    if c.get('lock'): run=np.fmax.accumulate(np.r_[e,P])[1:];add((np.fmax.accumulate(g)>=18)&(P<=run*.9),3,'LOCK')
    if c.get('gt'):
        cs=np.cumsum(np.r_[0,np.nan_to_num(g)]);n=np.arange(1,len(g)+1);a=np.maximum(0,n-31);A=(cs[n]-cs[a])/(n-a);pk=np.maximum.accumulate(A);add((pk>=20)&(A<=.8*pk),2,'GTRAIL')
    j,_,w=min(ev);return i0+1+j,w,None
NBS=s0.NB*60
def price(s,k,t,buy):
    q=(s.ask if buy else s.bid) if s.ask is not None else s.P
    x=q[k];
    for j in range(t,min(t+20,len(x))):
        if x[j]>0: return float(x[j])
    return float(s.P[k][min(t,NBS-1)])
def play(s,c,X,rnd=None):
    pb,dv,hi,lo,ca,cg,ob=X;sp=s.spot;zero=s.exp==s.day;out=[]
    if rnd is None:
        p=V[c['book']]
        if 'gate' in c: p=dict(p,gt_min=c['gate'])
        bk=paper.Book(c['book'],p,s.day);dual=p.get('entry_mode')=='pullback';ret=(not dual) or (p.get('dte0_retest') and zero);lim=330*60 if dual else s.last
    else: p={};bk=paper.Book('random_entry',V['random_entry'],s.day);ret=False;lim=330*60
    i=600;armed=None;rq=list(rnd or [])
    def buy(i,d,pbt,tag):
        rr='CE' if d>0 else 'PE';ctx=dict(spot=float(sp[i]),spot_age=0.0,now_s=float(i),now_dt=s.t0+dt.timedelta(seconds=i),w0=s.exp,day=dv[i],pb=pb[i]);v=s0.vmin30(sp,i)
        ck=(i,rr)
        if ck not in OC: OC[ck]=s0.options(s,i,rr)
        ctx['options']=OC[ck];ctx['edge']={'v_min30':v};o,msg=paper.choose_contract(ctx,d,bk)
        if o is None: return None
        ra=.5*o['gamma']*v/abs(o['theta_min']) if v and o['gamma']==o['gamma'] and o['theta_min'] else None
        if p.get('gt_min') and paper.buyer_edge_gate(bk,ctx,o): return None
        k=(o['strike'],rr);e=price(s,k,i+1,True);el=float(s.P[k][min(i+1,NBS-1)])
        if not e>0 or not el>0: return None
        lv=None
        if c.get('lvl'):
            D=s0.DayState(s.day,s.prior);w=dv[i];D.hi,D.lo,D.or_hi,D.or_lo=w['hi'],w['lo'],w['or_hi'],w['or_lo'];lv=D.ahead(float(sp[i+1]),d)
        t,w,_=leave(c,s,k,i+1,el,d,pbt,lv,o['delta'] or .5,v);u=min(t+1,NBS-1);x=price(s,k,u,False);net=round((x/e-1)*100-(.30 if s.ask is not None else .51),2)
        out.append([i,u,rr,k[0],net,w,None if ra is None else round(ra,2),tag]);seg=sp[i+1:t+1];b=float(seg.max() if d>0 else seg.min());bk.ctl['swing_last']={'d':d,'best':b}
        for q in('dir','fire_id','ep_type','pb_trade','orb_trade','trig_str','trig_unit'): bk.ctl.pop(q,None)
        return t,w,b
    while i<lim:
        x=float(sp[i]);hit=None
        if armed and i>armed[2]: armed=None
        if armed and (x-armed[1])*armed[0]>0: hit=(armed[0],None if armed[3] is None else dict(armed[3]),1);armed=None
        elif rnd is not None:
            while rq and rq[0][0]<i: rq.pop(0)
            if rq and rq[0][0]==i: hit=(rq[0][1],None,0)
            elif not armed: 
                if not rq: break
                i=rq[0][0];continue
            else: i=min(armed[4],rq[0][0]) if rq else armed[4];continue
        else:
            if ret:
                if not bk.ctl.get('rt'):
                    if not(x>hi[i] or x<lo[i]):
                        q=np.searchsorted(ob,i);j=int(ob[q]) if q<len(ob) else lim
                        i=min(j,armed[4]) if armed and armed[4]>i else max(j,i+1);continue
                    sw=bk.ctl.get('swing_last')
                    if p.get('swing',True) and sw and sw['d']==(1 if x>hi[i] else -1) and (x-sw['best'])*sw['d']<=0: i+=1;continue
            else:
                q=np.searchsorted(cg if p.get('range_gate') else ca,i);L=cg if p.get('range_gate') else ca
                if q>=len(L):
                    if not armed: break
                    i=max(i+1,armed[4]) if armed[4]>i else i+1;continue
                if L[q]>i:
                    i=int(L[q])
                    if armed and armed[4]<=i: i=armed[4]
                    continue
                v=pb[i]
                if bk.ctl.get('pb_done')==[v['d'],round(float(v['ext_t']),1)]: i+=1;continue
            ctx=dict(spot=x,spot_age=0.0,now_s=float(i),now_dt=s.t0+dt.timedelta(seconds=i),w0=s.exp,day=dv[i],pb=pb[i],spot_hi=None if hi[i]!=hi[i] else float(hi[i]),spot_lo=None if lo[i]!=lo[i] else float(lo[i]))
            fire,_=paper.evaluate_spot_breakout(bk,ctx)
            if not fire: i+=1;continue
            z=bk.ctl.get('pb_trade');hit=(bk.ctl['dir'],dict(z) if z else None,0)
        d,pbt,tag=hit
        armed=None                                    # any new trade ends the wait for a second one
        if zero and i>=s.last: break
        r=buy(i,d,pbt,tag)
        if r is None: i+=1;continue
        t,w,b=r;i=t+2
        if w=='TARGET' and c.get('again') and not tag:
            ex=pbt['ext_px'] if pbt else b;ex=max(ex,b) if d>0 else min(ex,b);z=first((sp[i:min(t+c['again'],lim-1)+1]-ex)*d>0);armed=None if z is None else (d,ex,t+c['again'],None,i+z)
        if w=='STOP' and c.get('flip') and not tag and t-out[-1][0]<=c['flip'] and i<lim:
            r=buy(i,-d,None,2)
            if r: i=r[0]+2
    return out
def day(d):
    global OC;OC={}
    if SRC=='rec':
        s=s0.load_rec(d,False);z=np.load(os.path.join(s0.ROOT,'research','itm5dec','out',f'opt_{d}.npz'),allow_pickle=True);z={k:z[k] for k in('K','bid','ask')};s.bid,s.ask={}, {}
        for j,k in enumerate(z['K']):
            for q,rr in((0,'CE'),(1,'PE')): s.bid[(float(k),rr)]=z['bid'][:,j,q].astype(float);s.ask[(float(k),rr)]=z['ask'][:,j,q].astype(float)
    else:
        s=s0.load_hist(d);
        if isinstance(s,str): return dict(day=d,skip=s)
        s.bid=s.ask=None
    s.last=min(END-1,345*60-1)
    a,b,h,l=s0.context(s);ca=[]
    for i,v in enumerate(a):
        if not v or not v['ok'] or v['rng']<60 or not v['d'] or v.get('pbx') is None or i-v['ext_t']<30: continue
        e=v['hi'] if v['d']>0 else v['lo'];g=v['d']/v['rng']
        if (e-v['pbx'])*g<=.8001 and .4999<=(e-s.spot[i])*g<=.7801: ca.append(i)
    ca=np.array(ca,int);X=(a,b,h,l,ca,np.array([i for i in ca if not b[i].get('range_on')],int),np.flatnonzero((s.spot[:END]>h[:END])|(s.spot[:END]<l[:END])));r=dict(day=d,exp=s.exp==d,c={})
    for n,c in C.items():
        if c.get('rand'):
            o=[]
            for sd in range(8 if SRC=='rec' else 2):
                g=np.random.default_rng(int(d.replace('-',''))*10+sd);n6=g.poisson(6);R=sorted((int(x),int(y)) for x,y in zip(g.integers(900,19700,n6),g.choice([-1,1],n6)))
                o+=[q+[sd] for q in play(s,c,X,R)]
            r['c'][n]=o
        else: r['c'][n]=play(s,c,X)
    return r
if __name__=='__main__':
    f=W+SRC+'.jsonl';done={json.loads(l)['day'] for l in open(f)} if os.path.exists(f) else set();t0=time.time()
    ds=sorted(x[4:14] for x in os.listdir(os.path.join(s0.ROOT,'research','itm5dec','out')) if x.startswith('opt_2')) if SRC=='rec' else [json.loads(l)['day'] for l in open(M+'out2/hist.jsonl',encoding='utf-8') if '"skip"' not in l]
    if SRC=='hist': ds=sorted(ds);np.random.default_rng(7).shuffle(ds)      # random order, so a part-run is a fair sample of the two years
    with open(f,'a') as fh:
        for d in ds:
            if d in done: continue
            if time.time()-t0>LIM: break
            try: r=day(d)
            except Exception as x:
                import traceback;traceback.print_exc();r=dict(day=d,skip=repr(x)[:150])
            fh.write(json.dumps(r)+'\n');fh.flush();done.add(d)
    print(len(done),'of',len(ds),round(time.time()-t0))
