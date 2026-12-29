"""Idea 1 (docs 179/181): day history, prominence ranking, swing AVWAP sums,
rolling 15/5/1 stages. Generated inputs only. No feed, engine, order or saved data."""
import json
from datetime import datetime

import pytest

from apex import config, dashboard_anchors as av
from apex.option_swings import GAP, OptionSwings, _Day, clock, prominent

EXP = "2026-12-29"
CE, PE = EXP+"|25000|CE", EXP+"|25000|PE"


def feed(h, upto, price, start=0, skip=(), gen=0, prev=None, keys=(CE, PE), qty0=0, avg=None, high=None):
    """One look per second. `price(i,key)` is the last trade; ten units trade each second."""
    view = None
    for i in range(start, upto):
        if i in skip:
            continue
        samples = {}
        for j, key in enumerate(keys):
            q = qty0+10*(i+1)
            row = (str(j), price(i, key), avg(i, key) if avg else 100., q)
            if high:
                row += (high(i, key), None)
            samples[key] = row
        view = h.update(i+.4, EXP, gen, samples, prev)
    return view


def spike(i, key):
    """A quiet premium with a major high in minute 10 and a small wiggle in minute 60."""
    m = i//60
    base = 100+(.4 if m % 2 else 0)+(.2 if i % 60 >= 30 else 0)
    return base+(30 if m == 10 else 3 if m == 60 else 0)


def test_swing_rank_is_prominence_not_age_and_old_swings_stay():
    h = OptionSwings()
    seen = []
    for end in range(1, 67):
        view = feed(h, end*60+1, spike, start=(end-1)*60+(1 if end > 1 else 0), keys=(CE,))
        for key, day in view["days"].items():
            for p in day.get("sig", ()):
                # No future pivot: a swing appears only once two later bars have closed.
                assert p["known"] <= view["through"]
                seen.append((view["through"], p["t"]))
    day = view["days"]["25000|CE"]
    high, = [p for p in day["sig"] if p["kind"] == "high"]
    assert high["t"] == "09:25" and high["rank"] > 20
    # The fresh 10:15 wiggle is a confirmed pivot too, and ranks far below.
    bars = h.days[CE].bars
    found = prominent([bars[m][0] for m in range(66)], [bars[m][1] for m in range(66)], [True]*66, open_left=True)
    wiggle, = [p for p in found if p["kind"] == "high" and p["i"] == 60]
    assert wiggle["importance"] < high["rank"]/5
    # The original 45-bar rule has dropped the 09:25 swing by now.
    assert all(p["t"] != "09:25" for p in view["rows"]["25000|CE"]["pivots"])
    assert min(t for t, pivot in seen if pivot == "09:25") == "09:28"
    assert day["bars"] == 66 and day["holes"] == 0 and day["breaks"] == 0


def test_prominent_is_conservative_at_a_hole_and_for_a_fresh_pivot():
    hi = [101, 101, 110, 101, 101, 101, 104, 101, 101]
    lo = [99]*9
    lo[3] = 96
    traded = [True]*9
    found = [p for p in prominent(hi, lo, traded, open_left=True) if p["kind"] == "high"]
    assert [p["i"] for p in found] == [2, 6]
    assert found[0]["prominence"] == 14 and found[1]["prominence"] == 5
    # A hole next to the pivot removes it: its second shoulder is unknown.
    assert all(p["i"] != 2 for p in prominent(hi[:3]+[None]+hi[4:], lo[:3]+[None]+lo[4:], traded))
    # Without trade in its own minute a bar cannot anchor anything.
    assert all(p["i"] != 2 for p in prominent(hi, lo, [True, True, False]+[True]*6))


def test_swing_line_uses_sums_when_rounded_averages_cannot_resolve_it():
    """40 million already traded, little since the pivot: differencing two
    two-decimal cumulative averages is off by rupees; the per-look sum is not."""
    base = 40_000_000
    state = dict(turn=base*250., qty=base)

    def avg(i, key):
        state["qty"] = base+10*(i+1)
        state["turn"] += 10*spike(i, key)
        return round(state["turn"]/state["qty"], 2)

    h = OptionSwings()
    view = feed(h, 16*60+1, spike, keys=(CE,), qty0=base, avg=avg)
    p = [x for x in view["days"]["25000|CE"]["sig"] if x["t"] == "09:25"][0]
    true = sum(10*spike(i, CE) for i in range(600, 960))/3600
    assert p["src"] == "sampled" and abs(p["line"]-true) < .05
    bars = h.days[CE].bars
    crude = (bars[15][5]-bars[9][5])/(bars[15][4]-bars[9][4])
    assert abs(crude-true) > 1
    # With ordinary volume the exact exchange turnover is used and no bound is shown.
    exact = dict(turn=0.)

    def unrounded(i, key):
        exact["turn"] += 10*spike(i, key)
        return exact["turn"]/(10*(i+1))

    h = OptionSwings()
    view = feed(h, 16*60+1, spike, keys=(CE,), avg=unrounded)
    assert view["days"]["25000|CE"]["sig"]
    assert all(x["src"] == "exchange" and "err" not in x for x in view["days"]["25000|CE"]["sig"])


def test_short_gap_is_tolerated_long_gap_is_a_hole_and_nothing_is_invented():
    h = OptionSwings()
    view = feed(h, 10*60+1, spike, skip={130, 131, 132}, keys=(CE,))
    # The original tracker restarts on one missed second and leaves a hole.
    assert None in h.tracks[CE].bars and view["rows"]["25000|CE"]["minutes"] == 9
    day = view["days"]["25000|CE"]
    assert day["bars"] == 10 and day["holes"] == 0 and day["stages"]["span"] == 10
    assert h.days[CE].bars[2][7] == 57
    h = OptionSwings()
    skip = set(range(130, 130+GAP+2))
    view = feed(h, 10*60+1, spike, skip=skip, keys=(CE,))
    day = view["days"]["25000|CE"]
    assert 2 not in h.days[CE].bars and day["bars"] == 9 and day["holes"] == 1 and day["breaks"] == 1
    assert "without a look" in day["why"] and day["stages"]["span"] == 7
    # A minute with too few looks is also a hole, even with no single long gap.
    h = OptionSwings()
    thin = {i for i in range(120, 180) if i % 4}
    view = feed(h, 5*60+1, spike, skip=thin, keys=(CE,))
    assert 2 not in h.days[CE].bars and "of 60 looks" in view["days"]["25000|CE"]["why"]


def test_reconnect_keeps_completed_minutes_and_restarts_continuity():
    h = OptionSwings()
    feed(h, 20*60+31, spike, keys=(CE,))
    view = feed(h, 30*60+1, spike, start=20*60+31, gen=1, keys=(CE,))
    day = view["days"]["25000|CE"]
    assert day["why"] == "feed reconnected" and day["holes"] == 1 and day["bars"] == 29
    assert day["stages"]["span"] == 9
    assert any(p["t"] == "09:25" for p in day["sig"])
    # A new token or a volume counter that steps back starts a new record.
    view = h.update(30*60+1.4, EXP, 1, {CE: ("other", 100., 100., 5.)})
    assert view["days"]["25000|CE"]["bars"] == 0
    # Another expiry or a clock that runs backwards clears everything.
    assert h.update(31*60, "2027-01-05", 1, {})["days"] == {}


PREV = {CE: (100., 1e6), PE: (100., 1e6)}


def owner(i, key):
    """The audit's counter-example: the put is under yesterday's line from
    09:52, off the clock grid; the call touches its line and reclaims it over
    10:07-10:12 and extends in the minute to 10:13."""
    m = i//60
    if key == PE:
        return 105. if m < 37 else 95.
    if 52 <= m < 57:
        return {52: 102., 53: 100.5, 54: 99.5, 55: 101., 56: 103.}[m]
    return 104. if m == 57 else 105. if m > 57 else 102.


def test_owner_sequence_passes_on_rolling_minutes_where_clock_blocks_fail():
    h = OptionSwings()
    view = feed(h, 58*60+1, owner, prev=PREV)
    assert view["through"] == "10:13"
    put, call = view["days"]["25000|PE"]["stages"], view["days"]["25000|CE"]["stages"]
    assert put["run"] == 21 and put["since"] == "09:52" and put["chart"] is False
    assert call["bounce"] == dict(t="10:12", ref="prior", follow=True, held=True, grid=False)
    assert call["run"] == 0
    # docs 183 C-04: that rolling pass is an early indication only. On chart candles nothing is there yet:
    # no 15m chart candle lies inside the put's run and no 5m chart candle is the call's bounce.
    assert "c15" not in put and put["c5"] is False and call["c5"] is False
    # Same minutes, original clock-aligned rule: the 09:45-10:00 block is not clean.
    assert view["rows"]["25000|PE"]["timing"]["prior"] is False
    # Two minutes on, the run covers a whole chart candle and the bounce still stands.
    view = feed(h, 60*60+1, owner, start=58*60+1, prev=PREV)
    assert view["days"]["25000|PE"]["stages"]["chart"] is True
    # The 10:00-10:15 put chart candle is now listed, with its looks. It closed after the 10:07 bounce began,
    # so the page cannot pair it with that bounce (tests/ideas184_levels.cjs), and no chart bounce is offered.
    assert view["days"]["25000|PE"]["stages"]["c15"] == [["10:15", 900, 60]]
    assert view["days"]["25000|CE"]["stages"]["c5"] is False
    later = view["days"]["25000|CE"]["stages"]["bounce"]
    # Any five completed minutes in a row may be the bounce; the newest wins.
    assert later["t"] == "10:13" and later["follow"] and later["held"]


def test_stage_is_pending_then_failed_and_a_reclaim_is_recorded():
    h = OptionSwings()
    view = feed(h, 57*60+1, owner, prev=PREV)
    assert view["days"]["25000|CE"]["stages"]["bounce"] == dict(t="10:12", ref="prior", follow=None, held=True, grid=False)

    def failed(i, key):
        m = i//60
        return (102.5 if m == 57 else 101.) if key == CE and m >= 57 else owner(i, key)
    h = OptionSwings()
    view = feed(h, 59*60+1, failed, prev=PREV)
    assert view["days"]["25000|CE"]["stages"]["bounce"]["follow"] is False

    def reclaim(i, key):
        return 101. if key == PE and i//60 >= 58 else owner(i, key)
    h = OptionSwings()
    view = feed(h, 60*60+1, reclaim, prev=PREV)
    put = view["days"]["25000|PE"]["stages"]
    assert put["run"] == 0 and put["prev"] == dict(len=21, to="10:13", why="reclaimed")
    # No previous-session line: the under-line test is absent, never assumed.
    h = OptionSwings()
    view = feed(h, 30*60+1, owner)
    assert "run" not in view["days"]["25000|PE"]["stages"]


def test_bounce_from_todays_own_line_is_named():
    """Yesterday's line sits far above after decay. Today's AVWAP is the support."""
    prev = {CE: (140., 1e6), PE: (140., 1e6)}
    h = OptionSwings()
    view = feed(h, 58*60+1, owner, prev=prev)
    assert view["days"]["25000|CE"]["stages"]["bounce"]["ref"] == "today"
    assert view["days"]["25000|CE"]["stages"]["run"] >= 21


def test_new_day_high_between_looks_enters_the_candle():
    # Every look sees 95. The exchange day high steps up twice between looks:
    # once still under the line (99.9) and once through it (100.6).
    day = _Day("t")
    for i in range(0, 181):
        top = 95. if i < 80 else 99.9 if i < 130 else 100.6
        day.observe(i, 95., 100., 10.*(i+1), (100., 1e6), top, 94.)
    assert day.bars[0][0] == 95. and day.bars[1][0] == 99.9 and day.bars[2][0] == 100.6
    assert day.bars[1][10][3] < 0 <= day.bars[2][10][3]
    assert day.wicks == 2 and day.stages(3)["run"] == 0
    assert day.stages(2)["run"] == 2


def test_quiet_contract_stays_in_the_day_candles_only():
    T = datetime(2026, 12, 22, 10, 0, tzinfo=config.IST).timestamp()
    it = dict(id=0, key="NIFTY|OPT|"+CE, kind="opt", week=0, expiry=EXP, token=1)
    row = dict(avg=98., ttq=50., ltp=100., recv_ns=int((T-.3)*1e9), ltt=T-20, high=104., low=91.)
    samples, marks, wide = {}, {}, {}
    av.observations([it], [row], T, [True], samples, marks, opened=T-2700, wide=wide)
    assert not samples and not marks
    assert wide[CE] == (1, 100., 98., 50., 104., 91.)
    row["ltt"] = T-61
    wide = {}
    av.observations([it], [row], T, [True], samples, marks, opened=T-2700, wide=wide)
    assert not wide
    del row["high"]
    row["ltt"] = T-1
    av.observations([it], [row], T, [True], samples, marks, opened=T-2700, wide=wide)
    assert wide[CE][4] is None and samples[CE] == (1, 100., 98., 50.)


def test_futures_swings_rank_by_prominence_over_the_whole_session(tmp_path):
    bars = {i: (25001+i % 2, 24999+i % 2, 25000+i % 2, 100) for i in range(140)}
    bars[10] = (25060, 25000, 25010, 300)
    bars[130] = (25006, 25000, 25001, 300)
    found = av.swings(bars, 140)
    high = [p for p in found if p["kind"] == "high"][0]
    assert high["start"] == "09:25" and high["known"] == "09:28" and high["order"] == 1
    assert high["rank"] > 10 and high["line"] == av.blend(av.average(bars, 10, 140))
    # An absent minute after the top pivot: it cannot be priced, the next one is used.
    del bars[60]
    high = [p for p in av.swings(bars, 140) if p["kind"] == "high"][0]
    assert high["start"] == "11:25" and high["order"] == 2
    assert av.swings(bars, 133) == [] or all(p["start"] != "11:25" for p in av.swings(bars, 132))


def test_earlier_session_futures_swings_need_that_sessions_own_journal(tmp_path):
    day, prev, older = "2026-12-22", "2026-12-21", "2026-12-18"
    n = config.CONTINUOUS_MINUTES

    def journal(d, spike_at, missing=None):
        lines = []
        for i in range(n):
            if i == missing:
                continue
            h = 25050. if i == spike_at else 25001.
            lines.append(json.dumps(dict(b=i, h=h, l=24999., c=25000., v=100.)))
        (tmp_path/("avwap_"+d+".jsonl")).write_text("\n".join(lines)+"\n")
    journal(prev, 40)
    journal(older, 200, missing=300)
    a = av.Anchors(day, tmp_path, tmp_path, persist=False)
    if av.month(prev) != a.month:
        pytest.skip("generated dates straddle a futures month")
    assert [p["start"] for p in a.earlier[prev]] == ["09:55"]
    assert older not in a.earlier
    now = a.open+3600
    view = a.view(now, {}, {}, (25010., 5000.), EXP, a.month)
    p, = view["future"]["earlier"]
    part = av.average(av.minutes(tmp_path/("avwap_"+prev+".jsonl"), n), 40, n)
    assert p["day"] == prev and p["kind"] == "high" and p["line"] == av.blend(part, (25010., 5000.))
    assert a.view(now, {}, {}, None, EXP, a.month)["future"]["earlier"] == []
    assert a.view(now, {}, {}, (25010., 5000.), EXP, "2027-01-28")["future"]["earlier"] == []


def test_day_packet_stays_small_for_seventy_contracts():
    keys = tuple(EXP+"|%d|%s" % (24000+50*k, rr) for k in range(35) for rr in ("CE", "PE"))
    h = OptionSwings()
    view = None
    for end in range(1, 41):
        view = feed(h, end*60+12, lambda i, k: spike(i, k)+(hash(k) % 7), start=(end-1)*60+12 if end > 1 else 0,
                    keys=keys, prev={k: (100., 1e6) for k in keys})
    assert len(view["days"]) == 70
    assert all("sig" in d and d["sig_at"] == view["through"] for d in view["days"].values())
    assert len(json.dumps(view["days"], allow_nan=False)) < 60_000
    assert clock(0) == "09:15"


def test_swing_sums_saved_at_the_close_carry_exactly_into_later_sessions(tmp_path, monkeypatch):
    """Day one saves each premium's swing sum from its pivot to the close. Day
    two extends it with that day's exchange turnover. Nothing is rebuilt."""
    h = OptionSwings()
    feed(h, 20*60+31, spike, keys=(CE,))
    rows = h.closing()[CE]
    kind, t, avg, qty, rank = [r for r in rows if r[0] == "high"][0]
    looks = range(600, 20*60+31)
    assert (kind, t) == ("high", "09:25") and qty == 10*len(looks)
    assert avg == pytest.approx(100., abs=1e-9)      # the generated exchange average is 100 throughout
    # A contract not looked at within GAP seconds is not saved.
    h.day_last += GAP+1
    assert h.closing() == {}
    day, prev, older = "2026-12-22", "2026-12-21", "2026-12-18"
    (tmp_path/("observer_close_"+prev+".json")).write_text(json.dumps(dict(
        day=prev, options={CE: [110., 4000.]}, swings={CE: [["high", "13:05", 120., 1000., 8.4], ["bad"]],
                                                         PE: "bad"})))
    (tmp_path/("observer_close_"+older+".json")).write_text(json.dumps(dict(
        day=older, options={CE: [90., 2000.]}, swings={CE: [["low", "10:40", 80., 500., 5.]]})))
    a = av.Anchors(day, tmp_path, tmp_path, persist=False)
    view = a.view(a.open+3600, {CE: (100., 3000.), PE: (50., 10.)}, {}, None, EXP, None)
    assert view["earlier"] == {"25000|CE": [
        dict(kind="high", day=prev, t="13:05", line=av.blend((120., 1000.), (100., 3000.)), rank=8.4),
        dict(kind="low", day=older, t="10:40", line=av.blend((80., 500.), (110., 4000.), (100., 3000.)), rank=5.)]}
    # The save happens only inside the last 35 seconds of the session, with the other close fields.
    b = av.Anchors(day, tmp_path, tmp_path)
    feed(b.swings, 20*60+31, spike, keys=(CE,))
    b.swings.day_last = 20*60+30
    close = b.open+config.FO_BAR_CAPACITY*60
    b.view(close-600, {CE: (100., 3000.)}, {}, None, EXP, None)
    assert not (tmp_path/("observer_close_"+day+".json")).exists()
    b.view(close-10, {CE: (100., 3000.)}, {}, None, EXP, None)
    saved = json.loads((tmp_path/("observer_close_"+day+".json")).read_text())
    assert saved["swings"][CE][0][:2] == ["high", "09:25"] and saved["options"][CE] == [100., 3000.]


def test_d229_restart_keeps_observed_swings_but_resets_all_timing(tmp_path):
    def make(persist=True):
        return av.Anchors("2026-12-28", tmp_path, tmp_path, persist=persist)

    def sample(a, slot, token=123, volume=None):
        rows = {CE: (token, spike(slot, CE), 100., volume or (slot+1)*10.)}
        return a._sample_swings(slot+.25, EXP, 3, rows, rows)["days"]["25000|CE"]

    source = make()
    for slot in range(16*60+10):
        live = sample(source, slot)
    assert len(list(source._saved_minutes(EXP))) == 16
    assert not list(source._saved_minutes("2027-01-05"))
    with source._pivot_path.open("ab") as out:
        out.write(b'[1,"2026-12-28",')
    recovered = make()
    row = sample(recovered, 20*60+20)
    assert row["sig"] == live["sig"] and row["sig"][0]["t"] == "09:25"
    assert row["sig_at"] == live["sig_at"] == "09:31"
    assert row["holes"] == 4 and row["breaks"] == 1 and "stages" not in row
    # Never stitch a different token, a reset volume series or a backup reader.
    assert sample(make(), 20*60+20, token=456)["bars"] == 0
    assert sample(make(), 20*60+20, volume=15)["bars"] == 0
    assert sample(make(False), 20*60+20)["bars"] == 0
    for slot in range(20*60+21, 22*60+9):
        row = sample(recovered, slot)
    assert row["bars"] == 17 and row["holes"] == 5
    assert row["stages"]["span"] == 1 and row["sig"][0]["t"] == "09:25"
    assert len(list(recovered._saved_minutes(EXP))) == 17
    assert sample(make(), 23*60+1)["bars"] == 17


def test_d229_recovery_rejects_bad_and_future_candles():
    sw = OptionSwings()
    good = [103, 98, 100, 101, 200, 20000, 10000, 60, True, 100]
    wrong = [[CE, 1, 0, good[:j]+[bad]+good[j+1:]]
             for j, bad in [(0, 90), (3, None), (4, float("inf")), (7, 44), (9, 700)]]
    sw.recover(EXP, 2, 2, [(0, wrong), (1, [[CE, 1, 1, good]]), (2, [[PE, 1, 2, good]])])
    assert list(sw.days) == [CE] and list(sw.days[CE].bars) == [1]
    assert sw.view(2)["days"] == {}  # no current live sample yet
