import pytest
from apex.engine.premium_plan import required_move, premium_plan
from apex.engine.trade_conviction import compute_trade_conviction
from apex.engine.paper import _record_premium_peak
from apex.engine.weather5 import hold_photo


def test_target_equation_prices_both_directions_and_iv_stress():
    args=(200,199,.55,.001,-.05,11,20)
    x=required_move(*args)
    assert 199+.55*x+.5*.001*x*x-.05*15 == pytest.approx(240)
    assert required_move(200,199,-.55,.001,-.05,11,20)==x
    assert required_move(*args,iv_change=-1)>x>required_move(*args,iv_change=1)
    assert required_move(200,198,.55,.001,-.05,11,20)>x


def test_missing_greeks_cannot_create_confident_runner():
    r=compute_trade_conviction({'pb':{'rng':100},'regime':{'state':'TREND'}},
                               {'ltp':100,'delta':.5,'rr':'CE'},'apex_edge','test')
    assert r['p_20'] is None and r['expected_peak'] is None
    assert r['probability_status']=='uncalibrated'
    assert r['tier']!='SUPER-RUNNER'
    assert r['premium_plan']['required_underlying_points']['20']['0.0'] is None


def test_valid_plan_uses_paid_price_and_reports_structural_break():
    r=premium_plan({'weather_trig':{'swing_ahead':20,'breadth_dir':.2}},
                   {'bid':199,'delta':-.55,'gamma':.001,'theta_min':-.05,'vega':11},entry=200)
    assert r['break_required_for_20'] is True
    assert 'break beyond' in r['commentary']
    assert '20%' in r['commentary']
    assert required_move(100,99,.5,-.1,-.05,10,20) is None


def test_peak_clock_reaches_continuation_photo_without_reset_on_equal_high():
    pos={'entry':100,'t_in':1000,'dir':1,'peak_pts':0,'rr':'CE'}
    _record_premium_peak(pos,110,1020)
    _record_premium_peak(pos,110,1030)
    _record_premium_peak(pos,105,1040)
    h=hold_photo(pos,{'now_s':1040}, {'ltp':105},40)
    assert h['time_to_peak_s']==20
    assert h['peak_age_s']==20
    assert h['giveback_share']==.5


def test_voice_never_renders_uncalibrated_none_odds_or_a_hardcoded_stop():
    import json
    from pathlib import Path
    from apex.engine.voice import Voice
    h=json.loads((Path(__file__).parent/'fixtures/voice/holding.json').read_text())['hold']
    h['conviction']={'directive':'CONDITIONAL','guidance_detail':'Entry scenario', 'p_10':None,'p_20':None,'p_30':None}
    for e in h['exits']:
        if e['kind']=='SL': e['label']='premium stop -20 %'
    _,lines=Voice._say_hold(h)
    text=' '.join(lines)
    assert 'None%' not in text and 'Advance Target Odds' not in text
    assert 'not calibrated' in text
    assert 'premium stop -20 %' in text
