# 195N  |  Calculation extracts for independent review

These are the analysis calculations used for Document 195. They read saved data, measure the price behaviour of already recorded trades and fit research models on table rows. No live system or strategy is imported. The excerpts are for review. They do not authorise running a replay, making a trade or editing the project.

## Inputs and limitations

- Source root is the ApexOptions project. The original tables are under data/paper, data/evidence and research/books25dec/px. The join starts from the Doc 194 raw ledger and daily index, verified against dated JSON for row, book, key and entry time. See the main report and Doc 194 for alias selection and the older fee basis.
- Each calculation below is self-contained after the common header. Monitor progress writes are omitted. The output files are created exclusively. A reviewer wishing to recompute should use a separate scratch folder with the same relative tree and absent output names. No strategy code is executed. The environment used Python 3.13 and NumPy 2.4.3 with one BLAS thread.
- The 195A export carries the break count. The first-break fields were provisioned for dictionary records. The current ledger stores positional tuples, so the reserved columns may be empty. They are not used for any timing test. The observed support and resistance crossings in 195B are independently calculated from the archived bid and ask fields. The event study in 195F comes from the separately recorded strike event log.
- Frozen barriers are evaluated at a later clock than an entry decision. Entry-time forecasts use the last completed pre-entry quotes and a level frozen on entry. They cannot be moved earlier than that level's first-known time. The at-contact model uses the complete contact bucket and excludes already resolved contacts. Thus it is a diagnostic available after that bucket, never a pre-contact prediction.
- The at-contact input file contains early and later dates. Empty probability columns for training rows are deliberate. The December table contains later predictions with separate denominators. There is no model trained on a session where its target is scored.
- The definition of arrival is first entry into or through the specified band. Time is measured by integer quote buckets. The first eligible bucket is the second after the fill bucket. Subsecond precision is unavailable. In the event study, a first bucket already through the band is a valid resolved break. In the direct two-day futures check, a missing rich breakdown can itself interrupt measured continuity.
- Computed distributions are conditional on the archive and on availability. Absence of an event within sampled quotes cannot prove no event took place. The proxy charges apply both ways. The size screen uses the best bid or ask with enough units for the recorded trade. It does not claim full depth or actual fills.
- Aggregation of additional 60-second findings uses 195G and 195L paired in original order after checking session, key and time. A full-size negative checkpoint has net_60 below zero. Residual is recorded or cost-adjusted outcome less the qualified mark. A support cross by the checkpoint requires a recorded lower level and 0 < support_cross_s ≤ time_60.
- The elementary Brier comparison at contact is the mean squared difference between the held flag and clip(0.5 + distance / (4 + spread), 0, 1) on December observations in 195K. Both distance and spread are already in zone widths. The day-resampling experiment uses the paired error differences with equal weight per date, 5,000 draws and seed 195. It does not account for nonstationarity, adjacent-date dependence, research selection or all prior experiments.
- 195M was checked against the 334 underlying rows. Its filter and reset script passed twelve in-memory checks on the actual generated markup. No live dashboard or historical playback was used for this check.

## Common header

```python
from pathlib import Path as P
import os,hashlib,datetime,json,re,math,collections,csv,statistics as st
def get(p):return json.loads(p.read_bytes())
def progress(stage,n,N): pass
d=P('data/paper')
```

## 1. Ledger and level join

```python
D=P('docs');days=sorted(d.glob('20??-??-??.json'))
allcsv=D/'194_ALL_RECORDED_TRADES_25DEC.csv'
a={};c=collections.Counter()
with (D/'194_DAILY_EXPORT_INDEX_25DEC.csv').open(encoding='utf-8-sig')as f:
 for r in csv.DictReader(f):a[r['session']]=r['book']
a.update({'2026-11-02':'c20_9x','2026-11-09':'conductor'})
fields='session book row selected selection_source card_grade card_score extra_grade_duplicates support support_label resistance resistance_label room_up_pct room_dn_pct sup_labels res_labels sup_unique res_unique levels_px break_count first_break_s first_break_kind first_break_px first_break_level trigger_bid trigger_ask'.split()
with (D/'195A_RECORDED_LEVELS_25DEC.csv').open('x',encoding='utf-8-sig',newline='')as f1, allcsv.open(encoding='utf-8-sig') as f:
 w=csv.writer(f1);w.writerow(fields);it=iter(csv.DictReader(f))
 for ix,p in enumerate(days):
  date=p.stem;progress('Entry levels '+date,ix,len(days));js=get(p);cards=collections.defaultdict(list);file=d/('commentary_'+date+'.jsonl')
  if file.exists():
   with file.open('rb')as fc:
    for line in fc:
     j=json.loads(line)
     if j.get('kind')=='entry_card':cards[j.get('trade_id')].append(j)
  if date in ('2026-11-02','2026-11-09'):
   ids=list(cards);matches=[k for k,b in js.items() if [round(t['t_in']) for t in b['trades']]==ids]
   print('matches',date,matches,len(set(tuple(tuple(t.get(y)for y in ['key','t_in','t_out','entry','exit','pnl_rs','qty'])for t in js[k]['trades']) for k in matches)))
  for k,b in js.items():
   if not isinstance(b,dict):continue
   for i,t in enumerate(b.get('trades',[]),1):
    r=next(it)
    assert (r['session'],r['book'],int(r['row']))==(date,k,i)
    assert r['key']==t.get('key') and abs(float(r['t_in'])-t['t_in'])<.001
    selected=a[date]==k
    cr=cards.get(round(t['t_in']),[]) if selected else []
    sr=t.get('sr_in') or {};sup=sr.get('sup') or [];res=sr.get('res') or [];bk=t.get('sr_breaks') or [];br=bk[0] if bk and isinstance(bk[0],dict) else {}
    if bk and not c['bk']:print('break sample',str(bk[0])[:200])
    c['bk']+=bool(bk);c['levels']+=bool(sr);c['n']+=1;c['selected']+=selected;c['selectedlevels']+=selected and bool(sr)
    def lab(xx):return ' / '.join(str(x[0])+' '+str(x[1]) for x in xx)
    w.writerow([date,k,i,int(selected),('export' if date not in ['2026-11-02','2026-11-09'] else 'card sequence')if selected else '',cr[0].get('grade') if len(cr)==1 else '',cr[0].get('score') if len(cr)==1 else '',max(0,len(cr)-1),*(sup[0][:2] if sup else [None,None]),*(res[0][:2] if res else [None,None]),sr.get('room_up_pct'),sr.get('room_dn_pct'),lab(sup),lab(res),len(set(x[0]for x in sup)),len(set(x[0]for x in res)),sr.get('px'),len(bk),round(br['t']-t['t_in'],3) if br.get('t') else '',br.get('kind'),br.get('px'),br.get('level'),t.get('trigger_bid'),t.get('trigger_ask')])
  del js
 assert next(it,None)==None
print('done',c)
progress('All dated entry snapshots checked',len(days),len(days))
```

## 2. Observation windows and price arithmetic

```python
import numpy as np,itertools
from collections import Counter,defaultdict
D=P('docs');px=P('research/books25dec/px')
def num(x,df=None):
 try:
  v=float(x)
  if math.isfinite(v):return v
 except:pass
 return df
def fmt(v):return round(float(v),5) if v!=None and math.isfinite(v) else ''
def reader(p):
 with p.open(encoding='utf-8-sig')as f:yield from csv.DictReader(f)
def sources():
 paths=sorted(px.glob('20*.npz'))
 for ix,path in enumerate(paths):
  with np.load(path,allow_pickle=False) as z:
   tag=path.stem; names=list(map(str,z['keys']));A=z['a'];age=z['age'];base=int(z['base'])
   assert len(names)==len(set(names)) and datetime.datetime.fromtimestamp(base,datetime.timezone(datetime.timedelta(hours=5,minutes=30))).strftime('%Y-%m-%d %H:%M:%S')==tag+' 09:00:00'
   data={}
   for j,name in enumerate(names):
    if not name.startswith('NIFTY|OPT|'):continue
    l,b,q,a,w=np.round(A[j].astype(float).T,2)
    ok=(age[j]==0)&(b>0)&(a>=b)&(q>0)&(w>0)&(a<=b*1.05)&np.isfinite(b+a+q+w)
    data[name]=(np.where(ok)[0],l,b,q,a,w)
   yield ix,tag,data,base

def amounts(p,q,day,buy):
 v=p*q
 return 1.18*(20*math.ceil(q/(3510 if day<'2026-11-02' else 1755))+v*.0003563)+v*(.00003 if buy else .0015)
def metrics(r,L,data,base):
 q=num(r['qty']);p=num(r['paid_per_unit']);h=num(r['hold_s']);ti=num(r['t_in']);to=num(r['t_out']);day=r['session'];out={}
 if ti is None or not (to or h) or not p or not q:return dict(status='missing trade data')
 if not to:to=ti+h
 out['clock']='stored' if r['t_out'] else 'fill + duration'
 net=num(r['net_rs']);sale=num(r['sold_per_unit'])
 if not sale:return dict(status='missing sale')
 out['basis']='paper net' if r['true_fill']=='True' else 'gross less fee proxy'
 out['outcome_rs']=fmt(net if r['true_fill']=='True' else (sale-p)*q-amounts(p,q,day,True)-amounts(sale,q,day,False))
 out['outcome_pct']=fmt(out['outcome_rs']*100/(q*p))
 out['hurdle']=fmt((p*q+amounts(p,q,day,True)+23.6*math.ceil(q/(3510 if day<'2026-11-02' else 1755)))/(q*(1-.0015-.0003563*1.18))-p)
 out['discount_needed']=fmt(max(0,-out['outcome_rs']/q))
 if r['key'] not in data:return dict(out,status='no contract')
 T,l,b,bq,a,aq=data[r['key']]
 i=math.floor(ti)-base;j=math.floor(to)-base
 lo,hi=T.searchsorted([i+1,j]);x=T[lo:hi];out['opportunities']=max(0,j-i-1)
 if not len(x):return dict(out,status='no complete second' if j<=i+1 else 'no eligible quote')
 t=(x+base+1-ti);g=b[x];ask=a[x];K=bq[x]>=q;U=aq[x]>=q
 out['n']=len(x);out['n_size']=int(K.sum());out['observed_share']=fmt(len(x)/out['opportunities'])
 out['longest_gap']=int(np.max(np.diff(np.r_[i,x,j]))-1);out['near_record_pct']=fmt(100*(l[i]/p-1)) if 0<=i<len(l) else ''
 out['status']='observed';out['first_s']=fmt(t[0]);out['first_bid']=g[0];out['first_ask']=ask[0];out['first_bid_units']=int(bq[x[0]])
 gross=(g-p)/p*100;gnet=(g-p)*q-amounts(p,q,day,True)-amounts(g,q,day,False)
 out['first_net_pct']=fmt(100*gnet[0]/(p*q));out['first_net_rs']=fmt(gnet[0])
 out['best_s']=fmt(t[np.argmax(g)]);out['worst_s']=fmt(t[np.argmin(g)])
 out['low_bid_pct']=fmt(min(gross));out['high_bid_pct']=fmt(max(gross));out['best_net_rs']=fmt(max(gnet));out['worst_net_rs']=fmt(min(gnet))
 out['first_positive_s']=fmt(t[gnet>0][0]) if (gnet>0).any() else ''
 out['red_fraction']=fmt(np.mean(gnet<0));out['giveback_rs']=fmt(max(0,max(gnet)-out['outcome_rs']))
 if K.any():
  out['size_high_pct']=fmt(max(gross[K]));out['size_low_pct']=fmt(min(gross[K]));out['size_first_net']=fmt(gnet[K][0]);out['size_first_s']=fmt(t[K][0]);out['size_best_net']=fmt(max(gnet[K]));out['size_worst_net']=fmt(min(gnet[K]))
 for horizon in (5,15,30,60,120,300,600):
  k=np.searchsorted(t,horizon,'right')
  if to-ti>=horizon and k and t[k-1]>=horizon-3:out['netpct_'+str(horizon)]=fmt(100*gnet[k-1]/(p*q))
  if horizon not in (30,60,120) or not k:continue
  out['min_ask_'+str(horizon)]=min(ask[:k])
  if U[:k].any():out['min_size_ask_'+str(horizon)]=min(ask[:k][U[:k]])
  if horizon==60:
   cheap=U[:k] & (ask[:k]<p-.001)
   if cheap.any():out['cheaper_s']=fmt(t[:k][cheap][0])
   out['peak_before_cheap_pct']=fmt(max(gross[:np.argmax(cheap)])) if cheap.any() and np.argmax(cheap)>0 else ''
   out['first_60_obs']=k;out['first_60_sizeasks']=int(U[:k].sum())
 for nm,direction in [('support',-1),('resistance',1)]:
  z=num(L[nm])
  if not z:continue
  # Beyond the recorded level, even on the inside of the opposite quote.
  hit=(g>z) if direction==1 else (ask<z)
  out[nm+'_cross_s']=fmt(t[hit][0]) if hit.any() else ''
 out['paid_minus_ask']=fmt(p-num(r['entry_ask'])) if num(r['entry_ask']) else ''
 return out
keys=('session book row selected time_in time_out rr strike expiry key t_in t_out hold_s qty paid_per_unit sold_per_unit recorded_result_rs gap src reason trigger_ltp entry_bid entry_ask').split()
more=('clock basis outcome_rs outcome_pct hurdle discount_needed status opportunities n n_size observed_share longest_gap near_record_pct first_s first_bid first_ask first_bid_units first_net_pct first_net_rs best_s worst_s low_bid_pct high_bid_pct best_net_rs worst_net_rs first_positive_s red_fraction giveback_rs size_high_pct size_low_pct size_first_net size_first_s size_best_net size_worst_net netpct_5 netpct_15 netpct_30 netpct_60 netpct_120 netpct_300 netpct_600 min_ask_30 min_size_ask_30 min_ask_60 min_size_ask_60 min_ask_120 min_size_ask_120 cheaper_s peak_before_cheap_pct first_60_obs first_60_sizeasks support_cross_s resistance_cross_s paid_minus_ask').split()
extra='selection_source card_grade support support_label resistance resistance_label room_up_pct room_dn_pct levels_px break_count'.split()
tot=Counter();ac=Counter();n=0;summary={}
with (D/'195B_QUOTE_PATH_AUDIT_25DEC.csv').open('x',encoding='utf-8-sig',newline='')as f:
 w=csv.DictWriter(f,fieldnames=keys+extra+more);w.writeheader()
 rows=iter(itertools.groupby(zip(reader(D/'194_ALL_RECORDED_TRADES_25DEC.csv'),reader(D/'195A_RECORDED_LEVELS_25DEC.csv'),strict=True),lambda x:x[0]['session']))
 for ix,day,data,base in sources():
  progress('Full trade paths '+day,ix,46)
  date,dayRows=next(rows);assert date==day,(day,date)
  for r,L in dayRows:
   assert r['book']==L['book'] and r['row']==L['row'] and day==L['session']
   m=metrics(r,L,data,base)
   tot[m['status']]+=1;n+=1
   if L['selected']=='1':ac[m['status']]+=1
   w.writerow({**{k:r[k] if k in r else L[k] for k in keys+extra},**m})
 assert next(rows,None)==None
print(n,tot,ac);progress('All paths complete',46,46)
```

## 3. Previously recorded futures strengths

```python
from collections import Counter,defaultdict
D=P('docs')
out=[]
for dd in ['23','24']:
 p=P('data/evidence/2026-12-'+dd+'.jsonl');rows=[];cs=Counter();sz=p.stat().st_size
 with p.open('rb')as f:
  pos=0
  for no,line in enumerate(f):
   pos+=len(line)
   if no%3000==0:progress('Reading logged structures Dec '+dd,pos,sz)
   r=json.loads(line)
   v=(r.get('votes')or [None]*6)[4]or {}
   cs['total']+=1
   if r.get('halted'):cs['paused']+=1;continue
   if v.get('fut')==None:cs['no future']+=1;continue
   scores=r['detail'][4];pt=scores[3]
   cs['available']+=1;cs['nonzero']+=pt!=None and abs(pt)>.0001;cs['covered20']+=scores[1]>=.2;cs['covered50']+=scores[1]>=.5
   cs['both']+=v.get('sup_level')!=None and v.get('res_level')!=None
   cs['30s']+=v.get('balance_30s')!=None;cs['5m']+=v.get('balance_5m')!=None
   cs['gt1']+=pt!=None and abs(pt)>=1
   cs['gt3']+=pt!=None and abs(pt)>=3
   rows.append((r['at'],r['worker'],v['fut'],v,pt))
 print(dd,cs,'median_abs_points',st.median(abs(r[4]or 0) for r in rows),'max_abs',max(abs(r[4]or 0)for r in rows))
 # First close approach to a fixed previously printed level. No rerun of the chart code.
 for width in [1.5,3.0]:
  seen={};last={};next_ok={};ctr=Counter()
  for i,(at,worker,px,v,pt) in enumerate(rows):
   for side,sgn in [('sup',1),('res',-1)]:
    z=v.get(side+'_level');s=v.get(side+'_strength')
    if not z or s==None:continue
    ident=(worker,side,z,v.get(side+'_found'))
    dist=(px-z)*sgn
    if dist>=2.5*width:seen[ident]=at
    if dist>width or dist<0 or at-seen.get(ident,0)>120 or at<next_ok.get(ident,0):continue
    prev=seen.pop(ident);next_ok[ident]=at+90
    how='censored';prior=at;when=None
    for j in range(i+1,min(i+165,len(rows))):
     t,wh,price,_,_=rows[j]
     if wh!=worker or t-prior>2.5 or t<=prior:break
     if t-at>90:how='unresolved';break
     prior=t;rel=(price-z)*sgn
     if rel>=2.5*width or rel<=-2*width:
      how='held' if rel>0 else 'broke';when=round(t-at,2);break
    ctr[how]+=1
    out.append(['2026-12-'+dd,width,side,round(at,3),z,px,v.get(side+'_source'),v.get(side+'_found'),s,v.get(side+'_depth'),how,when])
  print(dd,width,ctr)
with (D/'195C_LOGGED_FUTURES_APPROACHES_25DEC.csv').open('x',encoding='utf-8-sig',newline='')as f:
 w=csv.writer(f);w.writerow('session band side observed_epoch level future source first_seen logged_strength logged_depth result elapsed_s'.split());w.writerows(out)
for width in (1.5,3.):
 for name,aa,bb in [('all',0,101),('low',0,20),('medium',20,40),('high',40,101)]:
  x=[r for r in out if r[1]==width and aa<=r[8]<bb]
  print(width,name,len(x),Counter(r[-2] for r in x))
progress('Checked observer level outcomes',2,2)
```

## 4. Availability across recorded states

```python
from collections import Counter,defaultdict
D=P('docs');out=[]
for dd in ['23','24']:
 p=P('data/evidence/2026-12-'+dd+'.jsonl');cs=defaultdict(Counter);sz=p.stat().st_size;pt=defaultdict(list);last_stamp=0;sm=Counter()
 with p.open('rb')as f:
  pos=0
  for no,line in enumerate(f):
   pos+=len(line)
   if no%4000==0:progress('Check detail frequencies Dec '+dd,pos,sz)
   r=json.loads(line);t=r['trade'];a=r['detail'][4]
   g='held' if t else 'flat';c=cs[g]
   c['records']+=1
   if r['halted']:c['paused']+=1;continue
   c['usable']+=1
   if a[1]>0:
    c['present']+=1;c['broad']+=a[1]>=.5;c['abs_ge1']+=abs(a[3])>=1;c['abs_ge3']+=abs(a[3])>=3;pt[g].append(abs(a[3]))
   series=r.get('levels')
   if series and series[0]>last_stamp:
    last_stamp=series[0];sm['distinct']+=1;sm['pair']+=series[1]!=None and series[2]!=None
   if not r.get('votes'):continue
   c['breakdowns']+=1;v=r['votes'][4] or {}
   if v.get('fut')==None:continue
   c['futures']+=1;c['candidates']+=v.get('candidates',0)>0
   for which,label in [('sup_level','support'),('res_level','resistance'),('balance','balance'),('balance_30s','change30'),('balance_5m','change300')]:c[label]+=v.get(which)!=None
   if v.get('room_status')=='candidate':c['untested_obstacle']+=1
   if v.get('watch_s')!=None:c['watch_under_30s']+=v['watch_s']<30
 print(dd,sm)
 for g,c in cs.items():
  cols='records paused usable present broad abs_ge1 abs_ge3 breakdowns futures candidates support resistance balance change30 change300 untested_obstacle watch_under_30s'.split()
  row=[dd,g,*[c[k] for k in cols],round(st.median(pt[g]),4),round(max(pt[g]),4)]
  print(row);out.append(row)
with (D/'195D_LIVE_STRUCTURE_COVERAGE_25DEC.csv').open('x',encoding='utf-8-sig',newline='')as f:
 w=csv.writer(f);w.writerow(['december','state',*cols,'median_abs_when_present','max_abs']);w.writerows(out)
progress('Validated publication and details denominators',2,2)
```

## 5. Frozen premium levels and price breaks

```python
import numpy as np,itertools
from collections import Counter,defaultdict
D=P('docs');px=P('research/books25dec/px')
def num(x,df=None):
 try:
  v=float(x)
  if math.isfinite(v):return v
 except:pass
 return df
def fmt(v):return round(float(v),5) if v!=None and math.isfinite(v) else ''
def reader(p):
 with p.open(encoding='utf-8-sig')as f:yield from csv.DictReader(f)
def sources():
 paths=sorted(px.glob('20*.npz'))
 for ix,path in enumerate(paths):
  with np.load(path,allow_pickle=False) as z:
   tag=path.stem; names=list(map(str,z['keys']));A=z['a'];age=z['age'];base=int(z['base'])
   assert len(names)==len(set(names)) and datetime.datetime.fromtimestamp(base,datetime.timezone(datetime.timedelta(hours=5,minutes=30))).strftime('%Y-%m-%d %H:%M:%S')==tag+' 09:00:00'
   data={}
   for j,name in enumerate(names):
    if not name.startswith('NIFTY|OPT|'):continue
    l,b,q,a,w=np.round(A[j].astype(float).T,2)
    ok=(age[j]==0)&(b>0)&(a>=b)&(q>0)&(w>0)&(a<=b*1.05)&np.isfinite(b+a+q+w)
    data[name]=(np.where(ok)[0],l,b,q,a,w)
   yield ix,tag,data,base

# Only already sampled quote arrays. Join frozen levels to later quotes, no order/engine code.
stats=Counter();events=[];breaks=[];quote_days=sorted(px.glob('*.npz'))
it=iter(itertools.groupby(zip(reader(D/'194_ALL_RECORDED_TRADES_25DEC.csv'),reader(D/'195A_RECORDED_LEVELS_25DEC.csv'),strict=True),lambda p:p[0]['session']))
for ix,day,data,base in sources():
 progress('Level encounters '+day,ix,46)
 groups=defaultdict(list);date,records=next(it);assert day==date
 for r,e in records:
  if not e['levels_px']:continue
  stats['with_sr']+=1;groups[r['key']].append((float(r['t_in']),r['book'],e,r))
 for key,lst in groups.items():
  if key not in data:continue
  T,l,b,q,a,u=data[key];mid=(a+b)*.5;spread=a-b
  last=-1e10
  for t,book,e,r in sorted(lst,key=lambda x:x[:2]):
   if t-last<180:continue
   last=t;stats['spaced']+=1
   i=int(t)-base
   l0,l1,l2=T.searchsorted([i-60,i,i+181]);hist=T[l0:l1];after=T[l1:l2];after=after[after>i]
   if len(hist)<25 or i-hist[-1]>3 or hist[0]>i-50:continue
   j=hist[-1];m=mid[j];sp=spread[j];level_px=float(e['levels_px'])
   if abs(m/level_px-1)>.03:continue
   # Causal volatility scale: median abs move about 5s apart. Ignore timestamps differing by more than 2s from target.
   earlier=np.searchsorted(hist,hist-5,side='right')-1
   past=hist[np.maximum(earlier,0)];ok=(earlier>=0)&(hist-past<=7)
   if ok.sum()<10:continue
   abs5=np.abs(mid[hist[ok]]-mid[past[ok]])
   width=max(.10,sp,float(np.median(abs5)))
   prev=mid[hist];velocity=(m-prev[0])/width;churn=np.sum(abs(np.diff(prev)))/width
   imbalance=(q[j]-u[j])/(q[j]+u[j]);rng=(np.max(prev)-np.min(prev))/width
   stats['eligible']+=1
   # All levels from the entry record. No use of trade result or exit timestamp.
   for field,sign in [('support',1),('resistance',-1)]:
    z=num(e[field]);name=e[field+'_label']
    if not z:continue
    dist=sign*(m-z)/width
    if dist<1.5:stats['too close']+=1;continue
    outcome='censored';touch=None;elapsed=None
    far=sign*(mid[after]-z)/width
    if len(after):
     idx=np.flatnonzero(far<=1);steps=np.diff(np.r_[i,after]);holes=np.flatnonzero(steps>5)
     stop=holes[0] if len(holes) else len(after)
     if len(idx) and idx[0]<stop and after[idx[0]]-i<=90:
      ti=idx[0];touch=int(after[ti]-i);end=np.searchsorted(after,after[ti]+90,side='right');sl=after[ti:min(end,stop)]
      holds=((b[sl]-z)>=2*width) if sign==1 else ((z-a[sl])>=2*width)
      failed=((z-a[sl])>=2*width) if sign==1 else ((b[sl]-z)>=2*width)
      val=np.flatnonzero(holds|failed)
      if len(val):
       h=val[0];outcome='held' if holds[h] else 'broke';elapsed=int(sl[h]-after[ti])
      elif len(sl) and sl[-1]-after[ti]>=86:outcome='unresolved'
     elif stop and after[stop-1]-i>=90:outcome='untouched'
    lab='swing' if 'swing' in name else 'opening' if name.startswith('OR') else 'prior' if 'prior' in name else 'day'
    events.append([day,key,round(t,4),book,r['row'],r['rr'],field,name,z,fmt(m),fmt(width),fmt(dist),fmt(sign*velocity),fmt(churn),fmt(rng),fmt(sign*imbalance),fmt(sp/width),fmt(100*width/m),int(r['expiry']==day),lab,touch,elapsed,outcome])
 file=d/('strikes_'+day+'.jsonl')
 if not file.exists():continue
 last={};seen=set()
 with file.open('rb')as f:
  for line in f:
   e=json.loads(line);t=e['t'];key=e['key'];i=int(t)-base;is_or=e['label'].startswith('OR')
   stats['logged_breaks']+=1;stats['opening_early']+=int(is_or and i<1800);stats['opening_all']+=int(is_or)
   sig=(t,key,e['level'],e['dir']);stats['same_price_extra']+=int(sig in seen);seen.add(sig)
   if is_or and i<1800 or key not in data:continue
   if t-last.get(key,0)<180:continue
   last[key]=t
   T,l,b,q,a,u=data[key];z=e['level'];sgn=1 if e['dir']=='UP' else -1
   k=T.searchsorted([i-1,i+1,i+31,i+61,i+181],side='left')
   rr=[]
   for m,h in enumerate([0,30,60,180]):
    j=k[m+1]-1
    if j<0 or T[j]<i+h-3:rr.extend(['','']);continue
    mid=(b[T[j]]+a[T[j]])/2
    rr.extend([fmt(sgn*100*(mid/z-1)),fmt(sgn*100*(mid/e['px']-1))])
   breaks.append([day,key,e['time'],e['label'],z,e['dir'],e['px'],*rr])
print(stats,len(events),Counter(x[-1]for x in events),len(breaks))
for fn,cols,rows in [('195E_FROZEN_OPTION_LEVEL_CONTACTS_25DEC.csv','session key level_epoch book row rr side label level prior_mid width distance_w move60_w churn_w range_w queue_imbalance spread_w width_pct expiry_day source contact_s resolution_s outcome',events),('195F_RECORDED_BREAKS_25DEC.csv','session key event_time label level direction event_print signed_level0 signed_print0 signed_level30 signed_print30 signed_level60 signed_print60 signed_level180 signed_print180',breaks)]:
 with (D/fn).open('x',encoding='utf-8-sig',newline='')as out:
  w=csv.writer(out);w.writerow(cols.split());w.writerows(rows)
progress('Verified frozen levels and break records',46,46)
```

## 6. Account, book and daily summaries

```python
from collections import Counter,defaultdict
D=P('docs')
def v(r,k,dflt=None):
 x=r.get(k)
 return float(x) if x!='' and x!=None else dflt
def pct(v):return round(v,2) if v!=None else ''
def write(fn,ls):
 with (D/fn).open('x',encoding='utf-8-sig',newline='')as f:
  w=csv.DictWriter(f,fieldnames=list(ls[0]));w.writeheader();w.writerows(ls)
def read(p):
 with next(D.glob(p)).open(encoding='utf-8-sig')as f:yield from csv.DictReader(f)
def strong(r):
 return r['status']=='observed' and r['gap']!='True' and abs(v(r,'near_record_pct',99))<=1 and v(r,'observed_share',0)>=.80 and v(r,'longest_gap',99)<=10 and v(r,'first_s',99)<=5
def annotate(r):
 v0=v(r,'outcome_rs')
 q=v(r,'qty');p=v(r,'paid_per_unit')
 first=v(r,'first_net_rs');maxv=v(r,'best_net_rs');best=v(r,'high_bid_pct');mini=v(r,'low_bid_pct');is_loss=v0<0
 reason=[]
 if r['gap']=='True':reason.append('ledger gap')
 if abs(v(r,'near_record_pct',99))>1:reason.append('price alignment')
 if v(r,'observed_share',0)<.8:reason.append('thin')
 if v(r,'longest_gap',99)>10:reason.append('long gap')
 if v(r,'first_s',99)>5:reason.append('late')
 if not is_loss:
  action='Winner control'
  if mini<=-5:action='Deep recovery'
  elif first<0:action='Recovered initial red'
 elif maxv<=0:action='No green sampled'
 elif best<5:action='Small bounce lost'
 elif best<10:action='5-10% reversal'
 else:action='10%+ reversal'
 mn=v(r,'min_size_ask_60')
 return {**r,'reliable_subset':int(strong(r)),'quality_flags':', '.join(reason),'path':action,'size_ask_discount_60':pct(p-mn) if mn else '','entry_diagnostic':'timing uncertain' if reason else ('no sized ask' if not mn else 'discount below need' if p-mn<v(r,'discount_needed') else 'discount reached only with hindsight') if is_loss else 'winning control'}
# Use compact lists for the cross-book summary.
cols='session book row status key t_in t_out hold_s outcome_rs paid_per_unit sold_per_unit gap near_record_pct observed_share longest_gap first_s first_net_pct best_net_rs high_bid_pct low_bid_pct missing n_size size_best_net min_size_ask_60 discount_needed cheaper_s qty'.split()
allc=defaultdict(Counter);chron=defaultdict(list);distinct={};stats=Counter()
def add(c,r):
 c['n']+=1
 if not r.get('outcome_rs'):return
 win=v(r,'outcome_rs')>0;los=v(r,'outcome_rs')<0
 c['positive']+=win;c['negative']+=los;c['observed']+=r['status']=='observed'
 if not strong(r):return
 c['quality']+=1;c['qual_win']+=win;c['qual_loss']+=los
 red=v(r,'first_net_pct')<0;c['first_red']+=red;c['red_win']+=win and red
 c['no_green_loss']+=los and v(r,'best_net_rs')<=0
 c['peak_ge5_loss']+=los and v(r,'high_bid_pct')>=5
 c['peak_ge10_loss']+=los and v(r,'high_bid_pct')>=10
 c['winner_below5']+=win and v(r,'low_bid_pct')<=-5
 c['any_size']+=v(r,'n_size')>0
 c['size_any_green_loss']+=los and v(r,'size_best_net',-1)>0
 y=v(r,'min_size_ask_60')
 c['loss_sized_ask']+=los and y!=None
 c['loss_sized_cheaper']+=los and bool(r['cheaper_s'])
 c['loss_sized_offset']+=los and y!=None and v(r,'paid_per_unit')-y>=v(r,'discount_needed')
 c['win_sized_ask']+=win and y!=None
 c['win_sized_cheaper']+=win and bool(r['cheaper_s'])
for i,r in enumerate(read('195B_*.csv')):
 if i%3000==0:progress('Reconcile dated outcomes',i,51122)
 add(allc[r['book']],r);add(stats,r)
 if r['selected']=='1':chron[r['session']].append(annotate(r))
 key=(r['session'],r['key'],r['t_in'],r['t_out'] or r['hold_s'],r['paid_per_unit'],r['sold_per_unit'],r['qty'],r['basis'])
 if key not in distinct:distinct[key]={k:r.get(k) for k in cols}
print('all',stats)
c=Counter()
for r in distinct.values():add(c,r)
print('exact',c)
print('genuine',len(allc))
accts=[r for rr in chron.values()for r in rr]
write('195G_ACCOUNT_FILLS_25DEC.csv',accts)
write('195H_BOOK_PATH_SUMMARY_25DEC.csv',[dict(book=k,**{j:c[j] for j in stats}) for k,c in sorted(allc.items())])
def stats_for(g):
 c=Counter()
 for r in g:add(c,r)
 return {k:c[k]for k in stats}
days=[]
for date,a in chron.items():
 rs=[v(r,'outcome_rs') for r in a];eq=[0]
 for x in rs:eq.append(eq[-1]+x)
 days.append(dict(date=date,basis=a[0]['basis'],source=a[0]['selection_source'],recorded=pct(sum(v(r,'recorded_result_rs')for r in a)),gross_wins=pct(sum(x for x in rs if x>0)),loss_total=pct(sum(x for x in rs if x<0)),result_rs=pct(sum(rs)),closed_peak=pct(max(eq)),giveback_from_closed_peak=pct(max(eq)-eq[-1]),worst_closed_drawdown=pct(max(max(eq[:j+1])-x for j,x in enumerate(eq))),**stats_for(a)))
write('195I_DAY_RESULTS_25DEC.csv',days)
def summ(k,g):
 c=stats_for(g)
 print(k,round(sum(v(r,'outcome_rs')for r in g),2),*[c[j] for j in 'n positive negative quality qual_win qual_loss first_red red_win no_green_loss peak_ge5_loss peak_ge10_loss winner_below5 any_size size_any_green_loss loss_sized_ask loss_sized_cheaper loss_sized_offset win_sized_ask win_sized_cheaper'.split()])
for k in ['all','export','card sequence','gross less fee proxy','paper net','10','11','12','CE','PE']:
 summ(k,[r for r in accts if k in ['all',r['selection_source'],r['basis'],r['session'][5:7],r['rr']]])
print('days',len(days),sum(t['result_rs']>0 for t in days),sum(t['closed_peak']>0 and t['result_rs']<=0 for t in days),sum(t['giveback_from_closed_peak']>0 for t in days))
print('per',[(k,len(x),sum(r['result_rs']>0 for r in x),sum(r['closed_peak']>0 and r['result_rs']<=0 for r in x))for k in ['10','11','12'] if (x:=[t for t in days if t['date'][5:7]==k])])
print('quality',Counter(r['quality_flags'] for r in accts))
good=[r for r in accts if strong(r)];neg=[r for r in good if v(r,'outcome_rs')<0];wins=[r for r in good if v(r,'outcome_rs')>0];print('paths',Counter(r['path']for r in good))
for a,gr in [('loss',neg),('win',wins)]:
 print(a,'median prices/required/minus offer',*[round(st.median(y),3)for k in ['paid_per_unit','discount_needed','size_ask_discount_60','first_net_pct','best_s','worst_s'] if(y:=[v(r,k)for r in gr if r[k]])])
 for k in ['5','15','30','60','120','300','600']:
  a0=[v(r,'netpct_'+k) for r in gr if r['netpct_'+k]];print(k,len(a0),sum(x<0 for x in a0),round(st.median(a0),2) if a0 else None,end=' / ')
 print()
 print('obs_ge60',sum(v(r,'hold_s')>=60 for r in gr),'ask_ctrl',[(len(gg),sum(bool(r['cheaper_s']) for r in gg),sum(v(r,'paid_per_unit')-v(r,'min_size_ask_60')>=v(r,'discount_needed') for r in gg))for gg in [[r for r in gr if v(r,'hold_s')>=60 and v(r,'first_60_sizeasks',0)>=10]]])
 print('size green peak5',sum(v(r,'size_high_pct',-99)>=5 for r in gr),'both',sum(v(r,'best_net_rs')>0 and v(r,'worst_net_rs')<0 for r in gr))
for a in ['A','B','C','D','E','']:
 rr=[r for r in accts if r['card_grade']==a];print('grade',a,len(rr),sum(v(r,'outcome_rs')>0 for r in rr),round(sum(v(r,'outcome_rs')for r in rr),1))
print('earlier fees gross',sum(v(r,'recorded_result_rs')for r in accts[:-8]),sum(v(r,'outcome_rs')for r in accts[:-8]),sum(v(r,'outcome_rs')>0 and v(r,'recorded_result_rs')<=0 for r in accts),sum(v(r,'outcome_rs')<0 and v(r,'recorded_result_rs')>=0 for r in accts))
for k in ['apex_edge','spot_orb45','conductor','noise_brk','ts_c20_9y','random_entry']:print(k,allc[k]['n'],allc[k]['quality'],allc[k]['qual_win'],allc[k]['qual_loss'],allc[k]['no_green_loss'],allc[k]['peak_ge5_loss'])
progress('All 334 trade rows, days and books reconciled',51122,51122)
```

## 7. Entry models and dated evaluation

```python
import numpy as np,itertools
from collections import Counter,defaultdict
D=P('docs');px=P('research/books25dec/px')
def num(x,df=None):
 try:
  v=float(x)
  if math.isfinite(v):return v
 except:pass
 return df
def fmt(v):return round(float(v),5) if v!=None and math.isfinite(v) else ''
def reader(p):
 with p.open(encoding='utf-8-sig')as f:yield from csv.DictReader(f)
def sources():
 paths=sorted(px.glob('20*.npz'))
 for ix,path in enumerate(paths):
  with np.load(path,allow_pickle=False) as z:
   tag=path.stem; names=list(map(str,z['keys']));A=z['a'];age=z['age'];base=int(z['base'])
   assert len(names)==len(set(names)) and datetime.datetime.fromtimestamp(base,datetime.timezone(datetime.timedelta(hours=5,minutes=30))).strftime('%Y-%m-%d %H:%M:%S')==tag+' 09:00:00'
   data={}
   for j,name in enumerate(names):
    if not name.startswith('NIFTY|OPT|'):continue
    l,b,q,a,w=np.round(A[j].astype(float).T,2)
    ok=(age[j]==0)&(b>0)&(a>=b)&(q>0)&(w>0)&(a<=b*1.05)&np.isfinite(b+a+q+w)
    data[name]=(np.where(ok)[0],l,b,q,a,w)
   yield ix,tag,data,base

rows=list(reader(D/'195E_FROZEN_OPTION_LEVEL_CONTACTS_25DEC.csv'))
breaks=list(reader(D/'195F_RECORDED_BREAKS_25DEC.csv'))
def scorebase(r):
 d=float(r['distance_w']);return [int(r['side']=='support'),math.log(d),min(d,10),int(r['expiry_day']),int(r['rr']=='PE')]
def scorex(r):
 m=float(r['move60_w']);v=float(r['range_w']);spread=float(r['spread_w']);size=float(r['queue_imbalance'])
 return scorebase(r)+[np.clip(m,-8,8),abs(np.clip(m,-8,8)),np.log1p(v),np.log1p(float(r['churn_w'])),math.log(float(r['width_pct'])),spread,size,int(r['source']=='swing'),int(r['source']=='prior'),int(r['source']=='opening'),m/(v+1),size*spread]
def logistic(X,y,Z):
 mu=X.mean(axis=0);scale=X.std(axis=0);scale[scale<1e-8]=1
 def norm(A):return np.c_[np.ones(len(A)),np.clip((A-mu)/scale,-5,5)]
 A=norm(X);B=norm(Z);b=np.zeros(A.shape[1]);I=np.diag([0]+[10.]*(len(b)-1))
 def p(C):return 1/(1+np.exp(-np.clip(C@b,-30,30)))
 for _ in range(30):
  h=p(A);step=np.linalg.solve((A.T*(h*(1-h)))@A+I,A.T@(h-y)+I@b)
  b-=step
  if np.max(abs(step))<1.e-7:break
 return p(B)
def run(task):
 rr=[r for r in rows if r['outcome']!='censored' and (task=='approach' or r['outcome'] in ('held','broke'))]
 X=np.asarray([scorex(r)for r in rr]);y=np.asarray([int(r['outcome']!='untouched' if task=='approach' else r['outcome']=='held') for r in rr]);days=np.array([r['session']for r in rr])
 tr=days<'2026-12-01';te=~tr;Z=X[te];v=y[te];pre=y[tr]
 print(task,'train',min(days),len(set(days[tr])),sum(tr),pre.mean(),'test',min(days[te]),max(days),len(set(days[te])),sum(te),v.mean())
 base=np.repeat(pre.mean(),len(v));g=logistic(X[tr,:5],pre,Z[:,:5]);full=logistic(X[tr],pre,Z)
 ds=sorted(set(days[te]));delta=(v-g)**2-(v-full)**2
 for p in [base,g,full]:
  print(' bs',round(float(((p-v)**2).mean()),6),'range',np.round(np.quantile(p,[0,.1,.5,.9,1]),3))
 diff=[delta[days[te]==a].mean() for a in ds]
 sim=np.random.default_rng(195).choice(diff,(5000,len(diff)),replace=True).mean(axis=1)
 print('day reduction geom-full',np.round(np.mean(diff),6),np.round(np.quantile(sim,[.025,.975]),6),sum(d>0 for d in diff))
 ix=0
 for i in range(len(rr)):
  if te[i]:
   for k,z in zip(['prior','geometry','expanded'],[base,g,full]):rr[i][task+'_'+k]=round(z[ix],6)
   ix+=1
 for bucket in np.array_split(np.argsort(full,kind='stable'),4):
  print(task,'quartile',len(bucket),round(float(full[bucket].mean()),3),round(float(v[bucket].mean()),3))
 for label in ['support','resistance']:
  mask=Z[:,0]==(1 if label=='support'else 0)
  print(label,sum(mask),round(v[mask].mean(),3),round(((v[mask]-g[mask])**2).mean(),6),round(((v[mask]-full[mask])**2).mean(),6))
progress('Evaluating two frozen probability models',0,2);run('approach');progress('Evaluating held versus broken',1,2);run('defence')
with (D/'195J_DECEMBER_VALIDATION_25DEC.csv').open('x',newline='',encoding='utf-8-sig') as f:
 cols=list(rows[0])+[k+'_'+j for k in ['approach','defence']for j in ['prior','geometry','expanded']]
 w=csv.DictWriter(f,fieldnames=cols);w.writeheader();w.writerows([r for r in rows if r['session']>='2026-12-01'])
for label,v in [('all',rows),('support',[r for r in rows if r['side']=='support']),('res',[r for r in rows if r['side']=='resistance'])]:
 print(label,Counter(x['outcome'] for x in v),len(set(r['session'] for r in v)))
for g in ['all','UP','DOWN','day high','day low','OR high','OR low','swing high','swing low']:
 for hz in ['60','180']:
  sl='signed_level'+hz;sp='signed_print'+hz
  rr=[r for r in breaks if r[sl] and r['signed_level0'] and (g=='all' or g in (r['direction'],r['label']))]
  print(g,hz,len(rr),sum(float(r[sl])>0 for r in rr),sum(float(r[sp])>0 for r in rr),round(st.median(float(r[sp])for r in rr),2))
print('range',len(set(r['session'] for r in breaks)),breaks[0]['session'],breaks[-1]['session'])
print('zero gaps',Counter(r['outcome'] for r in rows if r['resolution_s']=='0'))
progress('Both validation tasks complete',2,2)
```

## 8. At-contact models and uncertainty

```python
import numpy as np,itertools
from collections import Counter,defaultdict
D=P('docs');px=P('research/books25dec/px')
def num(x,df=None):
 try:
  v=float(x)
  if math.isfinite(v):return v
 except:pass
 return df
def fmt(v):return round(float(v),5) if v!=None and math.isfinite(v) else ''
def reader(p):
 with p.open(encoding='utf-8-sig')as f:yield from csv.DictReader(f)
def sources():
 paths=sorted(px.glob('20*.npz'))
 for ix,path in enumerate(paths):
  with np.load(path,allow_pickle=False) as z:
   tag=path.stem; names=list(map(str,z['keys']));A=z['a'];age=z['age'];base=int(z['base'])
   assert len(names)==len(set(names)) and datetime.datetime.fromtimestamp(base,datetime.timezone(datetime.timedelta(hours=5,minutes=30))).strftime('%Y-%m-%d %H:%M:%S')==tag+' 09:00:00'
   data={}
   for j,name in enumerate(names):
    if not name.startswith('NIFTY|OPT|'):continue
    l,b,q,a,w=np.round(A[j].astype(float).T,2)
    ok=(age[j]==0)&(b>0)&(a>=b)&(q>0)&(w>0)&(a<=b*1.05)&np.isfinite(b+a+q+w)
    data[name]=(np.where(ok)[0],l,b,q,a,w)
   yield ix,tag,data,base

frozen=defaultdict(list)
for r in reader(D/'195E_FROZEN_OPTION_LEVEL_CONTACTS_25DEC.csv'):
 if r['outcome'] in ['broke','held'] and float(r['resolution_s'])>0:frozen[r['session']].append(r)
rows=[]
for ix,day,data,base in sources():
 progress('Read quotes at logged level encounters '+day,ix,46)
 for r in frozen[day]:
  sign=1 if r['side']=='support' else -1
  z=float(r['level']);w=float(r['width']);i=math.floor(float(r['level_epoch']))-base+int(r['contact_s'])
  T,l,b,q,a,u=data[r['key']];at=T.searchsorted(i)
  if at>=len(T) or T[at]!=i:continue
  # All covariates use only this snapshot and completed earlier seconds.
  ix0=T.searchsorted(i-12);W=T[ix0:at+1];x=at-ix0
  M=(a[W]+b[W])/2;sp=a[i]-b[i];level=sign*(M[-1]-z)/w
  near=sign*(M[-1]-M[-2])/w if x else 0
  rate=sign*(M[-1]-M[0])/w*10/max(1,i-W[0])
  rel=sp/w
  imb=sign*(q[i]-u[i])/(q[i]+u[i])
  before=sign*(q[W[0]]-u[W[0]])/(q[W[0]]+u[W[0]])
  top=q if sign==1 else u;opp=u if sign==1 else q
  g=lambda A:math.log(A[i]/max(1.,np.median(A[W])))
  rec={k:r[k]for k in ['session','key','level_epoch','book','row','side','label','level','width','contact_s','resolution_s','outcome']}
  rec.update(distance=fmt(level),spread=fmt(rel),queue=fmt(imb),queue_change=fmt(imb-before),speed=fmt(rate),step=fmt(near),stretch=fmt(sign*(l[i]-M[-1])/w),own=fmt(g(top)),opposite=fmt(g(opp)),old_imb=r['queue_imbalance'],expiry=r['expiry_day'],rr=r['rr'],source=r['source'])
  if rec['stretch']=='':rec['stretch']=0
  rows.append(rec)
print('read',len(rows),'skipped',sum(map(len,frozen.values()))-len(rows))
def x(r):
 d=float(r['distance']);s=float(r['spread']);h=float(r['queue'])
 return [d,s,int(r['side']=='support'),min(0,d),int(r['rr']=='PE'),int(r['expiry']),h,h*s,float(r['queue_change']),float(r['speed']),float(r['step']),float(r['stretch']),float(r['own']),float(r['opposite']),float(r['old_imb']),math.log(float(r['contact_s'])),int(r['source']=='swing'),int(r['source']=='prior'),int(r['source']=='opening')]
def logistic(X,y,Z):
 mu=X.mean(axis=0);scale=X.std(axis=0);scale[scale<1e-8]=1
 def norm(A):return np.c_[np.ones(len(A)),np.clip((A-mu)/scale,-5,5)]
 A=norm(X);B=norm(Z);b=np.zeros(A.shape[1]);I=np.diag([0]+[10.]*(len(b)-1))
 def p(C):return 1/(1+np.exp(-np.clip(C@b,-30,30)))
 for _ in range(30):
  h=p(A);step=np.linalg.solve((A.T*(h*(1-h)))@A+I,A.T@(h-y)+I@b)
  b-=step
  if np.max(abs(step))<1.e-7:break
 return p(B)

X=np.array([x(r) for r in rows]);y=np.array([int(r['outcome']=='held')for r in rows]);days=np.array([r['session'] for r in rows])
tr=days<'2026-12-01';te=~tr;ds=sorted(set(days[te]));v=y[te];print('training',sum(tr),y[tr].mean(),'evaluation',sum(te),v.mean(),'dates',len(ds))
print('prior',np.mean((v-y[tr].mean())**2))
for j,name in [(6,'location'),(8,'plus_queue'),(19,'expanded')]:
 z=logistic(X[tr,:j],y[tr],X[te,:j]);loss=(z-v)**2
 print(name,'BS',round(loss.mean(),6))
 if name=='location':G=loss
 else:
  diff=[(G-loss)[days[te]==a].mean()for a in ds];sim=np.random.default_rng(195).choice(diff,(5000,len(diff)),replace=True).mean(axis=1)
  print('improvement',round(np.mean(diff),6),np.round(np.quantile(sim,[.025,.975]),6),sum(d>0 for d in diff))
 ix=0
 for i,r in enumerate(rows):
  if te[i]:r[name]=round(z[ix],6);ix+=1
  else:r[name]=''
 if j in [6,19]:
  for bkt in np.array_split(np.argsort(z,kind='stable'),4):print('quartile',len(bkt),round(float(z[bkt].mean()),3),round(float(v[bkt].mean()),3))
 for flag,mask in [('support',X[te,2]==1),('resistance',X[te,2]==0),('middle',np.abs(X[te,0])<.5)]:
  print(flag,mask.sum(),round(v[mask].mean(),4),round(loss[mask].mean(),6))
with (D/'195K_AT_CONTACT_25DEC.csv').open('x',encoding='utf-8-sig',newline='')as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
progress('Scored held-out quote evidence at contact',46,46)
```

## 9. Whole-quantity checkpoints

```python
import numpy as np,itertools
from collections import Counter,defaultdict
D=P('docs');px=P('research/books25dec/px')
def num(x,df=None):
 try:
  v=float(x)
  if math.isfinite(v):return v
 except:pass
 return df
def fmt(v):return round(float(v),5) if v!=None and math.isfinite(v) else ''
def reader(p):
 with p.open(encoding='utf-8-sig')as f:yield from csv.DictReader(f)
def sources():
 paths=sorted(px.glob('20*.npz'))
 for ix,path in enumerate(paths):
  with np.load(path,allow_pickle=False) as z:
   tag=path.stem; names=list(map(str,z['keys']));A=z['a'];age=z['age'];base=int(z['base'])
   assert len(names)==len(set(names)) and datetime.datetime.fromtimestamp(base,datetime.timezone(datetime.timedelta(hours=5,minutes=30))).strftime('%Y-%m-%d %H:%M:%S')==tag+' 09:00:00'
   data={}
   for j,name in enumerate(names):
    if not name.startswith('NIFTY|OPT|'):continue
    l,b,q,a,w=np.round(A[j].astype(float).T,2)
    ok=(age[j]==0)&(b>0)&(a>=b)&(q>0)&(w>0)&(a<=b*1.05)&np.isfinite(b+a+q+w)
    data[name]=(np.where(ok)[0],l,b,q,a,w)
   yield ix,tag,data,base

def amounts(p,q,day,buy):
 v=p*q
 return 1.18*(20*math.ceil(q/(3510 if day<'2026-11-02' else 1755))+v*.0003563)+v*(.00003 if buy else .0015)

rr=defaultdict(list);audit=[]
for r in reader(D/'195G_ACCOUNT_FILLS_25DEC.csv'):rr[r['session']].append(r)
for ix,day,data,base in sources():
 progress('Verify whole-quantity checkpoints '+day,ix,46)
 for r in rr[day]:
  ti=float(r['t_in']);to=float(r['t_out']) if r['t_out'] else ti+float(r['hold_s'])
  T,l,b,bq,a,aq=data[r['key']]; t=T+base+1-ti
  p=float(r['paid_per_unit']);q=int(r['qty']);net=float(r['outcome_rs'])
  mask=(T>int(ti)-base)&(T<int(to)-base)&(bq[T]>=q)
  idx=T[mask];tt=t[mask];bb=b[idx];v=(bb-p)*q-amounts(p,q,day,True)-amounts(bb,q,day,False)
  z={k:r[k] for k in ('session','time_in','key','paid_per_unit','sold_per_unit','qty','basis','outcome_rs','reliable_subset')}
  z['first_size_s']=fmt(tt[0]) if len(tt)else '';z['min_size_net']=fmt(np.min(v)) if len(v)else '';z['max_size_net']=fmt(np.max(v))if len(v)else ''
  for hz in [15,30,60,120,300]:
   j=np.searchsorted(tt,hz,'right')-1
   valid=to-ti>=hz and j>=0 and tt[j]>=hz-3
   for name,val in [('time',tt[j]if valid else None),('net',v[j]if valid else None),('residual',net-v[j] if valid else None)]:
    z[name+'_'+str(hz)]=fmt(val)
  audit.append(z)
with (D/'195L_SIZE_CHECKPOINTS_25DEC.csv').open('x',encoding='utf-8-sig',newline='')as out:
 w=csv.DictWriter(out,fieldnames=list(audit[0]));w.writeheader();w.writerows(audit)
for hz in [15,30,60,120,300]:
 for red in [True,False]:
  k='net_'+str(hz);m='residual_'+str(hz)
  x=[r for r in audit if r['reliable_subset']=='1' and r[k]!=''and (r[k]<0)==red]
  print(hz,red,len(x),sum(float(r['outcome_rs'])>0 for r in x),sum(r[m]>0 for r in x),round(sum(r[m]for r in x)),round(st.median(r[m]*100/float(r['paid_per_unit'])/int(r['qty'])for r in x),2))
who=[r for r in audit if r['reliable_subset']=='1' and r['net_60']!='' and r['net_60']<0]
print('big winners',[(r['session'],r['time_in'],r['net_60'],r['outcome_rs'])for r in sorted(who,key=lambda t:-float(t['outcome_rs']))[:4]])
progress('All quantity checks complete',46,46)
```
