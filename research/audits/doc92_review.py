"""Read-only production review; outputs only to research/audits/doc92_results.
Standalone FastLab results are NOT full Conductor results or fee-net profit.
"""
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import pandas as pd
from apex import config, fastlab as FL
from apex.engine import conductor as C, rules
from apex.engine.council import adv_expand as A
from apex.engine.trade_conviction import compute_trade_conviction

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'research/audits/doc92_results'

def summarize(df):
    return dict(trades=len(df), wins=int((df.x > df.e).sum()),
                losses=int((df.x < df.e).sum()), points=float((df.x-df.e).sum()))

def main():
    OUT.mkdir(exist_ok=True)
    out = {}
    co = C.Conductor('2026-11-24', list(config.VARIANTS))
    tr = dict(expiry='2026-12-01', rr='CE', weather_trig={})
    closed = [dict(capital_after=70000, pnl_rs=-30000, rr='CE', t_out=100)]
    cb = SimpleNamespace(p={'regime_mode': True}, trades=closed)
    out['routing'] = {
        'normal_expansion': co.admit({'book':'adv_expand'}, tr, cb, {}, {'now_s':200}),
        'expiry_expansion': C.regime_admit('2026-11-24', {'book':'adv_expand'}, dict(tr, expiry='2026-11-24')),
        'live_t28_after_30pct_loss': co.admit({'book':'t28_fill'}, tr, cb, {}, {'now_s':200}),
        'helper_with_same_history': C.regime_admit('2026-11-24', {'book':'t28_fill'}, tr, closed=closed, now_s=200),
    }
    reg = json.loads((ROOT/'apex/rules/register.json').read_text())
    rows = reg if isinstance(reg,list) else reg['rules']
    rule = next(r for r in rows if r['id']=='R-032')
    out['guard_expiry_scope'] = rules.composite(rule, {'breadth_dir':.2,'fmv300':-20,'dte':0})
    s=A.Strategy(); s.x=A.NORM; s.best=None; s.fnow=25000; s.last_exit=-1
    feed=SimpleNamespace(bid=np.full((3,1),102.5))
    pos=dict(rr='CE',j=0,entry=100.,peak_bid=115.,i_in=0)
    out['expansion_floor']={'display':s._floor(100,.15,False), 'action_at_102_5':s._exit(1,feed,pos)}
    for name,bid in [('infinite_bid',float('inf')),('out_of_bounds',100.)]:
        ss=A.Strategy(); ss.x=A.NORM; ss.best=None; ss.fnow=25000
        pp=dict(rr='CE',j=0,entry=100.,peak_bid=100.,i_in=0)
        try:
            action=ss._exit(4 if name=='out_of_bounds' else 0,SimpleNamespace(bid=np.array([[bid]])),pp)
            peak=pp['peak_bid']
            out[name]={'action':action, 'peak':peak if np.isfinite(peak) else str(peak)}
        except Exception as exc:
            out[name]={'exception':type(exc).__name__,'message':str(exc)}
    cv=compute_trade_conviction({'spot':25000}, {'ltp':100,'delta':.55,'rr':'CE','strike':25000},None,'audit')
    out['conviction_missing_inputs']=cv
    old=json.loads((ROOT/'data/research/shadow_review_20nov/comparison.json').read_text())
    hashes=old.get('paper_sha256',{})
    out['original_paper_hash_check']={}
    for name,h in hashes.items():
        p=ROOT/'data/paper'/name
        if not p.exists(): p=ROOT/'data/paper'/f'{name}.json'
        out['original_paper_hash_check'][name]=p.exists() and hashlib.sha256(p.read_bytes()).hexdigest()==h
    for fn in ['fresh_daily_1lakh_compounding.csv','upgraded_fresh_1lakh_compounding.csv','system_200agents_fresh1lakh.csv']:
        df=pd.read_csv(ROOT/'research/council'/fn)
        out[fn]={'profit':float(df.day_pnl_rs.sum()),'worst':float(df.day_pnl_rs.min()),'green':int((df.day_pnl_rs>0).sum()),'trades':int(df.trades.sum()),'wins':int(df.w.sum()),'losses':int(df.l.sum()),'normal_profit':float(df.loc[df.type=='NORMAL','day_pnl_rs'].sum()),'expiry_profit':float(df.loc[df.type=='EXPIRY','day_pnl_rs'].sum())}
    ep=pd.read_csv(ROOT/'research/council/unified_atm_expansion_episodes.csv')
    bases=[]
    def sec(t):
        h,m,s=map(int,t.split(':')); return (h-9)*3600+(m-15)*60+s
    for day in sorted(ep.day.unique()):
        p=ROOT/f'data/paper/trades_{day}.csv'
        if p.exists():
            b=pd.read_csv(p); b['day']=day
            b['i_in']=b.time_in.map(sec); b['i_out']=b.time_out.map(sec)
            b['trapped']=False
            for e in ep[ep.day==day].itertuples():
                b.loc[(b.rr!=e.side)&(b.i_in>=e.t_start_s-180)&(b.i_in<=e.t_peak_s),'trapped']=True
            bases.append(b)
    base=pd.concat(bases,ignore_index=True)
    out['oracle_filter']={'baseline_count':len(base),'removed':int(base.trapped.sum()),'removed_winners':int(((base.exit>base.entry)&base.trapped).sum()),'baseline_points':float((base.exit-base.entry).sum()),'remaining_points':float((base.loc[~base.trapped,'exit']-base.loc[~base.trapped,'entry']).sum())}
    kept=base[~base.trapped]
    alltr=[]; overlaps=[]; dayrows=[]
    for day in FL.days():
        D=FL.load_day(day)
        if D.dte0: continue
        L=FL.live_day(D)
        trades=FL.play(D,L,'adv_expand')
        alltr.extend(trades)
        seq=[dict(t,src='adv') for t in trades]
        for t in kept[kept.day==day].itertuples():
            seq.append(dict(i_in=t.i_in,i_out=t.i_out,e=t.entry,x=t.exit,src='old_csv'))
        seq.sort(key=lambda t:t['i_in'])
        cap=100000.; busy=-1; accepted=0
        for t in seq:
            if t['i_in']<busy:
                overlaps.append(dict(day=day,i_in=t['i_in'],busy_until=busy,src=t['src']))
                continue
            qty=int(cap//(t['e']*65))*65
            cap+=(t['x']-t['e'])*qty; busy=t['i_out']; accepted+=1
        dayrows.append(dict(day=day,standalone_trades=len(trades),standalone_pts=sum(t['x']-t['e'] for t in trades),oracle_sequential_pnl=cap-100000,accepted=accepted))
        print(day,len(trades),round(dayrows[-1]['standalone_pts'],2),flush=True)
    df=pd.DataFrame(alltr); df.to_csv(OUT/'current_expansion_trades.csv',index=False)
    pd.DataFrame(dayrows).to_csv(OUT/'current_expansion_days.csv',index=False)
    out['current_expansion_standalone']=summarize(df)
    out['oracle_combination_occupancy']={'overlapping_candidates_skipped':len(overlaps),'examples':overlaps[:8],'normal_profit_after_sequential_filter':sum(d['oracle_sequential_pnl'] for d in dayrows),'caution':'Still uses oracle future filter and old source trades. Diagnostic only; not corrected Conductor profit.'}
    oldtr=pd.read_csv(ROOT/'research/council/adv_expand_all_trades.csv')
    out['saved_expansion_standalone']=summarize(oldtr)
    out['source_hashes']={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [ROOT/'apex/engine/council/adv_expand.py',ROOT/'apex/engine/conductor.py',ROOT/'apex/engine/trade_conviction.py',ROOT/'research/council/simulate_upgraded_loss_reduction.py']}
    (OUT/'findings.json').write_text(json.dumps(out,indent=2,default=str),encoding='utf-8')
    print(json.dumps(out,indent=2,default=str))

if __name__=='__main__': main()
