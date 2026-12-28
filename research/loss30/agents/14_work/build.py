import sys,json,re,glob,pickle,collections; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L,numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
B=L.B; W='D:/ApexOptions/research/loss30/agents/14_work/'
F=L.facts(); F=F[F.book.isin(['apex_edge','spot_orb45','random_entry'])].copy()
LIM=dict(prem60=None,vs_avg10=None,slip_pct=None,spread_pct=None,iv_rise=None)
A=L.facts(); q=A[A.period=='last30'].drop_duplicates(['day','rr','strike','t_in']); LIM={k:round(float(q[k].quantile(.8)),2) for k in LIM}; print(LIM); del A,q
json.dump(LIM,open(W+'lim.json','w'))
# refusals really made by any account
ref=collections.defaultdict(dict)
for f in glob.glob('D:/ApexOptions/data/paper/*_2026-*.jsonl'):
    a=f.replace('\\','/').split('/')[-1][:-17]
    if not a.startswith(('conductor','trial')): continue
    for l in open(f,encoding='utf8'):
        if '"rule_block"' in l and ('"apex_edge"' in l or '"spot_orb45"' in l):
            r=json.loads(l); ref[(f[-16:-6],r['book'],r['key'])][(round(r.get('trigger') or r['t'],0),a)]=r['why']
rows=[]
for d in L.ALL:
    D=B.day(d); raw=json.load(open(f'D:/ApexOptions/data/paper/{d}.json',encoding='utf8')); raw=raw.get('books',raw)
    op=D.spot[np.nonzero(D.spot[900:]>0)[0][0]+900]
    X=[]
    for r in F[F.day==d].to_dict('records'):
        t=min(raw[r['book']]['trades'],key=lambda t:abs((t.get('t_in') or 0)-r['t_in'])); X.append((r,t,D.sec(r['t_in']),D.sec(r['t_out']),B.key(pd.Series(r))))
    for r in L.legs('orb_right',d):
        k=next(k for k in D.keys if k.endswith(f"|{int(r['strike'])}|{r['rr']}") and k.split('|')[2]>=d); X.append((dict(r,entry=float(D.ltp[D.ix[k],r['a']])),None,r['a'],r['z'],k))
    for r,t,i,j,key in X:
        k=D.ix.get(key)
        if k is None: print('nokey',d,r['book'],key); continue
        P,bd,ak,sp=D.ltp[k],D.bid[k],D.ask[k],D.spot; sg=1 if r['rr']=='CE' else -1; paid=float(ak[i]); e=r['entry']; mid=(bd+ak)/2
        pc=lambda n:(P[i]/P[i-n]-1)*100 if P[i-n]>0 else np.nan
        w10=P[max(0,i-600):i+1]; seg=bd[i:j+1]; w=slice(max(900,i-2700),max(900,i-60)); same=np.abs(sp[w]-sp[i])<=3; m=mid[w][same]; m=m[np.isfinite(m)&(m>0)]
        wt=(t or {}).get('weather_trig') or {}; st=(t or {}).get('signal_trig') or (t or {}).get('signal') or {}; pb=(t or {}).get('pb') or {}
        o=dict(book=r['book'],day=d,exp=key.split('|')[2]==d,i=i,j=j,key=key,rr=r['rr'],strike=r['strike'],buy='%02d:%02d:%02d'%(9+i//3600,i%3600//60,i%60),sell='%02d:%02d:%02d'%(9+j//3600,j%3600//60,j%60),
          print_price=e,paid=paid,over_print=(paid/e-1)*100,prem60=pc(60),prem300=pc(300),vs_avg10=(P[i]/np.nanmean(w10)-1)*100,pos10=(P[i]-np.nanmin(w10))/max(1e-6,np.nanmax(w10)-np.nanmin(w10)),
          slip_pct=r.get('slip_pct') if t else (paid/P[i-1]-1)*100,spread_pct=(ak[i]/bd[i]-1)*100,iv_rise=r.get('iv_rise',np.nan),level_dear=(mid[i]/np.mean(m)-1)*100 if len(m)>=10 else np.nan,level_n=len(m),
          delta=abs(r.get('delta') or np.nan) if t else np.nan,
          day_move=sg*(sp[i]/op-1)*100,mv15=sg*(sp[i]-sp[max(900,i-900)]),z=st.get('z')*sg if st.get('z') is not None else np.nan,
          best=(np.nanmax(seg)/paid-1)*100,worst=(np.nanmin(seg)/paid-1)*100,t_best=int(np.nanargmax(seg))/60,sold=float(bd[j]),hold=(j-i)/60,cost=r['cost'],peak_e=(np.nanmax(seg)/e-1)*100,
          after10=(np.nanmax(bd[j:j+600])/bd[j]-1)*100,reason=r['reason'],why=r.get('why'),gt=wt.get('gamma_theta'),origin=pb.get('origin'),ext=pb.get('ext_px'),rng=pb.get('rng'),spot=float(sp[i]))
        o['nifty_run']=sg*(sp[min(i+600,j)]-sp[i]); o['nifty_low']=float(np.nanmin(sg*(sp[i:j+1]-sp[i]))); o['nifty_high']=float(np.nanmax(sg*(sp[i:j+1]-sp[i])))
        orb=(t or {}).get('orb'); o['orb_far']=orb['stop'] if orb else np.nan; lv=[x for x in ((t or {}).get('lv_ahead') or []) if (x[0]-o['spot'])*sg>=15]; o['target']=lv[0][0] if lv else np.nan
        if t is not None:
            R=ref.get((d,r['book'],key),{}); tt=t.get('trigger_t') or t['t_in']; o['refused_by']='; '.join(sorted({f"{a}: {v}" for (x,a),v in R.items() if abs(x-tt)<=3}))
        rows.append(o)
T=pd.DataFrame(rows); c=T.cost; p=T.peak_e; T['how']=np.select([c>0,p<1,p<5,p<10],['WON','STRAIGHT','SMALL_UP','UP_5'],'UP_10'); T['odd']=T.day.map({x:n%2==0 for n,x in enumerate(L.ALL)}); T['period']=np.where(T.day.isin(L.L30),'last30','early16')
T.to_pickle(W+'T.pkl'); print(T.groupby(['book','period']).cost.agg(['size','mean',lambda v:(v<=0).sum()])); print(T.groupby('book')[['delta','z','level_dear','target','iv_rise','slip_pct','refused_by','ext']].agg(lambda v:v.notna().mean())); print(T[T.book!='random_entry'].groupby(['book','how']).size())
