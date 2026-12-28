"""Two years. usage: hist.py YYYY-MM YYYY-MM"""
import sys,os; lo,hi=sys.argv[1:3]; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
M='D:/ApexOptions/research/live23dec/M/'; sys.path.insert(0,M); sys.argv=['sim.py']
import types,re
src=open(M+'sim.py',encoding='utf-8').read().replace('"8996"','"9720"').replace(r'scratchpad\M\data',r'scratchpad\a02\data')
sim=types.ModuleType('sim'); sim.__file__=M+'sim.py'; sys.modules['sim']=sim; exec(compile(src,M+'sim.py','exec'),sim.__dict__)
import idx_error,json,csv,collections,numpy as np,pandas as pd,time,rules as Q
from apex.engine.daystate import DayState
from apex.engine import paper
from apex import config
sim.spot_from_fut=idx_error.anchored; END=sim.END-1; T=collections.defaultdict(list); COST=.51
for l in open(M+'out2/hist.jsonl'):
    r=json.loads(l)
    if lo<=r['day'][:7]<=hi and 'spot_orb45:path' in r: T[r['day']]=r['spot_orb45:path']
def _tab(n,_c={}):
    if n not in _c:
        a=(pd.Timestamp(lo+'-01')-pd.Timedelta(days=12)).strftime('%Y-%m-%d') if n=='spot' else lo+'-01'; b=hi+'-31'
        if n=='spot':
            con=sim.sqlite3.connect(sim.DB,uri=True); d=pd.read_sql_query("select ts,o,h,l,c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts between ? and ?",con,params=(a+' 00:00',b+' 23:59')); con.close(); d['day']=d.ts.str[:10]
        else: d=pd.read_parquet(os.path.join(sim.H1,n+'.parquet'),filters=[('day','>=',a),('day','<=',b)])
        d['m']=d.ts.str[11:13].astype(int)*60+d.ts.str[14:16].astype(int)-555; d=d[(d.m>=0)&(d.m<sim.NB)]
        if n=='opt':
            S=_tab('spot'); r=pd.DataFrame({k:(g.l.min()-220,g.h.max()+220) for k,g in S.items()}).T; r.columns=['a','b']; d=d.merge(r,left_on='day',right_index=True); d=d[(d.strike>=d.a)&(d.strike<=d.b)]
        _c[n]={k:g.drop(columns=['ts','day']) for k,g in d.groupby('day')}
    return _c[n]
sim.tab=_tab; out=[]; ok=bad=0; t0=time.time(); days=sorted(d for d in sim.tab('opt') if lo<=d[:7]<=hi)
for day in days:
    s=sim.load_hist(day)
    if isinstance(s,str): continue
    sp=s.spot; H,Lw=float(sp[:2701].max()),float(sp[:2701].min()); EDGE={1:H,-1:Lw}; STOP={1:Lw,-1:H}
    def tgt_(j,d):
        ds=DayState(s.day,s.prior); ds.hi,ds.lo=float(sp[:j].max()),float(sp[:j].min()); ds.or_hi,ds.or_lo=H,Lw
        x=float(sp[j]); return next((q for q,_ in ds.ahead(x,d) if (q-x)*d>=15),None)
    def leave(k,j,e,d,tg):
        r=[]
        for m in('path','pess'):
            t,px,w=sim.leave(s,'spot_orb45',k,j,e,d,dict(stop=STOP[d],tgt=tg),m); r+=[round(100*(px/e-1)-COST,2)]
            if m=='path': tt,ww=t,w
        return [r[0],r[1],int(tt),ww,round(e,2),int(j)]
    def allrules(k,tr,d):
        P=s.P[k]; tg=tgt_(tr+1,d); o={}; e=float(P[tr+1]); o['base']=leave(k,tr+1,e,d,tg)
        for x in(0,1,2,4):
            L=float(P[tr])*(1-x/100); n=Q.limit(P,sp,tr,L,.999 if x or 1 else 1,d,STOP[d],tg,END-60); o[f'R1_{x}']=leave(k,n,L,d,tg) if n else None
        for x in(5,10,15):
            n=Q.retest(sp,tr,EDGE[d],x,d,STOP[d],tg,END-60); o[f'R2_{x}']=leave(k,n+1,float(P[n+1]),d,tg) if n else None
        for x in(5,7.5,10):
            n=Q.cool(P,tr,x,END-60); o[f'R3_{x}']=o['base'] if n is None else leave(k,n+1,float(P[n+1]),d,tg)
        for nm,off in(('itm',-50*d),('otm',50*d)):
            k2=(k[0]+off,k[1]); o['R4_'+nm]=leave(k2,tr+1,float(s.P[k2][tr+1]),d,tg) if k2 in s.P and s.P[k2][tr+1]>5 else 'nostrike'
        o['mv']=[round(float(100*(P[min(tr+1+n,END)]/e-1)),2) for n in(30,60,120,300)]+[round(float(100*(P[tr]/P[tr-60]-1)),2)]
        return o
    for r in T.get(day,[]):
        d=1 if r['rr']=='CE' else -1; k=(float(r['K']),r['rr'])
        o=allrules(k,r['i'],d); same=abs(o['base'][0]+COST-r['ret'])<.06; ok+=same; bad+=not same
        out.append(dict(day=day,kind='book',d=d,i=r['i'],exp=s.exp==day,K=r['K'],o=o))
    for i in range(2760,19801,1200):
        d=1 if sp[i]>H else -1 if sp[i]<Lw else 0
        if not d: continue
        k=(round((sp[i]-d*55)/50)*50.,'CE' if d>0 else 'PE')
        if k in s.P and s.P[k][i]>5: out.append(dict(day=day,kind='any',d=d,i=i,exp=s.exp==day,o=allrules(k,i,d)))
    for g in(3,5,10,0):                       # R5; g=0 is my own rebuild of the book as it stands, for a like-for-like base
        i=2701; done=set(); tr=[]
        while i<330*60 and len(done)<2:
            x=sp[i:330*60]; c=np.zeros(len(x),bool)
            for d in(1,-1):
                if d not in done: c|=((x-EDGE[d])*d>(-g if g else 0))
            if not c.any(): break
            i+=int(np.argmax(c)); d=next(q for q in(1,-1) if q not in done and (sp[i]-EDGE[q])*q>(-g if g else 0)); done.add(d); rr='CE' if d>0 else 'PE'
            ctx=dict(now_dt=s.t0+sim.dt.timedelta(seconds=i),w0=s.exp,options=sim.options(s,i,rr)); o,_=paper.choose_contract(ctx,d)
            if o is None: i+=1; continue
            k=(o['strike'],rr); v=leave(k,i+1,float(s.P[k][i+1]),d,tgt_(i+1,d)); b=np.flatnonzero((sp[i:]-EDGE[d])*d>0)
            tr.append(v+[d,bool(len(b) and i+b[0]<=v[2])]); i=v[2]+1
        out.append(dict(day=day,kind=f'R5_{g}',tr=tr,exp=s.exp==day))
with open(os.path.join(HERE,f'h_{lo}_{hi}.jsonl'),'w') as f:
    for r in out: f.write(json.dumps(r,default=float)+'\n')
print(lo,hi,len(days),'days, book trades same as stored',ok,'not',bad,'secs',round(time.time()-t0),flush=True)
