from datetime import datetime

import pytest

from apex import config
from apex.engine import conductor as cond, paper
from test_doc65_16nov import _ctx, _opt


@pytest.mark.parametrize('day,expiry,allowed', [
    ('2026-11-20','2026-11-23',False), ('2026-11-23','2026-11-23',False),
    ('2026-11-24','2026-12-01',True), ('2026-11-24','2026-11-23',False),
    ('2026-11-24','unknown',False)])
def test_live_and_offline_session_admission_match(day, expiry, allowed):
    trade = {'key':f'NIFTY|OPT|{expiry}|25000|CE'}
    t = datetime.fromisoformat(day+'T10:00:00').replace(tzinfo=config.IST).timestamp()
    live = cond.normal_duo_block(day, trade)
    offline = cond.offline_admit('normal_duo')(t, {}, trade, [], {})
    assert (live is None) == allowed
    assert offline == live


def test_independent_account_preserves_owner_and_all_in_sizing(tmp_path):
    day = '2026-11-24'
    names = ['t28_fwd','t28_fill','conductor']
    bs = {n:paper.Book(n, config.VARIANTS[n], day) for n in names}
    c = cond.AdaptiveConductor(day, names, 'normal_duo', 'conductor',
                               pool={'entries':[]}, log_dir=str(tmp_path))
    assert [m['book'] for m in c.members] == names[:2]
    assert all(cond.tier_of(m) == 1 for m in c.members)
    t = datetime(2026,11,24,10,tzinfo=config.IST).timestamp()
    call, put = _opt(25000,'CE',100), _opt(25000,'PE',100)
    for option in (call,put):
        option['key'] = option['key'].replace(option['key'].split('|')[2], '2026-12-01')
        option['expiry'] = '2026-12-01'
    paper.request_entry(bs['t28_fill'], _ctx(t,[call,put]), put, 'test')
    c.step(bs['conductor'],bs,_ctx(t,[call,put]))
    assert paper.try_fill_entry(bs['t28_fill'],_ctx(t+1,[dict(put,age=.2),call]))[0]
    c.step(bs['conductor'],bs,_ctx(t+1,[call,put]))
    assert bs['conductor'].pos['src'] == 't28_fill'
    assert bs['conductor'].pos['qty'] == int(config.START_CAPITAL//(100*config.LOT_SIZE))*config.LOT_SIZE
    paper.request_entry(bs['t28_fwd'],_ctx(t+10,[call,put]),call,'test')
    c.step(bs['conductor'],bs,_ctx(t+10,[call,put]))
    assert bs['conductor'].pos['src'] == 't28_fill'
    assert bs['conductor'].trades == []
    paper.close_trade(bs['t28_fill'],_ctx(t+20,[call,put]),110,'TARGET',put)
    c.step(bs['conductor'],bs,_ctx(t+20,[call,put]))
    assert bs['conductor'].pos is None
    assert bs['conductor'].trades[0]['reason'] == 'TARGET'
    from apex.conductor.account_sim import simulate_day
    offline = simulate_day(day, {n:{'trades':bs[n].trades} for n in names[:2]},
                           c.members, c.order, admit=cond.offline_admit('normal_duo'))
    assert offline['capital_end'] == bs['conductor'].capital
    assert offline['trades'][0]['qty'] == bs['conductor'].trades[0]['qty']
    assert 'SHADOW' in c.describe()[0]


def test_shadow_does_not_backfill_history_or_replace_owner():
    owner_before = config.CHAMPION_OWNER
    assert cond.shadow_members('normal_duo',[],['t28_fwd','t28_fill'],'2026-11-20','conductor_nd') == []
    assert config.VARIANTS['conductor_nd']['twin']
    assert config.CHAMPION_OWNER == owner_before


def test_regime_decoupled_admission():
    # Normal session: 2026-11-20, expiry is 2026-11-23
    normal_trade = {'key': 'NIFTY|OPT|2026-11-23|25500|CE'}
    # t28 books allowed on normal session
    assert cond.regime_admit('2026-11-20', {'book': 't28_fwd'}, normal_trade) is None
    assert cond.regime_admit('2026-11-20', {'book': 't28_fill'}, normal_trade) is None
    # c20 books refused on normal session
    assert 'normal session trades t28 duo only' in cond.regime_admit('2026-11-20', {'book': 'c20_9y'}, normal_trade)
    assert 'normal session trades t28 duo only' in cond.regime_admit('2026-11-20', {'book': 'c20_9s'}, normal_trade)

    # Expiry session: 2026-11-23, expiry is 2026-11-23 (0-DTE)
    expiry_trade = {'key': 'NIFTY|OPT|2026-11-23|25500|CE'}
    # c20 books allowed on expiry session
    assert cond.regime_admit('2026-11-23', {'book': 'c20_9y'}, expiry_trade) is None
    assert cond.regime_admit('2026-11-23', {'book': 'c20_9x'}, expiry_trade) is None
    # t28 books refused on expiry session
    assert 'expiry session trades c20 pool only' in cond.regime_admit('2026-11-23', {'book': 't28_fwd'}, expiry_trade)
    assert 'expiry session trades c20 pool only' in cond.regime_admit('2026-11-23', {'book': 't28_fill'}, expiry_trade)

    # Expired contract fails closed
    expired_trade = {'key': 'NIFTY|OPT|2026-11-19|25500|CE'}
    assert 'expired contract' in cond.regime_admit('2026-11-20', {'book': 't28_fwd'}, expired_trade)

    # Offline admit matches live admit
    t = datetime(2026, 11, 20, 10, tzinfo=config.IST).timestamp()
    assert cond.offline_admit('regime')(t, {'book': 't28_fwd'}, normal_trade, [], {}) is None
    assert 'normal session' in cond.offline_admit('regime')(t, {'book': 'c20_9y'}, normal_trade, [], {})

    # Quant risk gates
    exhausted_trade = {'key': 'NIFTY|OPT|2026-11-23|25500|CE',
                       'weather_trig': {'regime_ext_pct': 85.0, 'vwap_stretch_share': 0.85}}
    assert 'quant veto (extreme regime stretch exhaustion)' in cond.regime_admit('2026-11-20', {'book': 't28_fwd'}, exhausted_trade)

    climax_trade = {'key': 'NIFTY|OPT|2026-11-23|25500|CE',
                    'weather_trig': {'mv300': 30.0, 'bar1_body': 5.0}}
    assert 'quant veto (momentum climax exhaustion)' in cond.regime_admit('2026-11-20', {'book': 't28_fwd'}, climax_trade)
