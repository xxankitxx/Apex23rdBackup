"""6 Dec: the indicator engine, the setup detectors, the live panel and the shadow-book view.

Synthetic bars only: no tape, no live data, no worker process (the test port is never the live one)."""
import json
import math
import os
import re

import numpy as np
import pytest

from apex import config
from apex.engine import indicators as IND, indpanel as IP, setups as SU


class FakeDay:
    """the council LiveDay's arrays, filled with a made-up chain around a made-up future."""

    def __init__(self, fut, seed=1):
        rs = np.random.RandomState(seed)
        n = len(fut)
        ks = np.arange(24000, 24000 + 50 * 21, 50)
        self.col, K, rr = {}, [], []
        for k in ks:
            for r in ("CE", "PE"):
                self.col[(int(k), r)] = len(K)
                K.append(float(k))
                rr.append(r)
        self.K, self.rr = np.array(K), np.array(rr)
        nc = len(K)
        ce = self.rr == "CE"
        intr = np.where(ce[None, :], np.maximum(fut[:, None] - self.K[None, :], 0), np.maximum(self.K[None, :] - fut[:, None], 0))
        self.mid = intr + 60.0 * np.exp(-((fut[:, None] - self.K[None, :]) / 250.0) ** 2)
        self.iv = 14.0 + 0.002 * np.abs(fut[:, None] - self.K[None, :]) + 0.2 * np.cumsum(rs.randn(n, 1) * 0.01, axis=0)
        self.delta = np.where(ce[None, :], 1.0, -1.0) / (1.0 + np.exp(-np.where(ce[None, :], 1.0, -1.0) * (fut[:, None] - self.K[None, :]) / 120.0))
        self.gamma = np.exp(-((fut[:, None] - self.K[None, :]) / 200.0) ** 2) / 500.0
        self.oi = 1e5 + np.cumsum(np.abs(rs.randn(n, nc)) * 30.0, axis=0)
        self.tbq = 5e4 + rs.rand(n, nc) * 1e4
        self.tsq = 5e4 + rs.rand(n, nc) * 1e4
        self.fut, self.fwd = fut.copy(), fut + 1.0
        self.spot, self.bnf = fut - 20.0 + rs.randn(n) * 0.3, 2.2 * fut + np.cumsum(rs.randn(n))
        self.hwl = np.log(1000.0 + np.cumsum(rs.randn(n, 6) * 0.05, axis=0)).astype(np.float32)
        self.hww = np.ones(6)
        self.i = n - 1


def make_book(seed=7, nb=IND.NB):
    rs = np.random.RandomState(seed)
    prior = []
    px = 24500.0
    for d in range(3):
        c = px + np.cumsum(rs.randn(IND.NB) * 4.0)
        h, l = c + np.abs(rs.randn(IND.NB)) * 3.0, c - np.abs(rs.randn(IND.NB)) * 3.0
        prior.append((f"2026-01-0{d + 1}", h, l, c, 2e4 + rs.rand(IND.NB) * 3e4))
        px = c[-1]
    n = IND.NB * 60 + 1
    step = rs.randn(n) * 0.6
    step[9000:9600] += 0.12                        # a push, so breakouts, trends and setups have something to find
    step[15000:15400] -= 0.18
    fut = px + np.cumsum(step)
    B = IND.Book("2026-01-05", prior)
    B.sec["px"][:] = np.round(fut, 2)
    B.sec["cv"][:] = np.cumsum(np.where(rs.rand(n) < 0.6, rs.randint(1, 30, n) * 65.0, 0.0))
    B.sec["bq"][:] = 500 + rs.rand(n) * 4000
    B.sec["aq"][:] = 500 + rs.rand(n) * 4000
    L = FakeDay(fut, seed)
    for b in range(nb):
        B.close(b, L)
    return B, L


def test_dashboard_prior_padding_cannot_move_today_into_future():
    book, _ = make_book(nb=67)
    def view():
        c, d0, pri, sg = book.cols()
        return IP._clean(IP.build_view(c, d0, pri, sg, book.day, book.nb, {}))
    expected = view()
    book.prior = [(d, *(np.pad(a, (0, IP.avwap.NBAR - IND.NB),
                               constant_values=0 if j == 3 else np.nan)
                        for j, a in enumerate(cols))) for d, *cols in book.prior]
    v = view()
    assert len(v["hist"]["bull"]) == v["nb"] == 67
    assert v["phase"] and len(v["phase"]["scores"]) == 5
    assert v["t"] == "10:22" and all((r["since"] or "") <= v["t"] for r in v["rows"])
    for key in ("rows", "count", "breaches", "setups", "phase", "hist"):
        assert v[key] == expected[key]
    # A real later close must survive, without filling the gap before it.
    book.prior[-1][3][IND.NB + 1] = 24500
    c, d0, pri, sg = book.cols()
    assert d0 == 2 * IND.NB + 2 and c["c"][d0-1] == 24500 and np.isnan(c["c"][d0-2])
    assert len(c["day"]) == len(c["c"]) == d0 + book.nb
    with pytest.raises(ValueError, match="timestamps"):
        IP.build_view(c, d0, pri, sg, book.day, book.nb - 1, {})
    c["day"] = c["day"][:-1]
    with pytest.raises(ValueError, match="Indicator column day"):
        IND.make_table(c, d0, pri, sg)


def test_dashboard_late_minute_uses_live_capacity_without_reusing_old_options():
    panel = IP.Panel("2026-01-05", prior=[], spawn=False)
    b = IP.avwap.NBAR - 1
    start = panel.t_open + 60 * b
    panel.tick(start)
    for off in range(60):
        panel.second(start + off, 24500, 100 + off, 100, 100)
    old = type("Stale", (), {"i": b * 60 - 1})()
    assert panel.tick(start + 60, old) == b
    assert panel.book.nb == b + 1 and panel.book.rows[b]["c"] == 24500
    assert panel.book.oim[b] is None


@pytest.fixture(scope="module")
def book():
    return make_book()


@pytest.fixture(scope="module")
def full(book):
    B, _ = book
    T = B.table()
    return T, IND.compute(T), SU.compute(T)


def test_every_indicator_gives_only_three_readings(full):
    T, R, _ = full
    assert len(IND.IDS) == len(set(IND.IDS)) >= 120
    dead = []
    for iid in IND.IDS:
        s, v = R[iid]
        assert len(s) == T.n == len(v), iid
        ok = s[np.isfinite(s)]
        assert set(np.unique(ok)).issubset({-1.0, 0.0, 1.0}), iid
        if not np.isfinite(s[T.d0:]).any():
            dead.append(iid)
    assert dead == [], f"never ready on a full made-up day: {dead}"


def test_every_group_of_the_owners_list_is_there():
    cats = {IND.META[i]["cat"] for i in IND.IDS}
    assert cats == {c for c, _ in IND.CATS}
    assert len(IND.LEFT_OUT) == 5                 # what is left out is named, with the reason
    assert len(SU.IDS) == 20


def test_no_indicator_and_no_setup_looks_ahead(book, full):
    """the reading at bar b must not change when later bars are added: cut the day short and compare."""
    B, _ = book
    T, R, E = full
    for nb in (70, 190, 300):
        T2 = B.table(nb)
        R2, E2 = IND.compute(T2), SU.compute(T2)
        for iid in IND.IDS:
            a, b = R[iid][0][:T2.n], R2[iid][0]
            same = (a == b) | (np.isnan(a) & np.isnan(b))
            assert same.all(), (iid, nb, int(np.flatnonzero(~same)[0]) - T2.d0)
        for sid in SU.IDS:
            assert (E[sid][:T2.n] == E2[sid]).all(), (sid, nb)


def test_setups_mark_events_with_a_side(full):
    T, _, E = full
    fired = [sid for sid in SU.IDS if (E[sid][T.d0:] != 0).any()]
    for sid in SU.IDS:
        assert set(np.unique(E[sid])).issubset({-1.0, 0.0, 1.0}), sid
    assert len(fired) >= 12, fired


def test_tick_rule_signed_volume():
    px = np.full(121, np.nan)
    cv = np.full(121, np.nan)
    px[:60] = 100.0
    px[10:60] = 101.0                             # one up-tick at second 10, then flat: everything after counts as bought
    cv[:60] = np.arange(60) * 10.0
    row, sg = IND.minute_bar(px, cv, np.full(121, 5.0), np.full(121, 7.0), 0)
    assert row["o"] == 100.0 and row["h"] == 101.0 and row["c"] == 101.0
    assert row["v"] == 590.0 and sg == 1.0
    assert row["dv"] == 500.0                     # seconds 10..59 = 50 seconds of 10 each; the first 9 had no sign yet


def test_live_feed_gives_the_same_table_as_a_whole_day(book):
    """the engine's second-by-second feed and the research tool's whole-day fill must give the same readings."""
    B, L = book
    assert int(config.PORT) != IP.DEFAULT_PORT   # a test never starts the worker or writes the live file
    P = IP.Panel("2026-01-05", prior=B.prior)
    assert P.spawn is False and P.live is False
    t0 = P.t_open
    closed = []
    for i in range(0, 60 * 90 + 2):
        P.second(t0 + i, B.sec["px"][i], B.sec["cv"][i], B.sec["bq"][i], B.sec["aq"][i])
        L.i = i
        b = P.tick(t0 + i, L, None)
        if b is not None:
            closed.append(b)
    L.i = len(L.fut) - 1
    assert closed == list(range(90))
    v1 = P.view_now(rec={})
    C, d0, Pr, sg = B.cols(90)
    v2 = IP._clean(IP.build_view(C, d0, Pr, sg, "2026-01-05", 90, {}))
    assert [(r["id"], r["s"]) for r in v1["rows"]] == [(r["id"], r["s"]) for r in v2["rows"]]
    assert v1["count"]["bull"] + v1["count"]["bear"] + v1["count"]["side"] + v1["count"]["off"] == len(IND.IDS)
    json.dumps(v1, allow_nan=False)               # nothing the browser cannot read
    assert v1["t"] == "10:45" and len(v1["hist"]["bull"]) == 90
    assert sum(c["bull"] + c["bear"] + c["side"] + c["off"] for c in v1["cats"]) == len(IND.IDS)


def test_view_prints_the_counted_record_beside_a_turn(book):
    B, _ = book
    rec = dict(days=3, first="a", last="b", rule="r",
               base=dict(bull=dict(w10=0.47), bear=dict(w10=0.44)),
               ind={i: dict(bull=dict(n=100, w10=0.5, l10=0.45, ev10=0.3, dip=0.4, h1=0.5, h2=0.5, holds=False),
                            bear=dict(n=90, w10=0.4, l10=0.55, ev10=-1.0, dip=0.5, h1=0.4, h2=0.4, holds=False)) for i in IND.IDS},
               setup={}, count=[dict(lo=-999, hi=999, call=dict(n=10, w10=0.5), put=dict(n=10, w10=0.4))])
    C, d0, Pr, sg = B.cols(200)
    v = IP._clean(IP.build_view(C, d0, Pr, sg, "2026-01-05", 200, rec))
    turned = [b for b in v["breaches"] if b["to"] != 0]
    assert turned and all(b["rec"]["base"] in (0.47, 0.44) for b in turned)
    assert all(b["rec"]["n"] == (100 if b["to"] == 1 else 90) for b in turned)
    assert v["count"]["rec"]["call"]["w10"] == 0.5
    assert [b["t"] for b in v["breaches"]] == sorted((b["t"] for b in v["breaches"]), reverse=True)


class _Bk:
    def __init__(self, trades=(), pos=None):
        self.trades, self.pos = list(trades), pos


def _t(p, r, i="10:00:00", o="10:05:00"):
    return dict(time_in=i, time_out=o, strike=24500.0, rr="CE", entry=100.0, exit=100.0 + p, pnl_pts=p, ret_pct=r, reason="TRAIL")


def test_shadow_view_shows_each_book_apart_and_never_the_account():
    books = {"conductor": _Bk([_t(5, 5)]), "a": _Bk([_t(5, 5), _t(-3, -3)]), "b": _Bk([], dict(time_in="11:00:00", strike=24600.0, rr="PE", entry=80.0, last=88.0)),
             "idle": _Bk(), "conductor_av": _Bk([_t(-2, -2)])}
    rec = dict(days=["2026-01-01", "2026-01-02"], books={"a": {"all": dict(n=40, won=18, sum=22.0)}})
    cache = {}
    v = IP.shadow_view(books, "conductor", rec, accounts=("conductor", "conductor_av"), cache=cache)
    names = [r["name"] for r in v["rows"]]
    assert names[0] == "b" and set(names) == {"a", "b", "conductor_av"}        # holding first; the account and idle books are not rows
    a = next(r for r in v["rows"] if r["name"] == "a")
    assert (a["n"], a["won"], a["lost"], a["pts"]) == (2, 1, 1, 2.0)
    assert a["rec"] == dict(n=40, won=18, sum=22.0) and a["trades"][0]["p"] == -3.0     # newest trade first
    b = next(r for r in v["rows"] if r["name"] == "b")
    assert b["open"]["p"] == 8.0 and b["open"]["r"] == 10.0 and b["rec"] is None
    assert next(r for r in v["rows"] if r["name"] == "conductor_av")["kind"] == "account"
    assert v["total"] == dict(books=3, open=1, trades=3, won=1, lost=2, up=1, down=1) and v["rec_to"] == "2026-01-02"
    books["a"].trades.append(_t(4, 4))            # the cache follows a new trade
    v = IP.shadow_view(books, "conductor", rec, accounts=(), cache=cache)
    assert next(r for r in v["rows"] if r["name"] == "a")["n"] == 3
    json.dumps(IP._clean(v), allow_nan=False)


def test_live_file_names_and_gateway_route():
    assert IP.live_name("indicators", IP.DEFAULT_PORT) == "indicators.json"
    assert IP.live_name("shadow_books", 9911) == "shadow_books_9911.json"
    src = open(os.path.join(os.path.dirname(config.STATIC_DIR), "gateway.py"), encoding="utf-8").read()
    m = re.search(r'_LIVE_RE = re\.compile\(r"([^"]+)"\)', src)
    rx = re.compile(m.group(1))
    for ok in ("forecast_lab.json", "indicators.json", "shadow_books.json", "indicators_9911.json"):
        assert rx.match(ok), ok
    for bad in ("../secrets.json", "state.json", "indicators.json.tmp"):
        assert not rx.match(bad), bad


def test_entry_and_exit_events_are_written_before_the_state_is_pushed():
    """6 Dec (owner: "the UI should immediately display entry/exit along with the sound"): at every place the account
    buys or sells, the ENTRY / EXIT event must be on the tape before the cue plays and the state is published;
    otherwise the browser gets the trade one publish late and its sound with it."""
    src = open(os.path.join(os.path.dirname(config.STATIC_DIR), "engine_main.py"), encoding="utf-8").read()
    plays = [m.start() for m in re.finditer(r'audio\.play\("(entry|win|loss)"', src)]
    assert len(plays) >= 6
    for at in plays:
        before, after = src[max(0, at - 900):at], src[at:at + 400]
        assert re.search(r"self\.ev\(", before) and re.search(r"(ENTRY|EXIT)", before), src[at - 200:at + 80]
        if "self.publish" in after:               # nothing is added to the tape between the cue and the push
            assert "self.ev(" not in after.split("self.publish")[0], src[at:at + 300]
    js = open(os.path.join(config.STATIC_DIR, "app.js"), encoding="utf-8").read()
    body = js[js.index("function render(s)"):]
    assert body.index("tapeSound(s)") < body.index("renderTape(s)")     # the cue never waits behind a panel
    assert "tradeFlash(" in js and 'id="tradeflash"' in open(os.path.join(config.STATIC_DIR, "index.html"), encoding="utf-8").read()


# ---------------------------------------------------------------- 6 Dec: the four phases and the five scores
def test_phases_and_scores_are_bounded_named_and_do_not_look_ahead(book, full):
    from apex.engine import phases as PH
    B, _ = book
    T, R, _ = full
    P = PH.compute(T, R)
    ph = P["phase"][T.d0:]
    assert set(np.unique(ph[np.isfinite(ph)])).issubset({0.0, 1.0, 2.0, 3.0, 4.0})
    assert len(PH.PHASES) == 5 and abs(sum(w for _, _, w in PH.SCORES) - 1.0) < 1e-9 and len(PH.SCORES) == 5
    d = P["pdir"][T.d0:]
    assert (d[(ph == 0) | (ph == 1)] == 0).all()             # compression and "no phase" have no direction
    assert (d[(ph >= 2)] != 0).all()                          # the other three always have one
    for sid in [s[0] for s in PH.SCORES] + ["composite"]:
        x = P[sid][np.isfinite(P[sid])]
        assert len(x) and x.min() >= -100.0001 and x.max() <= 100.0001, sid
    T2 = B.table(180)
    P2 = PH.compute(T2, IND.compute(T2))
    for k in P2:
        a, b = P[k][:T2.n], P2[k]
        assert ((a == b) | (np.isnan(a) & np.isnan(b))).all(), k


def test_view_carries_the_phase_and_the_scores_with_their_record(book):
    B, _ = book
    cell = dict(n=200, w10=0.5, l10=0.45, h1=0.5, h2=0.5)
    rec = dict(base=dict(bull=dict(w10=0.47), bear=dict(w10=0.44)), ind={}, setup={}, count=[],
               phase_state={n: dict(share=0.2, call=cell, put=cell, **{"with": cell, "against": cell}) for n in
                            ("no phase", "compression", "pressure building", "breakthrough", "expansion")},
               scores={s: dict(cut=0.0, high_call=cell, low_put=cell) for s in ("pressure", "breakthrough", "alignment", "expansion", "continuation", "composite")})
    C, d0, Pr, sg = B.cols(200)
    v = IP._clean(IP.build_view(C, d0, Pr, sg, "2026-01-05", 200, rec))
    p = v["phase"]
    assert p["name"] in ("no phase", "compression", "pressure building", "breakthrough", "expansion") and p["share"] == 0.2
    assert [s["id"] for s in p["scores"]] == ["pressure", "breakthrough", "alignment", "expansion", "continuation"]
    assert p["composite"]["id"] == "composite" and p["composite"]["rec"]["n"] == 200     # cut 0: every value points one way
    assert (p["rec"].get("with_") or p["rec"].get("call"))["w10"] == 0.5
    json.dumps(v, allow_nan=False)
