"""Small data contracts. No launcher, shared memory, market data or worker."""
from types import SimpleNamespace

DAY = '2026-12-22'


def test_quote_fields_have_independent_receipts():
    from apex.feed_core import apply_packet
    from apex.table import ROW_DTYPE, CTRL_DTYPE, Table
    import numpy as np
    x = Table.__new__(Table)
    x.rows = np.zeros(1, dtype=ROW_DTYPE)
    x.ctrl = np.zeros(1, dtype=CTRL_DTYPE)
    x.col = {k: x.rows[k] for k in ROW_DTYPE.names}
    mapped = {'fo': {'777': 0}, 'eq': {}}
    packet = ['4.1!777'] + [1] * 22
    packet[21] = 1797919200
    for n, oi in enumerate([650, 0, None, -1, float("inf"), True, 325]):
        packet[12] = oi
        packet[21] += 1
        assert apply_packet(x, mapped, packet, 1000000000*(n+1)) == 0
        row = x.rows[0]
        assert row["recv_ns"] == (n+1)*1000000000
        assert row["oi_recv_ns"] == (7 if n==6 else 1)*1000000000
        assert row["oi"] == (325 if n==6 else 650)
        assert row["seq"] == 2*(n+1)
    assert int(x.c("msgs")) == int(x.c("gseq")) == 7
    assert x.rows[0]["ticks"] == 7
    x.ctrl["gseq"][0] = (1 << 64) - 1
    x.ctrl["msgs"][0] = (1 << 53) + 4
    assert apply_packet(x, mapped, packet, 8_000_000_000) == 0
    assert int(x.c("gseq")) == 0 and int(x.c("msgs")) == (1 << 53) + 5
    assert x.rows[0]["seq"] == 16 and x.rows[0]["ticks"] == 8


def test_backup_checks_payload_not_file_clock():
    from apex.evidence_recorder import BackupAnchors
    a = dict(day=DAY, made=100., expiry=DAY, context={}, generation=1, future={}, options={},
             marks={"FUT": [100., 99.]})
    d = dict(anchors=a, made=100.25, day=DAY)
    assert BackupAnchors.usable(d,DAY,101.)
    for b in (None, {}, dict(a, made=104.), dict(a, day='2026-12-21'), dict(a, made=92.),
              dict(a, context=None), dict(a, made=float('nan')), dict(a, made=100.6),
              dict(a, marks={}), dict(a, expiry='not-a-date'), dict(a, expiry='2026-12-21'),
              dict(a, generation=True), dict(a, generation=-1),
              dict(a, marks={"FUT":[100.,100.1]}), dict(a, marks={"FUT":[100.,95.9]}),
              dict(a, marks={"FUT":[True,99.]}), dict(a, marks={"FUT":None})):
        assert not BackupAnchors.usable(dict(d,anchors=b),DAY,101.)
    assert not BackupAnchors.usable(d,DAY,103.)


def test_display_hints_expire_without_using_spot():
    from apex.feed_breeze import BreezeFeed
    f = BreezeFeed.__new__(BreezeFeed)
    data = {"display_atm":100_025_050, "display_held":100_049_800}
    f.t = SimpleNamespace(c=data.get)
    f.band_center = 25000
    assert f.display_targets(100.3) == (25050,(24900,'CE'))
    assert f.display_targets(105.) == (None, None)
    data["display_held"] = 100_050_201
    assert f.display_targets(100.3) == (25050,(25100,'PE'))
    data["display_atm"] = 100_025_021
    assert f.display_targets(100.3) == (None,None)


def test_optional_depth_remains_independent():
    from datetime import date
    from apex.feed_breeze import BreezeFeed
    f = BreezeFeed.__new__(BreezeFeed)
    f.w0 = date.fromisoformat(DAY)
    f.t = SimpleNamespace(c=lambda k: int(k == "rec_state"))
    f.reg = SimpleNamespace(by_key={}, items=[], by_token={"fo":{}})
    for rr, d in [('CE',-1), ('PE',1)]:
        for k in [-1, 0, 1, 2, 3]:
            i = len(f.reg.items)
            f.reg.by_key[f"NIFTY|OPT|{DAY}|{25050 + d*k*50}|{rr}"] = i
            f.reg.by_token['fo'][str(i)] = i
            f.reg.items.append(dict(token=f'4.1!{i}',depth_token=f'4.2!{i}' if k<=2 else None))
    f.token = lambda *args: ('4.1!4','4.2!4')
    calls = []
    f.breeze = SimpleNamespace(subscribe_feeds=lambda stock_token:calls.append(stock_token) or {"Success":True})
    f.subscribed = set()
    f.follow_dashboard_depth(25050,(24900,'CE'))
    f.follow_dashboard_depth(25050,(24900,'CE'))
    assert calls == [['4.2!4']]
    assert f.reg.items[4]["depth_token"] is None
    assert f.subscribed == {'4.2!4'}


def test_engine_display_keys_and_isolated_bad_comparison():
    from apex.engine_main import Engine
    from apex import config
    from apex.engine import conductor, paper
    e = Engine.__new__(Engine)
    e.mode, e.day, e.champion, e.now_s, e._fwd_t, e.w0 = 'live', DAY, 'conductor', 100.2, 100., DAY
    names = conductor.account_books(DAY)
    e.books = {b:paper.Book(b,{},DAY) for b in names + tuple(config.SUMMIT_LIVE_BOOKS)}
    e.conductor = SimpleNamespace(features={'entry','pressure','plan'},policy='summit',members=[dict(book=k) for k in names],reason='',asof='')
    e.shadow_conductors = {b:True for b in config.SUMMIT_LIVE_BOOKS[1:]}
    e.ctx = {}
    hints, errors = {}, []
    e._fault, e.t = errors.append, SimpleNamespace(set=hints.__setitem__)
    lead = e.books['conductor']
    lead.pos = dict(src=names[0], t_in=99., rr='CE', strike=24900, key=f'NIFTY|OPT|{DAY}|24900|CE')
    out = dict(atm=25050,pos=lead.pos,book={})
    e._display_hints(out,lead)
    assert hints == dict(display_atm=100_025_050,display_held=100_049_800)
    assert out['book']['capital_exact']==lead.capital
    e.books['trial_plan_pressure'].trades.append(None)
    from unittest.mock import patch
    with patch.object(config, "SUMMIT_LIVE_PARALLEL", True):
        view = e._conductor_view()
    assert len(view['parallel'])==4
    assert view['alignment']['expected'] == list(names[1:])
    assert [x['book'] for x in view['parallel'] if not x['active']]==['trial_plan_pressure']
    assert errors == ['dashboard account trial_plan_pressure']
    e.books['trial_plan_pressure'].trades.clear()
    with patch.object(config, "SUMMIT_LIVE_PARALLEL", True):
        for coverage, basket, count in ((.70, 0., 3), (.69, 0., 2), (.75, float('nan'), 2), (True, 0., 2)):
            e.ctx = {'summit_peers':dict(bank=.001, fin=-.001, basket=basket, coverage=coverage)}
            reading = e._conductor_view()
            assert len(reading['inputs']['peers']) == count
            assert reading['alignment'] == view['alignment']
        e.ctx = {}
    e._account_faults = {'trial_entry': e.now_s}
    e._peer_faults = {names[1]: e.now_s}
    with patch.object(config, "SUMMIT_LIVE_PARALLEL", True):
        current = e._conductor_view()
        assert [r['book'] for r in current['parallel'] if not r['active']] == ['trial_entry']
        assert current['alignment']['rows'][0]['state']=='unavailable'
        assert current['alignment']['rows'][0]['stale']
        assert all(r['state']=='neutral' for r in current['alignment']['rows'][1:])
        e._account_faults['conductor'] = e.now_s
        assert e._conductor_view()['alignment'] is None
        e.now_s += 1
        recovered=e._conductor_view()
        assert all(r['active'] for r in recovered['parallel'])
        assert all(r['state']=='neutral' for r in recovered['alignment']['rows'])
        assert any(r['fault_at'] for r in recovered['parallel'])
        trial=e.books['trial_entry']
        day=trial.day
        trial.day=None
        assert [r['book'] for r in e._conductor_view()['parallel'] if not r['active']] == ['trial_entry']
        trial.day=day
    lead.pos = dict(lead.pos, source_instance="trial_summit")
    assert e._conductor_view()['alignment'] is None
