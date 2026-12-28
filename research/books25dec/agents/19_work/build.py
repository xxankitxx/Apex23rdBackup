"""Second-by-second path of EVERY stored Opening-range signal (not only those an account took). usage: build.py hist LO HI | rec | deg | same"""
import sys,os,types,json,pickle,time,collections; args=sys.argv[1:]; SRC=args[0]; lo,hi=(args[1:3] if SRC=='hist' else ('2026-10','2026-12'))
M='D:/ApexOptions/research/live23dec/M/'; HERE='D:/ApexOptions/research/books25dec/agents/19_work/'; sys.path.insert(0,M); sys.argv=['sim.py']; sys.dont_write_bytecode=True
src=open(M+'sim.py',encoding='utf-8').read().replace('"8996"','"9890"').replace(r'scratchpad\M\data',r'scratchpad\a19\data')
sim=types.ModuleType('sim'); sim.__file__=M+'sim.py'; sys.modules['sim']=sim; exec(compile(src,M+'sim.py','exec'),sim.__dict__)
import idx_error,numpy as np,pandas as pd; from apex.engine.daystate import DayState
sim.spot_from_fut=idx_error.anchored; END=sim.END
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
sim.tab=_tab; out=[]; t0=time.time()
def row(s,day,i1,k,rr,d,lv,H,L,x):
    P=s.P[(k,rr)]; mb=s.bars[(k,rr)]
    return dict(day=day,i=i1,K=k,rr=rr,d=d,H=H,L=L,lv=lv,P=P[i1:END].astype('f4'),S=s.spot[i1:END].astype('f4'),lo=np.asarray(mb[2],'f4'),hi=np.asarray(mb[1],'f4'),g=float(100*(s.spot[i1-1]/s.spot[0]-1)*d),e=float(P[i1]),st=x,exp=s.exp==day)
if SRC=='same':
    L=pickle.load(open('../09_work/live.pkl','rb'))
    for r in L:
        o=[]
        for deg in(False,True):
            s=sim.load_rec(r['day'],deg); i1=r['i']-900; k=(float(r['K']),r['rr'])
            if k not in s.P: print('no key',r['day'],k); o.append(None); continue
            o.append(row(s,r['day'],i1,*k,r['d'],r['lv'],r['H'],r['L'],dict(tm=r['tm'])))
        out.append(o)
else:
    f={'hist':M+'out2/hist.jsonl','deg':M+'out2/deg.jsonl','rec':M+'out/rec.jsonl'}[SRC]
    R=[json.loads(l) for l in open(f)]
    for r in sorted(R,key=lambda r:r['day']):
        if 'skip' in r or not lo<=r['day'][:7]<=hi or (SRC=='hist' and r['day']>'2026-10-18') or not r['spot_orb45:path']: continue
        s=sim.load_hist(r['day']) if SRC=='hist' else sim.load_rec(r['day'],SRC=='deg')
        if isinstance(s,str): print(r['day'],s); continue
        sp=s.spot; H,Lw=float(sp[:2701].max()),float(sp[:2701].min())
        for x in r['spot_orb45:path']:
            i=x['i']; d=1 if x['rr']=='CE' else -1; ds=DayState(r['day'],s.prior); ds.hi,ds.lo=float(sp[:i+1].max()),float(sp[:i+1].min()); ds.or_hi,ds.or_lo=H,Lw
            out.append(row(s,r['day'],i+1,x['K'],x['rr'],d,[float(q) for q,_ in ds.ahead(float(sp[i+1]),d)],H,Lw,x))
pickle.dump(out,open(HERE+f"o_{SRC}{'_'+lo if SRC=='hist' else ''}.pkl",'wb')); print(SRC,lo,len(out),round(time.time()-t0),'s')
if SRC!='same': print('entry price off:',sum(abs(o['e']-o['st']['e'])>.03 for o in out))
