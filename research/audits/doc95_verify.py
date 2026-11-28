"""Independent verification of docs 93/94. Writes review artifacts only."""
import json
import hashlib
from pathlib import Path
from types import SimpleNamespace as NS
import pandas as pd
from apex import config, fastlab as FL
from apex.engine import conductor as C, rules
from apex.engine.council import adv_expand as A
from apex.engine.trade_conviction import compute_trade_conviction
from research.council.run_parallel_grid import step_session

OUT=Path('research/audits/doc95_results')

def main():
    OUT.mkdir(exist_ok=True)
    # Run the same adapter-boundary diagnostic without overwriting doc92 artifacts.
    src=Path('research/audits/doc92_integration.py').read_text(encoding='utf-8')
    exec(compile(src.replace('doc92_results/integration.json','doc95_results/integration.json'),'doc92_integration.py','exec'),{})
    co=C.Conductor('2026-11-24',list(config.VARIANTS))
    cb=NS(p={'regime_mode':True},trades=[])
    pe=dict(expiry='2026-12-01',rr='CE',weather_trig={})
    out={'normal_expansion':co.admit({'book':'adv_expand'},pe,cb,{}, {'now_s':1000}),
         'expiry_expansion':C.regime_admit('2026-11-24',{'book':'adv_expand'},dict(pe,expiry='2026-11-24'))}
    cb.trades=[dict(capital_after=70000,pnl_rs=-30000,rr='CE',t_out=900)]
    out['main_dd']=co.admit({'book':'t28_fill'},pe,cb,{}, {'now_s':1000})
    cb.trades=[dict(capital_after=95000,pnl_rs=-5000,rr='CE',t_out=700),dict(capital_after=90000,pnl_rs=-5000,rr='CE',t_out=900)]
    out['same_side_pause']=co.admit({'book':'adv_expand'},pe,cb,{}, {'now_s':1000})
    out['after_15_minutes']=co.admit({'book':'adv_expand'},pe,cb,{}, {'now_s':1801})
    out['expiry_guard']=rules.check_rule('R-032',{'dte':0,'breadth_dir':.2,'fmv300':-20},{},None)
    out['normal_guard']=rules.check_rule('R-032',{'dte':1,'breadth_dir':.2,'fmv300':-20},{},None)
    out['live_exit_parameters']=dict(A.NORM)
    out['expansion_ui_plan']=compute_trade_conviction({'spot':25000},dict(ltp=100,delta=.55,rr='CE',strike=25000),NS(name='adv_expand'),'audit')['explanation']['holding_plan']
    rows={name:[] for name in ('baseline','selected')}; trades={name:[] for name in rows}
    for day in FL.days():
        D=FL.load_day(day)
        if D.dte0: continue
        L=FL.live_day(D)
        for name,params,pause,dd in [('baseline',{'be':.12,'gb':.22,'keep':.55},0,None),('selected',{'be':.09,'gb':.20,'keep':.55},900,.20)]:
            r=step_session(D,L,params,pause,dd)
            rows[name].append(r['day_summary']); trades[name].extend(r['trades'])
        print(day,rows['selected'][-1],flush=True)
    out['replays']={}
    for name in rows:
        ds=pd.DataFrame(rows[name]); ts=pd.DataFrame(trades[name])
        ds.to_csv(OUT/f'{name}_days.csv',index=False); ts.to_csv(OUT/f'{name}_trades.csv',index=False)
        out['replays'][name]={'trades':len(ts),'wins':int((ts.pnl_pts>0).sum()),'losses':int((ts.pnl_pts<0).sum()),'gross':float(ds.day_pnl.sum()),'posthoc_50bp':float(ds.day_pnl.sum()-(ts.e*ts.qty*.005).sum()),'worst':float(ds.day_pnl.min()),'green':int((ds.day_pnl>0).sum()),'red':int((ds.day_pnl<0).sum()),'flat':int((ds.trades==0).sum())}
    files=['apex/engine/conductor.py','apex/engine/council/adv_expand.py','apex/engine/council/__init__.py','apex/engine/trade_conviction.py','apex/engine/rules.py','research/council/run_parallel_grid.py']
    out['hashes']={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in files}
    (OUT/'verification.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
    print(json.dumps(out,indent=2),flush=True)

if __name__=='__main__': main()
