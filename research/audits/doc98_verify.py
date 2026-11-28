"""Independent read-only review of docs 96/97; writes only doc98_results."""
import contextlib
import gzip
import hashlib
import io
import json
import re
from pathlib import Path
from types import SimpleNamespace as NS
import numpy as np
from apex import config
from apex.engine import conductor as C
from apex.engine.voice import Voice
from apex.engine.council import c20_9s, c20_9t, c20_9y, adv_expand
from research.audits.audit_user_rules_replay import replay_session
from research.audits.test_day23_causal_fixes import evaluate_day_23_filtered

OUT=Path('research/audits/doc98_results'); OUT.mkdir(exist_ok=True)
day='2026-11-23'
data=json.loads(Path(f'data/paper/{day}.json').read_text(encoding='utf-8'))
trades=data['conductor']['trades']
out={}
buf=io.StringIO()
with contextlib.redirect_stdout(buf): evaluate_day_23_filtered()
(OUT/'gemini_filtered_script.txt').write_text(buf.getvalue(),encoding='utf-8')
aei_times={'10:16:25','11:03:06','11:20:56','11:24:54','12:33:46','12:41:34','12:46:23','12:52:31','13:08:55'}
ce_times={'11:08:16','12:12:24','13:29:13','14:21:55'}
dropped=[t for t in trades if (t['src']=='adv_expand' and t['time_in'] in aei_times) or (t['src'].startswith('c20_') and t['rr']=='CE' and t['time_in'] in ce_times)]
kept=[t for t in trades if t not in dropped]
out['deletion_diagnostic']=replay_session(day,kept)
out['dropped']=[{k:t.get(k) for k in ('time_in','src','key','spot_in','why','pnl_pts','pnl_rs')} for t in dropped]
out['drop_counts']={'wins':sum(t['pnl_rs']>0 for t in dropped),'losses':sum(t['pnl_rs']<0 for t in dropped),'scratch':sum(t['pnl_rs']==0 for t in dropped),'recorded_pnl':sum(t['pnl_rs'] for t in dropped)}
out['recorded_conductor']={'trades':len(trades),'capital':data['conductor']['capital'],'sum_pnl':sum(t['pnl_rs'] for t in trades)}
out['class_inherits_counter_range']={n:issubclass(s,c20_9y._YMixin) for n,s in [('c20_9y',c20_9y.Strategy),('c20_9s',c20_9s.Strategy),('c20_9t',c20_9t.Strategy)]}
cb=NS(p={},trades=[])
c=C.Conductor(day,list(config.VARIANTS))
pe={'expiry':day,'rr':'PE','weather_trig':{}}
out['admission']={}
for name,hist in [('dd',[dict(capital_after=79000,pnl_rs=-21000,t_out=900)]),('pause',[dict(capital_after=95000,pnl_rs=-5000,t_out=700),dict(capital_after=90000,pnl_rs=-5000,t_out=900)]),('peak',[dict(capital_after=160000,pnl_rs=60000,t_out=700),dict(capital_after=120000,pnl_rs=-40000,t_out=900)])]:
 cb.trades=hist
 out['admission'][name]=c.admit({'book':'adv_expand'},pe,cb,{}, {'now_s':1000})
out['normal_c20']=C.regime_admit(day,{'book':'c20_9y'},dict(pe,expiry='2026-12-01'))
out['expiry_expansion']=C.regime_admit(day,{'book':'adv_expand'},pe)
eng=NS(conductor=NS(day=day,name=C.BOOK,members=[{'book':'adv_expand'}]),dte0=False,_council_ad={'adv_expand':NS(strat=object(),D=NS(dte0=False))})
out['normal_expansion_voice_lead']=Voice()._lead(eng)[0]
out['parameters']={'P':adv_expand.P,'NORM':adv_expand.NORM,'EXP':adv_expand.EXP}
old=json.loads(Path('research/audits/all_26_days_audit.json').read_text())
out['doc97_artifact_totals']={k:v for k,v in old.items() if k!='days'}
out['doc97_actual_sum_points']=sum(x['pnl_pts'] for x in old['days'])
baseline=[]
for p in sorted(Path('data/paper').glob('2026-*.json')):
 d=json.loads(p.read_text(encoding='utf-8')); ts=d.get('conductor',{}).get('trades',[])
 if ts:
  r=replay_session(p.stem,ts); r.pop('trades'); baseline.append(r)
out['conductor_days']=baseline
out['conductor_baseline_totals']={k:sum(d[k] for d in baseline) for k in ('trades_count','wins','losses','scratches','net_pnl_rs')}
out['expiry_by_recorded_contract']={p.stem:json.loads(p.read_text()).get('expiry') for p in sorted(Path('data/research/ds_v2').glob('2026-*.manifest.json')) if '.p' not in p.name}
# Source snapshots and hashes; no secret or account configuration copied.
files=['apex/engine/conductor.py','apex/engine/council/c20_9y.py','apex/engine/council/c20_9x.py','apex/engine/council/adv_expand.py','apex/engine/trade_conviction.py','apex/engine/voice.py','apex/conductor/account_sim.py','apex/engine/paper.py','apex/engine_main.py','apex/gateway.py','apex/static/app.js','research/audits/test_day23_causal_fixes.py','research/audits/test_collateral_damage.py','research/audits/deep_audit_26_days.py']
out['source_hashes']={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in files}
(OUT/'verification.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
print(json.dumps({k:out[k] for k in ['recorded_conductor','drop_counts','class_inherits_counter_range','admission','normal_c20','expiry_expansion','normal_expansion_voice_lead','conductor_baseline_totals','doc97_actual_sum_points']},indent=2),flush=True)
# Recover spot history directly from the recorded packets. This checks range claims;
# it is not represented as a full current-engine counterfactual replay.
topen=int(trades[0]['t_in']//86400)*86400+13500
spot=np.full(22501,np.nan)
last=None; nxt=0; n=0
for path in sorted(Path('data/ticks').glob(day+'*.jsonl.gz')):
 with gzip.open(path,'rt',encoding='utf-8') as f:
  for line in f:
   if '4.1!NIFTY 50' not in line: continue
   r=json.loads(line); pkt=r.get('d')
   if r.get('k')!='p' or not isinstance(pkt,list) or pkt[0]!='4.1!NIFTY 50': continue
   ts=float(r['t'])/1e9; idx=int(ts-topen)
   if idx<0: continue
   while nxt<=min(idx,22500):
    if last is not None: spot[nxt]=last
    nxt+=1
   try: px=float(pkt[2])
   except (ValueError,TypeError,IndexError):continue
   if px>0: last=px; n+=1
while nxt<len(spot):
 if last is not None: spot[nxt]=last
 nxt+=1
checks=[]
for t in trades:
 if not t['src'].startswith('c20_') or t['rr']!='CE': continue
 i=int(t.get('trigger_t',t['t_in'])-topen)
 hist=spot[:i+1]; hist=hist[np.isfinite(hist)]
 if not len(hist): continue
 hi,lo,cur=map(float,(hist.max(),hist.min(),hist[-1])); fraction=(cur-lo)/(hi-lo) if hi>lo else .5
 checks.append({'time_in':t['time_in'],'src':t['src'],'trigger_row':i,'spot_recorded_entry':t['spot_in'],'causal_sampled_spot':cur,'high_so_far':hi,'low_so_far':lo,'fraction':fraction,'range_condition':fraction<.12 and hi-lo>=60,'class_has_veto':issubclass({'c20_9y':c20_9y.Strategy,'c20_9s':c20_9s.Strategy,'c20_9t':c20_9t.Strategy}[t['src']],c20_9y._YMixin),'pnl_rs':t['pnl_rs'],'claimed_deleted':t['time_in'] in ce_times})
np.savez_compressed(OUT/'spot_23nov.npz',spot=spot,topen=topen)
(OUT/'causal_range_checks.json').write_text(json.dumps({'spot_packets':n,'checks':checks},indent=2),encoding='utf-8')
print(json.dumps(checks,indent=2),flush=True)
