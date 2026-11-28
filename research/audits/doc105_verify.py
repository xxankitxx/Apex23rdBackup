"""Independent verification of Gemini docs 99-104. Review artifacts only."""
import contextlib, hashlib, io, json, re
from pathlib import Path
from types import SimpleNamespace as NS
import numpy as np
from apex import config
from apex.engine import conductor as C
from apex.engine.council import adv_expand as A
from apex.engine.trade_conviction import compute_trade_conviction as cv
from apex.engine.voice import Voice
from apex.engine.weather import _sg

OUT=Path('research/audits/doc105_results'); OUT.mkdir(exist_ok=True)
out={}
doc=Path('docs/104_CHATGPT_AUDIT_HANDOFF_VERIFIED_DATA_AND_CODE_CHANGES.md').read_text(encoding='utf-8')
claimed=re.findall(r'`([^`]+\.\w+)`: `([a-f0-9]{64})`',doc)
out['doc104_hash_checks']=[dict(file=p,claimed=h,actual=hashlib.sha256(Path(p).read_bytes()).hexdigest(),match=hashlib.sha256(Path(p).read_bytes()).hexdigest()==h) for p,h in claimed]
for name in ['simulate_adv_expand_pillar1','verify_master_zero_loss','run_loops_1_to_3']:
 src=Path(f'research/audits/{name}.py').read_text(encoding='utf-8')
 src=src.replace('research/audits/zero_loss_master_cache.json',str(OUT/'zero_loss_master_cache.json').replace('\\','/'))
 buf=io.StringIO(); ns={'__name__':'__main__'}
 with contextlib.redirect_stdout(buf): exec(compile(src,name+'.py','exec'),ns)
 (OUT/f'{name}.txt').write_text(buf.getvalue(),encoding='utf-8')
 if name=='verify_master_zero_loss': out['oracle_summary']={'pnl':ns['tot_pnl'],'trades':ns['tot_trades'],'wins':ns['tot_wins'],'losses':ns['tot_losses'],'days':len(ns['session_results'])}
 if name=='run_loops_1_to_3':
  out['loops']={f'loop{k}':{'pnl':ns[f'l{k}_tot_pnl'],'green':len(ns[f'l{k}_wins']),'red':len(ns[f'l{k}_losses']),'flat':len(ns[f'l{k}_flat'])} for k in (1,2,3)}
 if name=='simulate_adv_expand_pillar1': out['pillar1_recorded_ledger']={'pnl':ns['tot_pnl'],'trades':len(ns['admitted']),'wins':ns['w_cnt'],'losses':ns['l_cnt'],'refused':len(ns['refused']),'refused_recorded_pnl':sum(t[6] for t in ns['refused'])}

day='2026-11-23'; co=C.Conductor(day,list(config.VARIANTS)); cb=NS(p={},trades=[])
pe=dict(expiry=day,key=f'NIFTY|OPT|{day}|25900|CE',rr='CE',weather_trig={})
out['main_loss_gates']={}
for name,hist in [('dd',[dict(capital_after=79000,pnl_rs=-21000,t_out=900)]),('pause',[dict(capital_after=95000,pnl_rs=-5000,t_out=700),dict(capital_after=90000,pnl_rs=-5000,t_out=900)]),('peak',[dict(capital_after=160000,pnl_rs=60000,t_out=700),dict(capital_after=120000,pnl_rs=-40000,t_out=900)])]:
 cb.trades=hist; out['main_loss_gates'][name]=co.admit({'book':'adv_expand'},pe,cb,{}, {'now_s':1000})
out['vwap_gate_cases']={}
for side,z in [('CE',-3),('CE',3),('PE',-3),('PE',3)]:
 out['vwap_gate_cases'][f'{side}_{z}']=C.regime_admit(day,{'book':'adv_expand'},dict(pe,rr=side,weather_trig={'vwap_z':z}))
out['weather_fallback']=C.regime_admit(day,{'book':'adv_expand'},dict(pe,weather={'vwap_z':-3}))
out['direction_transform']={'raw_minus3_CE':_sg(-3,1),'raw_minus3_PE':_sg(-3,-1),'raw_plus3_CE':_sg(3,1),'raw_plus3_PE':_sg(3,-1)}
eng=NS(conductor=NS(day=day,name=C.BOOK,members=[{'book':'adv_expand'}]),dte0=False,_council_ad={'adv_expand':NS(strat=object(),D=NS(dte0=False))})
out['normal_expansion_voice_lead']=Voice()._lead(eng)[0]
ctx={'spot':25000,'spot_hi':25050,'spot_lo':24950,'regime':{'state':'NORMAL'},'pb':{'rng':25}}
opt={'ltp':100,'delta':.5,'rr':'PE','strike':25000}
out['PE_flow']={}
for flow in (-.8,.8):
 r=cv(dict(ctx,edge={'fut_tot_imb':flow}),opt,'adv_expand','probe')
 out['PE_flow'][str(flow)]={k:r[k] for k in ('score','p_10','p_20','p_30')}
r=cv({'spot':25000,'spot_hi':26500,'spot_lo':24000,'pb':{'rng':80},'pressure':{'fut_ofi':.9,'bid_depth':90,'ask_depth':10},'regime':{'state':'TREND'}},dict(opt,rr='CE'),'adv_expand','probe')
out['rounded_probability_order']={k:r[k] for k in ('score','p_10','p_20','p_30')}
out['holding_plan']=r['explanation']['holding_plan']
try: cv(ctx,dict(opt,delta=1000000),'adv_expand','probe'); out['extreme_delta']='no error'
except Exception as e: out['extreme_delta']=type(e).__name__+': '+str(e)
out['runner_timeout']={}
for normal in (True,False):
 s=A.Strategy(); s.x=dict(A.NORM if normal else A.EXP); s.fnow=25000; s.best=None
 pos={'rr':'CE','j':0,'entry':100.,'peak_bid':130.,'i_in':0}
 i=s.x['hold']+1; bid=118. if normal else 116.
 out['runner_timeout']['normal' if normal else 'expiry']={'held_s':i,'peak_return':.3,'current_return':bid/100-1,'result':s._exit(i,NS(bid=np.full((i+1,1),bid)),pos)}
out['parameters']={'P':A.P,'NORM':A.NORM,'EXP':A.EXP}
d=json.loads(Path(f'data/paper/{day}.json').read_text(encoding='utf-8')); ts=d['adv_expand']['trades']
out['early_expansion_trade']={k:ts[0].get(k) for k in ('time_in','time_out','why','entry','exit','pnl_rs','reason')}
out['early_expansion_trade']['vwap_z']=ts[0].get('weather_trig',{}).get('vwap_z')
out['retained_below_current_AEI']=[]
for t in ts:
 w=t.get('weather_trig') or {}; vz=w.get('vwap_z'); side=t.get('rr'); m=re.search(r'AEI (\d+)',t.get('why',''))
 if side=='CE' and vz is not None and vz < -2: continue
 if m and int(m[1])<A.P['AEI_THRESH']:
  out['retained_below_current_AEI'].append({k:t.get(k) for k in ('time_in','why','pnl_rs')})
out['morning_rule_blocks']=[]
for line in Path(f'data/paper/conductor_{day}.jsonl').read_text(encoding='utf-8').splitlines():
 r=json.loads(line)
 if r.get('time')=='09:20:06':out['morning_rule_blocks'].append(r)
out['early_PE_research_filter_rejects']=ts[0].get('rr')=='PE' and (ts[0].get('weather_trig') or {}).get('vwap_z',0)>2
files=['apex/engine/conductor.py','apex/engine/council/adv_expand.py','apex/engine/trade_conviction.py','apex/engine/voice.py','apex/static/app.js','apex/engine/weather4.py','research/audits/verify_master_zero_loss.py','research/audits/simulate_adv_expand_pillar1.py']
out['source_hashes']={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in files}
(OUT/'verification.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
print(json.dumps(out,indent=2),flush=True)
