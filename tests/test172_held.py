"""Held dashboard acceptance checks using generated inputs and in-memory state."""
from copy import deepcopy
from datetime import datetime
from types import SimpleNamespace as NS

from apex import config, engine_main as em, table
from apex.engine import conductor, paper, summit_odds, weather
from apex.engine.dashboard_evidence import attach_quotes


def held_day(monkeypatch, emit):
    monkeypatch.setattr(config, "SUMMIT_LIVE_PARALLEL", True)
    monkeypatch.setattr(em, "event_today", lambda *_: None)
    monkeypatch.setattr(em, "attach_quotes", attach_quotes)
    eng = em.Engine.__new__(em.Engine)
    eng.day = eng.w0 = "2026-12-22"
    eng.mode, eng.champion = "live", conductor.BOOK
    eng.now_s = 1000.
    eng.now_dt = datetime(2026, 12, 22, 9, 15, 0)
    eng.items = [dict(kind="opt")]
    eng.ctx = dict(spot=25000., fut=25001., now_s=eng.now_s, summit_peers=dict(
        bank=2., fin=-1., basket=0., coverage=.70))
    eng.events, eng.oi_hist, eng.lstate, eng.greek = [], [], {}, {2: dict(delta=.46)}
    eng.watch = em.StraddleWatch()
    eng.watch.series.extend([[float(i), 100., 50., 50., None] for i in range(600)])
    eng.pressure = em.Pressure()
    eng.pressure.oi = {str(k):dict(call=k, put=k+1) for k in range(10000, 40000, 50)}
    eng.m = NS(snap={k:[] for k in "recv_ns depth_ns ltt bid ask ltp bqty aqty bpx bq".split()},
               change=lambda *_: None, ltp=None)
    eng.heroes = lambda: []
    eng.straddle = eng.bank = eng.lag = eng.force = eng.guard = NS(view=lambda *_: None)
    eng.gex = NS(v=None)
    eng.fut_book = eng._session_open_epoch = lambda: None
    eng._health_published = eng.iv_change = eng.lateness = lambda *_: None
    for k in ("domino w1 loop_ms atm_iv_interp engine_ok_s last_reason advisors fut_id "
              "_day_hi _day_lo eplog gates spot_id").split():
        setattr(eng, k, None)
    eng.hints = {}
    eng.t = NS(c=lambda k: 0, set=eng.hints.__setitem__)
    eng.blob = NS(write_state=emit)
    eng._safe = lambda name, fn, default=None: fn()
    source, peer = "ts_c20_9y", "spot_orb45"
    eng.conductor = NS(features={"entry"}, members=[dict(book=x) for x in (source, peer)], reason="", asof="")
    eng.shadow_conductors = {k: True for k in config.SUMMIT_LIVE_BOOKS[1:]}
    eng.books = {k: paper.Book(k, {}, eng.day) for k in (*config.SUMMIT_LIVE_BOOKS, source, peer)}
    cb = eng.books[conductor.BOOK]
    key = f"NIFTY|OPT|{eng.w0}|25000|CE"
    cb.pos = dict(key=key, id=1, rr="CE", strike=25000, t_in=925., dir=1, entry=100., entry_ask=100.,
                  last=99., qty=65, src=source, expiry=eng.w0, conviction=dict(score=72, tier="test"))
    cb.trades = [paper.ClosedTrade(entry=100., exit=103., qty=65, pnl_rs=195, pnl_pts=3.,
                                   depth_net_estimate=133.25, funded=dict(balance=200000.))]
    eng.books[conductor.BOOK] = paper.Book.from_json(deepcopy(cb.to_json()))
    eng.books[peer].pos = dict(rr="CE", strike=25000)
    eng.ctx["by_key"] = {key:dict(key=key, id=2, ltp=101., bid=100.8, ask=101.2, age=.25)}
    model = dict(books={source:dict(won=3, n=5)}, won=6, n=10, days=3, last="2026-12-21",
                 proof=dict(brier=.3, flat=.4, trades=5, days=2), weights=[.05]*10, bands=[1]*5)
    monkeypatch.setattr(summit_odds, "load", lambda: model)
    return eng, peer, key


def exercise_held_day(monkeypatch):
    frames = []
    eng, peer, key = held_day(monkeypatch, lambda state, raw: frames.append((state, raw)))
    cb = eng.books[eng.champion]
    quote = eng.ctx["by_key"][key]

    def frame():
        before = deepcopy(cb.to_json()), deepcopy(eng.ctx)
        eng.publish()
        assert before == (cb.to_json(), eng.ctx)
        state = frames[-1][0]
        assert state["published_s"] == eng.now_s and state["pos"]["conviction"]["score"] == 72
        assert state["pos"]["id"] == 2 and state["pos"]["g"]["delta"] == .46
        return state["pos"], state["conductor"]

    p, c = frame()
    assert not p["mark_stale"] and p["last"] == 101.
    assert p["win_chance"]["source"] == "held estimate" and p["live_status"]
    assert c["alignment"]["rows"][0]["state"] == "for"
    assert c["inputs"]["peers"] == ["Bank Nifty", "Fin Nifty", "heavyweights"]
    assert c["parallel"][0]["depth_net"] == 133.25
    assert eng.hints["display_held"] == 1_000_050_000

    eng._peer_faults = {peer:eng.now_s}
    eng.ctx["summit_peers"].update(coverage=.69, fin=None)
    quote.update(age=100., ltp=200.)
    cb.trades[0]["depth_net_estimate"] = None
    p, c = frame()
    assert p["mark_stale"] and p["last"] == 99. and p["win_chance"]["source"] == "unavailable"
    assert c["alignment"]["rows"][0]["state"] == "unavailable"
    assert c["parallel"][0]["depth_net"] is None and c["inputs"]["peers"] == ["Bank Nifty"]

    eng.now_s = eng.ctx["now_s"] = 1001.
    quote.update(age=.02, ltp=103., bid=102.9, ask=103.1)
    eng.books[peer].pos["rr"] = "PE"
    eng.ctx["blackout"] = dict(on=True)
    p, c = frame()
    assert p["mark_stale"] and p["win_chance"]["source"] == "unavailable"
    assert c["alignment"]["rows"][0]["state"] == "against"
    eng.ctx["blackout"] = dict(on=True, exits_ok=True)      # the guard lets stops act on these prices: the screen shows them too (K3-5, 25 Dec)
    p, c = frame()
    assert not p["mark_stale"] and p["last"] == 103.
    eng.ctx["blackout"] = dict(on=False)
    p, c = frame()
    assert not p["mark_stale"] and p["last"] == 103. and p["win_chance"]["bid"] == 102.9

    eng._account_faults = {eng.champion: eng.now_s}
    _, c = frame()
    assert c["alignment"] is None and not c["parallel"][0]["active"]

    eng._account_faults.clear()
    cb.pos = None
    eng.publish()
    assert frames[-1][0]["pos"] is None and eng.hints["display_held"] == 0
    assert frames[-1][0]["conductor"]["alignment"] is None
    return frames


def test_held_day(monkeypatch):
    exercise_held_day(monkeypatch)


def test_weather_uses_new_oi_at_same_strike():
    p = em.Pressure()
    p.oi = {"25000":dict(call=50, put=80)}
    p.oi0 = {"25000":dict(call=20, put=30)}
    for i in range(1, 41):
        p.oi["25000"].update(call=20+i, put=30-i)
        for side, d in (("CE", 1), ("PE", -1)):
            ctx = dict(chain_view=p.chain_view(25000))
            photo = {}
            weather._market_v3(photo, ctx, d, dict(rr=side, strike=25000), {}, 25000)
            assert photo["oi_own_chg_open"] == d * i
            ctx["chain_view"][0][3] = 0

