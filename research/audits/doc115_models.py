"""Entry-only research model; no active model or trading policy is installed.
Chronological experiment on saved-source outcomes (before original exit).
Dates 25-27 were already inspected: temporal split, not untouched validation.
"""
import json,sys,math
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from apex.engine.premium_plan import required_move,premium_plan
O=R/'research/audits/doc115_results';a=json.loads((O/'audit.json').read_text())
rs=[r for r in a['source_trades'] if 'bid_peak' in r]
names=['required20_over_range15','iv_drain_over_premium','breadth60','premium_response','vwap_aligned','efficiency_hour','is_orb']
def features(r):
 w=r['w'];e=r['entry'];d=abs(w.get('delta') or 0)
 q=required_move(e,e-(e*(w.get('spread_pct') or 0)/100),d,w.get('gamma'),w.get('theta_min'),w.get('vega'),20)
 def f(k):
  v=w.get(k);return float(v) if isinstance(v,(int,float)) and math.isfinite(v) else np.nan
 return [q/f('range15') if q is not None and f('range15')>0 else np.nan,
         -f('vega')*f('atm_iv_chg5')/e,f('breadth60_dir'),f('prem_resp1'),f('vwap_z'),f('er60'),float(r['book']=='spot_orb45')]
X=np.array([features(r) for r in rs]);y=np.array([r['bid_peak']>=20 for r in rs],float)
tr=np.array([r['day']<'2026-11-25' for r in rs]);med=np.nanmedian(X[tr],axis=0);med=np.nan_to_num(med)
miss=~np.isfinite(X);X=np.where(miss,med,X);mean=X[tr].mean(0);sd=np.maximum(X[tr].std(0),.05)
Z=np.c_[np.ones(len(X)),np.clip((X-mean)/sd,-5,5),miss.astype(float)]
b=np.zeros(Z.shape[1]);prior=(y[tr].sum()+1)/(tr.sum()+2);b[0]=math.log(prior/(1-prior));ridge=np.eye(len(b))*5;ridge[0,0]=0.01
for _ in range(40):
 p=1/(1+np.exp(-np.clip(Z[tr]@b,-30,30)))
 grad=Z[tr].T@(p-y[tr])+ridge@b;h=(Z[tr].T*(p*(1-p)))@Z[tr]+ridge
 step=np.linalg.solve(h,grad);b-=step
 if np.linalg.norm(step)<1e-7:break
p=1/(1+np.exp(-np.clip(Z@b,-30,30)))
book_prior={book:(sum(y[j] for j,r in enumerate(rs) if tr[j] and r['book']==book)+1)/(sum(tr[j] and r['book']==book for j,r in enumerate(rs))+2) for book in ('apex_edge','spot_orb45')}
bp=np.array([book_prior[r['book']] for r in rs])
def metrics(mask):
 return dict(n=int(mask.sum()),hits=int(y[mask].sum()),mean_prediction=float(p[mask].mean()),brier=float(np.mean((p[mask]-y[mask])**2)),constant_prior_brier=float(np.mean((prior-y[mask])**2)),book_prior_brier=float(np.mean((bp[mask]-y[mask])**2)))
groups={}
for name,mask in [('runner20',y==1),('loss',np.array([r['ret']<0 for r in rs])),('small_winner',np.array([0<r['ret']<10 for r in rs]))]:
 groups[name]=dict(n=int(mask.sum()),feature_medians={k:float(np.median(X[mask,j])) for j,k in enumerate(names)},note='Descriptive, overlapping runner/loss groups possible; missing values training-median imputed')
details=[]
for r in a['account_trades']:
 if r['day']!='2026-11-27':continue
 w=r['w'];opt={k:w.get(k) for k in ('delta','gamma','theta_min','vega')};opt['bid']=r['entry']*(1-(w.get('spread_pct') or 0)/100)
 pl=premium_plan({'weather_trig':w},opt,r['entry'])
 details.append(dict(time=r['time'],source=r['src'],scenario=pl,exit_attribution=r['hold'][-1] if r['hold'] else None))
out=dict(feature_coverage={k:{'train_valid':int((~miss[tr,j]).sum()),'test_valid':int((~miss[~tr,j]).sum())} for j,k in enumerate(names)},features=names,train_end='2026-11-23',event='fresh sampled bid reaches +20% before recorded source exit',train=metrics(tr),temporal_test=metrics(~tr),prior=prior,coefficients=b.tolist(),median=med.tolist(),mean=mean.tolist(),scale=sd.tolist(),groups=groups,nov27=details,predictions=[dict(day=r['day'],book=r['book'],time=r['time'],p=float(prob),hit=bool(label)) for r,prob,label in zip(rs,p,y)])
(O/'models.json').write_text(json.dumps(out,indent=2))
print(json.dumps({k:out[k] for k in ('train','temporal_test','prior','groups')},indent=2))
