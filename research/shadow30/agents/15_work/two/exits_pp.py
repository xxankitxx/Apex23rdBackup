"""B and A5. Seconds rebuilt exactly as live23dec/M/sim2.py; own exit loop checked against the stored trades first. usage: exits.py YYYY-MM YYYY-MM"""
import sys,os; lo,hi=sys.argv[1:3]
sys.path.insert(0,'D:/ApexOptions/research/live23dec/M'); sys.argv=['sim.py']
import idx_error,sim,json,csv,collections,numpy as np
from apex.engine.daystate import DayState
import tempfile
sim.spot_from_fut=idx_error.anchored; END=sim.END
T=collections.defaultdict(list)
for r in csv.DictReader(open('D:/ApexOptions/research/live23dec/M/trades_hist2.csv')):
    if r['mode']=='path' and r['book']=='spot_orb45' and lo<=r['day'][:7]<=hi: T[r['day']].append(r)
def play(s,k,i,d,rule):
    """buy at second i. returns second, price, reason. path order: earliest second; same second in M's order"""
    P=s.P[k];sp=s.spot;e=float(P[i]);end=END-1;a=i+1;seg=P[a:end+1];ss=sp[a:end+1]
    H=sp[:2701].max();Lw=sp[:2701].min();stop=Lw if d>0 else H;edge=H if d>0 else Lw
    if rule=='PP':          # premium plan only: +20 %, -10 %, 30 minutes; the 15:00 flatten is `end`
        first=lambda c:(a+int(np.argmax(c))) if c.any() else None
        op=lambda t:float(P[t//60*60]) if t//60>i//60 else None
        ev=[]; t=first(seg<=e*.9)
        if t is not None: ev.append((t,1,min(e*.9,op(t)) if op(t) is not None else e*.9,'STOP'))
        t=first(seg>=e*1.2)
        if t is not None: ev.append((t,2,e*1.2,'TGT'))
        if i+1800<end: ev.append((i+1800,3,float(P[i+1800]),'30MIN'))
        t,_,px,w=min(ev) if ev else (end,9,float(P[end]),'TIME'); return t,px,w,e
    ds=DayState(s.day,s.prior);ds.hi,ds.lo=float(sp[:i].max()),float(sp[:i].min());ds.or_hi,ds.or_lo=float(H),float(Lw)
    tgt=next((q for q,_ in ds.ahead(float(sp[i]),d) if (q-sp[i])*d>=15),None)
    first=lambda c:(a+int(np.argmax(c))) if c.any() else None
    nx=lambda t:float(P[min(t+1,sim.NB*60-1)]); op=lambda t:float(P[t//60*60]) if t//60>i//60 else None
    ev=[]
    t=first((ss-stop)*d<=0); t is not None and ev.append((t,0,nx(t),'RANGE'))
    if tgt is not None and rule!='E2':
        t=first((ss-tgt)*d>=0); t is not None and ev.append((t,0,nx(t),'BOOK'))
    t=first(seg<=e*.9)
    if t is not None: ev.append((t,2,min(e*.9,op(t)) if op(t) is not None else e*.9,'STOP'))
    run=np.maximum.accumulate(np.r_[e,seg])[1:]; t=first((run>=e*1.18)&(seg<=run*.9))
    if t is not None: ev.append((t,3,float(run[t-a]*.9),'LOCK'))
    if rule=='E1':
        for m in range(i//60+1,end//60):
            q=m*60+59
            if (sp[q]-edge)*d<0: ev.append((q,4,nx(q),'E1')); break
    if rule=='E3' and i+3600<end: ev.append((i+3600,4,nx(i+3600),'E3'))
    if rule=='E4':
        t=first((run>=e*1.10)&(seg<=e*1.03)); t is not None and ev.append((t,4,min(nx(t),e*1.03),'E4'))
    t,_,px,w=min(ev) if ev else (end,9,float(P[end]),'TIME')
    return t,px,w,e
import pandas as pd,time
def _tab(n,_c={}):
    if n not in _c:
        a=(pd.Timestamp(lo+'-01')-pd.Timedelta(days=12)).strftime('%Y-%m-%d') if n=='spot' else lo+'-01'; b=hi+'-31'
        if n=='spot':
            con=sim.sqlite3.connect(sim.DB,uri=True); d=pd.read_sql_query("select ts,o,h,l,c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts between ? and ?",con,params=(a+' 00:00',b+' 23:59')); con.close(); d['day']=d.ts.str[:10]
        else: d=pd.read_parquet(os.path.join(sim.H1,n+'.parquet'),filters=[('day','>=',a),('day','<=',b)])
        d['m']=d.ts.str[11:13].astype(int)*60+d.ts.str[14:16].astype(int)-555; d=d[(d.m>=0)&(d.m<sim.NB)]
        if n=='opt':
            S=_tab('spot'); r=pd.DataFrame({k:(g.l.min()-170,g.h.max()+170) for k,g in S.items()}).T; r.columns=['a','b']; d=d.merge(r,left_on='day',right_index=True); d=d[(d.strike>=d.a)&(d.strike<=d.b)]
            tr={(q['day'],float(q['strike'])) for v in T.values() for q in v}
        _c[n]={k:g.drop(columns=['ts','day']) for k,g in d.groupby('day')}
    return _c[n]
sim.tab=_tab; t00=time.time()
RULES=('base','PP'); out=[];ok=bad=0
days=sorted(d for d in sim.tab('opt') if lo<=d[:7]<=hi)
print('loaded',round(time.time()-t00,1),len(days),flush=True)
for day in days:
    s=sim.load_hist(day)
    if isinstance(s,str): continue
    sp=s.spot; o=float(sp[0])
    for r in T[day]:
        h,m,x=map(int,r['time_in'].split(':')); i=h*3600+m*60+x-33300; d=1 if r['side']=='CE' else -1; k=(float(r['strike']),r['side'])
        best=None
        for j in(i,i+1,i-1):      # stored time is the trigger or fill second
            if k in s.P and abs(float(s.P[k][j])-float(r['entry']))<.02: best=j;break
        if best is None: bad+=1; continue
        R={}
        for q in RULES:
            t,px,w,e=play(s,k,best,d,q); R[q]=(round(100*(px/e-1),2),t-best,w)
        same=abs(R['base'][0]-float(r['rule_ret']))<.05; ok+=same; bad+=not same
        out.append(dict(day=day,kind='book',d=d,i=best,g=100*(sp[best]/o-1)*d,off=(sp[best]-k[0])*d,R=R,stored=float(r['rule_ret']),net=float(r['net_ret']),why=r['reason'],exp=s.exp==day))
    H,Lw=sp[:2701].max(),sp[:2701].min()
    for i in range(2760,19801,1200):
        d=1 if sp[i]>H else -1 if sp[i]<Lw else 0
        if not d: continue
        k=(round((sp[i]-d*OFF)/50)*50. if (OFF:=55) else 0,'CE' if d>0 else 'PE')
        if k not in s.P or not s.P[k][i]>5: continue
        R={q:(round(100*(v[1]/v[3]-1),2),v[0]-i,v[2]) for q in RULES for v in [play(s,k,i,d,q)]}
        out.append(dict(day=day,kind='any',d=d,i=i,g=100*(sp[i]/o-1)*d,off=(sp[i]-k[0])*d,R=R,exp=s.exp==day))
with open(os.path.join(HERE:='D:/ApexOptions/research/shadow30/agents/15_work/two',f'ex_{lo}_{hi}.jsonl'),'w') as f:
    for r in out: f.write(json.dumps(r,default=float)+'\n')
B=[r for r in out if r['kind']=='book']
print('secs',round(time.time()-t00),lo,hi,'book trades',len(B),'same as stored',ok,'not',bad,'any',len(out)-len(B),'median spot minus strike in trade direction',np.median([r['off'] for r in B]) if B else None)
print([(r['day'],r['stored'],r['why'],r['R']['base']) for r in B if abs(r['stored']-r['R']['base'][0])>=.05][:6])
