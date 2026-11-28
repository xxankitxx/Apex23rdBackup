"""Read-only strategy probes and saved-trade ablation for the doc70 review.

Writes only its dedicated audit directory. Does not change active configuration.
Saved-trade ablations cannot evaluate newly changed source exits or lapsed orders.
"""
import copy
import hashlib
import json
from pathlib import Path
from datetime import datetime

from apex import config, fastlab
from apex.engine import conductor as C
from apex.engine.council.c20_9y import Strategy
from apex.conductor.account_sim import simulate_day, simulate

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT/'data/research/doc70_teardown'


def main():
    result = {}
    s = Strategy()
    result['actual_floor_parameters'] = {k:s.r[k] for k in ('R_ARM','R0','K0','STALL_TIME','STALL_LOCK')}
    result['normal_floors_entry100'] = {str(g):s._floor(100,g,False) for g in (.08,.10,.147,.15,.20)}
    s._curr_i, s.pb_i = 120, 0
    before = s._floor(100,.20,False)
    s._curr_i, s.pb_i = 121, 121
    after = s._floor(100,.21,False)
    result['stall_floor_new_peak'] = {'before':before,'after':after}
    result['fastlab_floor_comparison'] = {'live_at10pct':s._floor(100,.10,False),
        'sweet_at10pct':float(fastlab._floor(100,.10,'sweet_normal')),
        'default_at20pct':float(fastlab._floor(100,.20,'ramp')),
        'live_at20pct':s._floor(100,.20,False)}
    keys = ('council','gt_arm_pct','gt_keep','be_arm_pct','be_floor_pct','fill_tgt','fill_stop')
    result['normal_book_parameters'] = {n:{k:config.VARIANTS[n].get(k) for k in keys} for n in ('t28_fill','t28_fwd')}
    pool = C.load_pool()
    order = {n:i for i,n in enumerate(config.VARIANTS)}
    members = sorted(C.active_entries(pool,'2026-11-21'),key=lambda m:C.priority_key(m,order))
    result['production_members'] = [m['book'] for m in members]
    result['shadow_regime_members'] = [m['book'] for m in C.shadow_members('regime',members,order,'2026-11-21','conductor_rg')]
    day='2026-11-24'
    t=datetime(2026,11,24,10,tzinfo=config.IST).timestamp()
    trade=dict(key='NIFTY|OPT|2026-12-01|25500|CE',trigger_t=t,t_in=t+1,t_out=t+60,
               entry=100,exit=110,delta_in=.55,ret_pct=10)
    synthetic={'c20_9y':{'trades':[trade]}}
    live=C.Conductor(day,list(config.VARIANTS),pool=pool)
    result['live_offline_regime_mismatch']={
        'live_refusal':live.admit({'book':'c20_9y'},trade,None,synthetic,{}),
        'default_simulator_trade_count':simulate({day:synthetic},pool)[day]['n']}
    result['claimed_expiry_dates'] = {}
    for day in ('2026-10-23','2026-10-30','2026-11-06','2026-11-13'):
        p=ROOT/'data/research/ds_v2'/f'{day}.manifest.json'
        if p.exists():
            result['claimed_expiry_dates'][day]=json.loads(p.read_text())['expiry']
    result['saved_trade_ablation'] = []
    baseline = []
    for path in sorted((ROOT/'data/paper').glob('????-??-??.json')):
        day=path.stem
        if day > '2026-11-20':
            continue
        books=json.loads(path.read_text(encoding='utf-8'))
        if 'conductor' in books:
            baseline.append({'day':day,'pnl':books['conductor']['capital']-config.START_CAPITAL})
        if not all(m['book'] in books for m in members):
            continue
        row={'day':day}
        for price_basis in ('ltp','quotes'):
            priced=copy.deepcopy({m['book']:books[m['book']] for m in members})
            invalid=False
            for member in members:
                for t in priced[member['book']]['trades']:
                    if price_basis=='quotes':
                        if not t.get('entry_ask') or not t.get('exit_bid'):
                            invalid=True
                            break
                        t['entry'],t['exit']=t['entry_ask'],t['exit_bid']
                        t['ret_pct']=100*(t['exit']/t['entry']-1)
            if invalid:
                row[price_basis]={'invalid':'missing quotes'}
                continue
            for veto in (False,True):
                def admit(trig,m,t,taken,all_books):
                    trade=t if veto else dict(t,weather_trig={})
                    return C.regime_admit(day,m,trade)
                out=simulate_day(day,priced,members,order,admit=admit)
                row[f'{price_basis}_{"gates" if veto else "routing_only"}']={k:out[k] for k in ('n','pnl_rs','ret_day_pct','counts')}
        result['saved_trade_ablation'].append(row)
    result['baseline_live_days']=baseline
    result['baseline_total_pnl']=sum(r['pnl'] for r in baseline)
    result['reviewed_sha256']={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in
        [ROOT/'apex/config.py',ROOT/'apex/engine/conductor.py',ROOT/'apex/engine/council/c20_9x.py',ROOT/'apex/engine/council/c20_8x.py',ROOT/'apex/rules/pool.json',ROOT/'apex/fastlab.py',ROOT/'docs/70_REGIME_DECOUPLED_MASTER_ENSEMBLE_21NOV.md']}
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/'probes.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k not in ('reviewed_sha256','saved_trade_ablation')},indent=2))
    print('ABLATION',json.dumps(result['saved_trade_ablation'],indent=2))


if __name__=='__main__':
    main()
