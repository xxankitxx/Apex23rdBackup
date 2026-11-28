"""Recorded-account and source-exit investigation. No data/production mutation.
Exit hypotheses are fixed here, evaluated on all observed source trades, not chosen per day.
This is sampled-quote, fixed-entry sensitivity, NOT a full strategy/account replay.
"""
from pathlib import Path
import sys,json,hashlib,math
import numpy as np
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from apex import config,fastlab as FL
OUT=ROOT/'research/audits/doc115_results';OUT.mkdir(exist_ok=True)
hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [ROOT/'apex/config.py',ROOT/'apex/engine/paper.py',ROOT/'apex/engine/conductor.py',ROOT/'apex/engine/trade_conviction.py',ROOT/'apex/static/app.js']}
rows=[];account=[];daily=[];datahash={}
for p in sorted((ROOT/'data/paper').glob('2026-*.json')):
 d=json.loads(p.read_text(encoding='utf-8'));day=p.stem;datahash[p.name]=hashlib.sha256(p.read_bytes()).hexdigest()
 for book in ('conductor','apex_edge','spot_orb45'):
  trades=d.get(book,{}).get('trades',[])
  if book=='conductor':daily.append(dict(day=day,n=len(trades),pnl=round(sum(t['pnl_rs'] for t in trades),2),capital=d.get(book,{}).get('capital')))
  for t in trades:
   e=t['entry'];w=t.get('weather_trig') or {};cv=t.get('conviction') or {}
   row=dict(day=day,book=book,src=t.get('src',book),key=t['key'],side=t['rr'],entry=e,exit=t['exit'],tin=t['t_in'],tout=t['t_out'],time=t['time_in'],time_out=t['time_out'],qty=t['qty'],pnl=t['pnl_rs'],ret=100*(t['exit']/e-1),peak=100*t.get('peak_pts',0)/e,why=t.get('why'),reason=t.get('reason'),w=w,cv=cv,hold=t.get('weather_hold',[]),delta_in=t.get('delta_in'),iv_in=t.get('iv_in'),iv_out=t.get('iv_out'))
   row.update(exit_bid=t.get('exit_bid'),exit_quote_age=t.get('exit_quote_age'))
   (account if book=='conductor' else rows).append(row)
 print('loaded',day,flush=True)
# Bid paths from raw dataset: match expiry/strike/side, preserve timestamps and quote ages.
allr=rows+account
for day in sorted(set(r['day'] for r in allr)):
 ps=sorted(Path(FL.DS).glob(day+'*.npz'))
 if not ps:continue
 parts=[]
 for p in ps:
   with np.load(p,allow_pickle=False) as z:
    if z['opt'].ndim==4 and len(z['t']):
     parts.append({k:z[k] for k in ('t','opt','age','strikes','expiry','fut','fa')})
 for r in (x for x in allr if x['day']==day):
  pieces=[]
  for z in parts:
   if str(z['expiry'])!=r['key'].split('|')[2]:continue
   kk=np.flatnonzero(z['strikes']==float(r['key'].split('|')[3]));side=0 if r['side']=='CE' else 1
   if not len(kk):continue
   j=int(kk[0]);m=(z['t']>=r['tin'])&(z['t']<=r['tout'])
   pieces.extend(zip(z['t'][m],z['opt'][m,j,side,0],z['age'][m,j,side],z['fut'][m,0],z['fut'][m,1],z['fa'][m,0]))
  # Include the recorded exit quote at its exact fractional timestamp so the
  # last subsecond target touch is not silently censored by the one-second grid.
  if r.get('exit_bid') and r.get('exit_quote_age') is not None and r['exit_quote_age']<=1.5:
   pieces.append((r['tout'],r['exit_bid'],r['exit_quote_age'],np.nan,np.nan,np.nan))
  pieces.sort();valid=[x for x in pieces if np.isfinite(x[1]) and x[1]>0 and np.isfinite(x[2]) and x[2]<=1.5]
  if not valid:r['path_status']='no fresh bid samples';continue
  a=np.array(valid);ts,bid,age=a[:,0],a[:,1],a[:,2];ret=100*(bid/r['entry']-1);pk=np.maximum.accumulate(ret)
  r['path_status']='sampled';r['bid_peak']=float(max(ret));r['time_to_peak_s']=float(ts[np.argmax(ret)]-r['tin']);r['fresh_samples']=len(ts)
  r['path_max_gap_s']=float(max(np.diff(ts))) if len(ts)>1 else None
  # Two transparent alternatives: raw BE10/2 and thesis-confirmed BE10/2.
  # Underlying confirmation uses the same futures quote domain, only fresh quotes.
  fm=(a[:,3]+a[:,4])/2;fmvalid=np.isfinite(fm)&(a[:,5]<=1.5)&(a[:,3]>0)&(a[:,4]>=a[:,3]);first=np.flatnonzero(fmvalid)
  d=1 if r['side']=='CE' else -1
  for name in ('be10_2','be10_2_thesis'):
   hit=(pk>=10)&(ret<=2)
   if name.endswith('thesis'):
    hit &= fmvalid & (((fm-fm[first[0]])*d<=0) if len(first) else False)
   ix=np.flatnonzero(hit)
   ex=r['exit'];ot=r['tout'];reason='original'
   if len(ix):
    k=ix[0];later=np.flatnonzero((ts>ts[k]) & ((ts-age)>ts[k]))
    if len(later):j=later[0];ex=float(bid[j]);ot=float(ts[j]);reason=name
   r[name]=dict(exit=ex,tout=ot,ret=100*(ex/r['entry']-1),reason=reason)
 print('paths',day,flush=True)
def calibration(rs):
 out={}
 for target in (10,20,30):
  v=[r for r in rs if r['cv'].get('p_'+str(target)) is not None and 'bid_peak' in r]
  if not v:continue
  pred=np.array([r['cv']['p_'+str(target)]/100 for r in v]);y=np.array([r['bid_peak']>=target for r in v])
  out[str(target)]=dict(n=len(v),predicted=float(pred.mean()),observed=float(y.mean()),brier=float(np.mean((pred-y)**2)))
 return out
def sensitivity(rs):
 out={}
 for name in ('baseline','be10_2','be10_2_thesis'):
  cap=100000.;last=None;pnl=0;days=[];clipped=rescued=0
  for r in sorted(rs,key=lambda x:(x['day'],x['tin'])):
   if last!=r['day']:
    if last:days.append(dict(day=last,net=round(cap-100000,2)))
    cap=100000.;last=r['day']
   ex=r.get(name,{}).get('exit',r['exit']);qty=int(cap//(65*r['entry']))*65
   cap=round(cap+qty*(ex-r['entry'])-.005*qty*r['entry'],2)
   clipped+=int(r['exit']>r['entry'] and ex<r['exit']-.001)
   rescued+=int(r['exit']<r['entry'] and ex>=r['entry'])
  if last:days.append(dict(day=last,net=round(cap-100000,2)))
  out[name]=dict(net=round(sum(x['net'] for x in days),2),days=days,clipped_winners=clipped,rescued_losses=rescued)
 return out
summary=dict(daily=daily,calibration_all=calibration(account),calibration_recent=calibration([r for r in account if r['day']>='2026-11-25']),calibration_super=calibration([r for r in account if r['cv'].get('tier')=='SUPER-RUNNER']),sensitivity={})
for book in ('apex_edge','spot_orb45'):
 for phase,test in [('through26',lambda r:r['day']<='2026-11-26'),('27',lambda r:r['day']=='2026-11-27')]:
  summary['sensitivity'][book+'_'+phase]=sensitivity([r for r in rows if r['book']==book and test(r)])
summary['conductor27']=sensitivity([r for r in account if r['day']=='2026-11-27'])
out=dict(hashes_before=hashes,data_hashes=datahash,summary=summary,source_trades=rows,account_trades=account)
(OUT/'audit.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
print(json.dumps(summary,indent=2),flush=True)
