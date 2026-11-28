"""Independent lifecycle probes for doc73. No production edits or orders."""
import copy
import hashlib
import json
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from apex import config, fastlab
from apex.engine import paper, conductor
from apex.engine.council import LiveDay
from apex.engine.council.c20_9y import Strategy
from apex.engine.voice import Voice
from apex.engine.decision_commentary import paragraph
from apex.conductor.account_sim import simulate_day

ROOT = Path(__file__).resolve().parents[2]


def main():
    result = {}
    day='2026-11-24'
    now=datetime(2026,11,24,10,tzinfo=config.IST)
    t=now.timestamp()
    key='NIFTY|OPT|2026-12-01|25000|CE'
    book=paper.Book('t28_fill',config.VARIANTS['t28_fill'],day)
    pos=dict(key=key,id=1,entry=100.,t_in=t,dir=1,fut_in=25000.,best=25000.,
             peak_pts=0.,worst_pts=0.,fill=True,expiry='2026-12-01',rr='CE',strike=25000,lots=15)
    book.pos=pos
    ctx=dict(now_s=t,now_dt=now,fut=25000.,spot=25000.,domino={'z':0},by_key={})
    with patch.object(paper,'_hard_stop_gain_trail',wraps=paper._hard_stop_gain_trail) as spy:
        for offset,price in ((0,109.),(40,101.)):
            ctx['now_s']=t+offset
            ctx['by_key'][key]=dict(id=1,ltp=price,bid=price-.05,ask=price+.05,age=.1)
            paper.check_exit(book,ctx)
        result['retest_fill_path']={'helper_calls':spy.call_count,'earned_floor':pos.get('earned_floor_pct'),
                                    'pending':pos.get('pending'),'still_held':book.pos is not None}

    b=SimpleNamespace(name='review_rounding',p=config.VARIANTS['t28_fwd'])
    p=dict(entry=141.9,t_in=1000.,key='rounding')
    for second in range(241):
        paper._hard_stop_gain_trail(b,{'now_s':1000.+second},p,162.,{'age':.1})
    result['constant_fresh_price_timer']={k:p.get(k) for k in ('gt_peak','gt_peak_t','earned_floor_pct')}
    result['constant_fresh_price_timer']['now']=1240.
    result['constant_fresh_price_timer']['unrounded_gain']=100*(162/141.9-1)

    gap=dict(entry=100.,t_in=1000.,key='gap')
    b.name='review_gap'
    paper._hard_stop_gain_trail(b,{'now_s':1000.},gap,115.,{'age':.1})
    paper._hard_stop_gain_trail(b,{'now_s':1130.},gap,114.,{'age':.1})
    result['unobserved_gap_floor']=gap.get('earned_floor_pct')

    reasonpos=dict(entry=100.,t_in=1000.,key='reason')
    b.name='review_reason'
    paper._hard_stop_gain_trail(b,{'now_s':1000.},reasonpos,109.,{'age':.1})
    result['reason_at_1pct']=paper._hard_stop_gain_trail(b,{'now_s':1040.},reasonpos,101.,{'age':.1})

    D=LiveDay('2026-11-20','2026-11-23')
    strategy=Strategy()
    strategy._reset(D)
    strategy._curr_i,strategy.pb_i=120,0
    result['historical_normal_floor']={'day':D.day,'arm':strategy.r['R_ARM'],
                                      'floor_after_stall':strategy._floor(100,.20,False)}
    fresh=Strategy()
    result['new_live_fastlab_floor_at20pct']={'live':fresh._floor(100,.20,False),
                                           'fastlab_sweet':float(fastlab._floor(100,.20,'sweet_normal'))}

    co=conductor.Conductor(day,list(config.VARIANTS))
    sourcepos=dict(pos,fill=False,src='t28_fwd',earned_floor_pct=8.25,gt_peak_t=t-120,
                   pending={'reason':'STALL_LOCK','since':t})
    account=SimpleNamespace(pos=copy.deepcopy(pos))
    account.pos['src']='t28_fwd'
    co._follow(account,{'t28_fwd':SimpleNamespace(pos=sourcepos)},ctx)
    result['follow_floor_fields']={k:account.pos.get(k) for k in ('earned_floor_pct','gt_peak_t','pending')}
    h=Voice()._hold(ctx,sourcepos,t+40)
    result['published_hold_fields']={k:h.get(k) for k in ('earned_floor_pct','stall_s','exit_pending','held_s','level')}
    result['rendered_hold_commentary']=paragraph({'mode':'EXITING','hold':h})
    result['floor_wording']=paragraph({'mode':'HOLDING','hold':{'earned_floor_pct':2.}})
    dummy_adapter=SimpleNamespace(strat=object())
    eng=SimpleNamespace(conductor=co,_council_ad={'c20_9y':dummy_adapter})
    result['normal_session_ui_lead']=Voice()._lead(eng)[0]

    trade=dict(key=key,t_in=t+1,t_out=t+60,trigger_t=t,entry=100.,exit=110.,delta_in=.55,ret_pct=10)
    members=[dict(book='c20_9y',rule=None,tier=1)]
    plain=conductor.Conductor(day,['c20_9y'],pool={'entries':[]},name='custom_account')
    result['generic_simulator_policy_leak']={
        'plain_live_admit':plain.admit(members[0],trade,None,{},{}),
        'default_sim_trades':simulate_day(day,{'c20_9y':{'trades':[trade]}},members,{'c20_9y':0})['n']}
    result['source_sha256']={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in
        ('apex/config.py','apex/engine/paper.py','apex/engine/conductor.py','apex/engine/council/c20_9x.py',
         'apex/engine/voice.py','apex/engine/decision_commentary.py','apex/conductor/account_sim.py','apex/fastlab.py',
         'docs/73_REGIME_ENSEMBLE_REPAIRS_21NOV.md')}
    out=ROOT/'data/research/doc73_review'
    out.mkdir(parents=True,exist_ok=True)
    (out/'probes.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    main()
