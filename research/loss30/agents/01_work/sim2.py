"""sim2.py rec|hist seconds"""
import sys,os,json,time
SRC,LIM=sys.argv[1],float(sys.argv[2]); W1='D:/ApexOptions/research/loss30/agents/01_work/'; F0='D:/ApexOptions/research/shadow30/agents/01_work/'
sys.path.insert(0,W1); src=open(F0+'fam.py',encoding='utf-8').read().replace(F0,W1); src=src[:src.index("if __name__=='__main__'")]
exec(compile(src,'fam','exec')); import pandas as pd; from feat import feat,leg; from apex.engine.impulse import ImpulseWindow
OLD={j['day']:j for j in map(json.loads,open(F0+SRC+'.jsonl')) if 'c' in j}; ds=sorted(OLD); f=W1+f'out_{SRC}.jsonl'; done={json.loads(l)['day'] for l in open(f)} if os.path.exists(f) else set(); todo=[d for d in ds if d not in done]; T0=time.time()
if SRC=='hist':
    todo=todo[:90]; _t=s0.tab; import pathlib
    def tab(n):
        if n=='opt' and n not in s0._T:
            d=pd.read_parquet(os.path.join(s0.H1,'opt.parquet'),filters=[('day','>=',todo[0]),('day','<=',todo[-1])]); d['m']=d.ts.str[11:13].astype(int)*60+d.ts.str[14:16].astype(int)-555; d=d[(d.m>=0)&(d.m<NBS//60)]; s0._T[n]={k:g.drop(columns=['ts','day']) for k,g in d.groupby('day')}
        return _t(n)
    if todo: s0.tab=tab; tab('opt')
P=V['apex_edge']
def buy(s,i,d,gate,bk):
    rr='CE' if d>0 else 'PE'; sp=s.spot; ctx=dict(spot=float(sp[i]),spot_age=0.0,now_s=float(i),now_dt=s.t0+dt.timedelta(seconds=i),w0=s.exp); v=s0.vmin30(sp,i)
    if (i,rr) not in OC: OC[(i,rr)]=s0.options(s,i,rr)
    ctx['options']=OC[(i,rr)]; ctx['edge']={'v_min30':v}; o,_=paper.choose_contract(ctx,d,bk)
    if o is None or (gate and paper.buyer_edge_gate(bk,ctx,o)): return None
    k=(o['strike'],rr); e=price(s,k,i+1,True); el=float(s.P[k][min(i+1,NBS-1)])
    if not e>0 or not el>0: return None
    t,w,_=leave(dict(BR,flat=1),s,k,i+1,el,d,None,None,o['delta'] or .5,v); u=min(t+1,NBS-1); x=price(s,k,u,False)
    return [int(i),int(u),rr,k[0],round((x/e-1)*100-(.30 if s.ask is not None else .51),2),w]
def one(d):
    global OC; OC={}
    if SRC=='rec':
        s=s0.load_rec(d,False); z=np.load(os.path.join(s0.ROOT,'research','itm5dec','out',f'opt_{d}.npz'),allow_pickle=True); s.bid,s.ask={},{}
        B_,A_,K_=z['bid'],z['ask'],z['K']
        for j,k in enumerate(K_):
            for q,rr in((0,'CE'),(1,'PE')): s.bid[(float(k),rr)]=B_[:,j,q].astype(float); s.ask[(float(k),rr)]=A_[:,j,q].astype(float)
    else:
        s=s0.load_hist(d)
        if isinstance(s,str): return dict(day=d,skip=s)
        s.bid=s.ask=None
    s.last=min(END-1,345*60-1); sp=s.spot; exp=s.exp==d; r=dict(day=d,exp=exp,old={},C={},E={},EC={},CC={}); bk=paper.Book('apex_edge',P,d); g=np.random.default_rng(int(d.replace('-','')))
    for b in('apex_edge','edge_bracket_only','spot_pb45'):
        L=[]
        for t in OLD[d]['c'][b]:
            i,u,rr,K,net,w=t[:6]; k=(K,rr); p=s.P[k]; q=feat(sp,i,p,None,None) if (b=='spot_pb45' or not exp) else {}
            if q and (q['d']>0)!=(rr=='CE'): q=dict(bad=1)
            if q and 'R' in q:
                q['leg']=leg(sp,q['ext'],q['d'],i); o=[x for x in s0.options(s,i,rr) if x['strike']==K]; dl=o[0]['delta'] if o else None
                if dl: q['stop_ratio']=.1*p[i]/abs(dl)/max((1-q['f'])*q['R'],1)
            q['prem60']=float((p[i]/p[max(0,i-60)]-1)*100); q['peak']=float((np.nanmax(p[i+1:u+1])/p[i+1]-1)*100) if u>i+1 else 0
            L.append(dict(i=i,u=u,rr=rr,K=K,net=net,w=w,**{a:(round(float(v),3) if isinstance(v,(float,np.floating)) else v) for a,v in q.items()}))
        r['old'][b]=L
    if not exp:
        for b,gate in(('apex_edge',1),('edge_bracket_only',0)):
            r['C'][b]={}; r['CC'][b]=[]
            for t in r['old'][b]:
                if 'R' not in t: continue
                j=t['i']+int(g.integers(30,300)); x=buy(s,j,t['d'],gate,bk) if j<330*60 else None
                if x: r['CC'][b].append(x)
            for st in(30,60,120):
                L=[]
                for n,t in enumerate(r['old'][b]):
                    if 'R' not in t: continue
                    i,dd,e,R=t['i'],t['d'],t['ext'],t['R']; X=sp[e]; seg=(X-sp[e:i+1])*dd; low=float(seg.max()); tl=e+int(seg.argmax()); j=i; ok=False
                    while j-i<=600 and j<330*60:
                        z=(X-sp[j])*dd
                        if z>low: low=z; tl=j
                        if low>.8001*R or z<0: break
                        if j-tl>=st: ok=True; break
                        j+=1
                    x=buy(s,j,dd,gate,bk) if ok else None; L.append([n,x])
                r['C'][b][st]=L
        iw=ImpulseWindow(config.PB_WINDOW_S); sig={.5:[],.4:[],.25:[]}; seen={h:set() for h in sig}; vs=[None]*(330*60); ds_=s0.DayState(s.day,s.prior)
        for i in range(330*60):
            iw.add(i,sp[i]); ds_.add(i,sp[i],555+i//60)
            if i<600: continue
            v=iw.view(i)
            if not v['ok'] or v['rng']<60 or not v['d'] or v['pbx'] is None: continue
            dd=v['d']; X=v['hi'] if dd>0 else v['lo']; fm=(X-v['pbx'])*dd/v['rng']
            if not .8<fm<.999: continue
            f_=(X-sp[i])*dd/v['rng']
            for h in sig:
                if f_<=h and (dd,round(v['ext_t'],1)) not in seen[h]:
                    seen[h].add((dd,round(v['ext_t'],1)))
                    if not ds_.view().get('range_on'): sig[h].append((i,dd))
        for b,gate in(('apex_edge',1),('edge_bracket_only',0)):
            r['E'][b]={h:[x for x in(buy(s,i,dd,gate,bk) for i,dd in L) if x] for h,L in sig.items()}
            r['EC'][b]=[x for x in(buy(s,int(g.integers(900,19700)),dd,gate,bk) for i,dd in sig[.5] for _ in range(4)) if x]
    return r
with open(f,'a') as fh:
    n=0
    for d in todo:
        if time.time()-T0>LIM: break
        try: r=one(d)
        except Exception as x:
            import traceback; traceback.print_exc(); r=dict(day=d,skip=repr(x)[:150])
        fh.write(json.dumps(r,default=lambda o:o.item())+'\n'); fh.flush(); n+=1
print(n,'done, left',len(ds)-len(done)-n,round(time.time()-T0))
