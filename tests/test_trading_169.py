"""Synthetic checks only. No feeds, workers, broker sessions or replay."""
import ast
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace as Box
from unittest.mock import patch

from apex import config
from apex.engine import conductor, paper, summit, summit_entry, summit_net, summit_readiness, voice

DAY = "2026-12-23"


def _lead():
    from apex.engine.summit_policy import ManagedSummit
    order = list(dict.fromkeys((*config.VARIANTS, "summit_turn")))
    return ManagedSummit(DAY, order, "conductor", "entry_plan_pressure", log_dir="")


def _book(name="conductor"):
    return paper.Book(name, config.VARIANTS.get(name, {}), DAY)


def _position(**kw):
    p = dict(src=summit.FILL, key="X", t_in=100, entry=100., rr="CE", strike=25000., lots=5, qty=325,
             time_in="10:00:00", expiry="2026-12-29", plan_day=DAY, exit_plan="premium",
             pb=dict(ext_px=25050., origin=25000., rng=50.), dir=1)
    return dict(p, **kw)


def _context():
    quote = dict(key="X", age=.1, bid=101., ask=101.05, ltp=101., id=0)
    return dict(now_s=101., now_dt=datetime(2026, 12, 23, 10), by_key={"X": quote}, spot=25050.,
                fut=25054., advisors={}, entry_fid=None, w0="2026-12-29", blackout={})


def test_effective_manager_and_invalid_quote():
    v, c = voice.Voice(), _context()
    v._record = lambda p: None
    p = _position()
    h = v._hold(c, p, 101)
    ex = {e["kind"]: e for e in h["exits"]}
    assert ex["TIME"]["at"] == "15:00" and ex["CLOCK"]["left_s"] == 1799
    assert ex["TARGET"]["price_basis"] == "print" and ex["SL"]["px"] == 90.
    p.update(src=summit.PULL, expiry=DAY, exit_plan="structure",
             conviction=dict(execution_policy=dict(source="apex_edge", premium_target_pct=20)))
    ex = {e["kind"]: e for e in v._hold(c, p, 101)["exits"]}
    assert ex["SPOT_STOP"]["px"] == 25000 and ex["SPOT_TARGET"]["px"] == 25100
    assert ex["SPOT_STOP"]["price_basis"] == "spot" and ex["TIME"]["at"] == "15:00"
    assert {"SL", "TARGET", "CLOCK"}.isdisjoint(ex)
    p.update(src=summit.ORB, exit_plan="source", orb=dict(stop=24990.))
    ex = {e["kind"]: e for e in v._hold(c, p, 101)["exits"]}
    assert ex["SL"]["px"] == 90 and ex["SPOT_STOP"]["px"] == 24990
    for bad in [dict(age=None), dict(age=-1), dict(ask=100), dict(bid=float("nan")), dict(key="Y")]:
        c["by_key"]["X"] = dict(_context()["by_key"]["X"], **bad)
        h = v._hold(c, p, 101)
        assert h["stale"] and h["ret_pct"] is None


def test_leader_council_stall_and_expiry_levels():
    v = voice.Voice()
    v._record = lambda pos: None
    params = dict(sl=.15, tp=.6)
    ad = Box(strat=Box(p=params), D=Box(dte0=True))
    eng = Box(_council_ad={summit.LEAD: ad})
    p = _position(src=summit.LEAD, exit_plan="source")
    view = lambda: {x["kind"]:x for x in v._hold(_context(), v._council_snapshot(eng, p), 101)["exits"]}
    expiry = view()
    assert expiry["TARGET"]["px"] == 160. and expiry["TARGET"]["price_basis"] == "bid"
    assert expiry["SL"]["px"] == 85. and expiry["TIME"]["at"] == "15:00"
    assert "STALL_CHECK" not in expiry and "rules" not in p
    ad.D.dte0 = False
    normal = view()
    assert "TARGET" not in normal and "15 min" in normal["STALL_CHECK"]["label"]
    p["rules"] = {"mode":"normal", "peak_bid":109.}
    assert "cleared" in view()["STALL_CHECK"]["label"]


def test_same_second_voice_account_transitions():
    v, c, cb, lead = voice.Voice(), _context(), _book(), _lead()
    books = {name: _book(name) for name in (*conductor.account_books(DAY), "summit_turn")}
    books["conductor"] = cb
    eng = Box(books=books, conductor=lead)
    v._record = v._side_now = v._conditions = v._avwap = lambda *args, **kwargs: None
    with patch.object(config, "SUMMIT_LIVE_PARALLEL", True):
        first = v.view(eng, c)
        assert first["lead"] == summit.LEAD and first["books"][-1]["state"] == "inactive"
        assert all(not r["ready"] for r in first["books"])
        cb.ctl["owner"] = dict(t=101., book=summit.FILL, key="X")
        assert v.view(eng, c)["mode"] == "PENDING"
        cb.ctl.clear()
        cb.pos = _position(entry_model=dict(action="keep", protected_override=True))
        held = v.view(eng, c)
        assert held["mode"] == "HOLDING" and "overrode" in held["commentary"]
        c["by_key"]["X"]["age"] = 9
        assert v.view(eng, c)["hold"]["stale"] == "old"
        c["by_key"]["X"]["age"] = 1
        assert not v.view(eng, c)["hold"]["stale"]
        books["summit_turn"].pos = dict(t_in=101.)
        assert "occupied" in v.view(eng, c)["commentary"]
        cb.pos["pressure_at"] = 101.
        assert "Pressure is armed" in v.view(eng, c)["commentary"]
        cb.pos["pending"] = dict(since=101.)
        assert v.view(eng, c)["mode"] == "EXITING"
        cb.pos = None
        cb.trades.append(dict(t_out=101., pnl_rs=-5., rr="CE", src=summit.LEAD, time_out="10:00:00"))
        assert v.view(eng, c)["books"][-1]["state"] == "idle"
        cb.pos = _position(t_in=101.1)
        assert v.view(eng, c)["mode"] == "HOLDING"


def test_account_transition_counters():
    c = _lead()
    for status in ("eligible", "blocked upstream", "not evaluated by Summit"):
        c._log({}, "entry_model", status=status, reading=dict(action="fallback"))
    c._log({}, "entry_model", status="eligible", reading=dict(action="keep", protected_override=True))
    c._log({}, "opposing_turn", losing=False, agreed=True)
    c._log({}, "opposing_turn", losing=True, agreed=True)
    c._log({}, "exit", reason="SUMMIT opposing pressure")
    a = c._ui_activity
    assert a["entry_eligible"] == 2 and a["entry_model"] == 4
    assert a["entry_eligible_fallback"] == a["entry_protected_override"] == 1
    assert a["entry_blocked"] == a["entry_displaced"] == 1
    assert a["opposing_turn"] == 2 and a["pressure_armed"] == a["pressure_filled"] == 1


def test_horizon_receipt_and_full_quantity():
    c, p = _context(), _position(trigger_t=100.5, t_in=101.)
    q = c["by_key"]["X"]
    snap = c["entry_snap"] = dict(depth_ns=[100.4e9], recv_ns=[100.9e9],
                                   apx=[[101.05]], aq=[[325]], bpx=[[101.]], bq=[[325]])
    assert summit_net.depth_mark(c, q, p, buy=True) is None
    snap["depth_ns"][0] = 100.8e9
    assert summit_net.depth_mark(c, q, p, buy=True) == 101.05
    snap["recv_ns"][0] = 100.2e9
    assert summit_net.depth_mark(c, q, p, buy=True) is None
    snap["recv_ns"][0] = 100.9e9
    snap["aq"][0][0] = 260
    assert summit_net.depth_mark(c, q, p, buy=True) is None
    x = dict(units=325, buy=100., fee_day=DAY)
    assert summit_entry.markout(c, "X", x, 101.)["basis"] == "as_of"
    assert summit_entry.markout(c, "X", x, 100.7)["post_horizon"]
    snap["recv_ns"][0] = 101.1e9
    assert "issue" in summit_entry.markout(c, "X", x, 101.)


def test_revision_invalidates_estimate():
    for kind in (dict, paper.ClosedTrade):
        book = _book()
        book.trades = [kind(entry=100., exit=101., qty=65, depth_net_estimate=10.) for _ in range(2)]
        assert summit_net.dashboard_totals(book)["depth_subtotal"] == 20.
        book.trades[0]["depth_net_estimate"] = None
        assert summit_net.dashboard_totals(book)["depth_subtotal"] == 10.


def test_history_shared_and_gap_labeled():
    day_ranges = (70., 80.)
    with patch.object(summit, "read_ranges", side_effect=AssertionError("unexpected disk read")):
        for prior in (day_ranges, ()):
            for _ in range(4):
                env = summit.LiveEnv({"summit_prior": prior}, {}, "X", DAY)
                assert env.prev_ranges() is prior
    t = summit.Tape(DAY)
    assert t.add(t.t_open, 25000.) and not t.add(t.t_open + 1, float("nan"))
    assert t.add(t.t_open+91, 25001.)
    assert not t.holes and t.snapshot().carried_seconds == 90
    t._resumed = True
    assert t.snapshot().carry_cause == "within_session"
    assert t.add(t.t_open+182, 25002.) and t.hole_s() == 90
    assert t.snapshot().carry_cause == "restart"


def test_missing_checkpoint_and_owner_release(tmp_path):
    with patch.object(config, "PAPER_DIR", str(tmp_path)):
        fn = tmp_path / f"conductor_{DAY}.jsonl"
        fn.write_text('{"event":"flat"}\n', encoding="utf-8")
        summit_readiness.check_restored(DAY, None)
        fn.write_text('{"event":"entry"}\n', encoding="utf-8")
        try:
            summit_readiness.check_restored(DAY, None)
        except ValueError as e:
            assert "Missing saved accounts" in str(e)
        else:
            raise AssertionError("silently reset after a fill")
    c, b = _lead(), _book()
    b.ctl["owner"] = dict(book=summit.LEAD, t=100., key="X")
    b = paper.Book.from_json(b.to_json())
    c._await_fill(b, {summit.LEAD: _book(summit.LEAD)}, _context(), b.ctl["owner"])
    assert "owner" not in b.ctl and "restarted" in c.reason and b.pos is None


def test_trigger_weather_never_replaced_by_fill():
    c = dict(_context(), weather={"breadth": -10})
    q = dict(c["by_key"]["X"], strike=25000., rr="CE", expiry="2026-12-29")
    pe = dict(t=100., key="X", weather_trig={"breadth": 17})
    with patch("apex.engine.trade_conviction.compute_trade_conviction",
               side_effect=lambda ctx, *a: dict(observed=ctx["weather"])) as cv:
        with patch.object(paper, "_signal_snapshot", return_value={}), patch.object(paper, "_entry_observers", return_value={}):
            p = paper.open_trade(_book(summit.PULL), c, q, "signal", trigger=pe)
            assert cv.called and p["conviction"]["observed"]["breadth"] == 17
            assert p["conviction"]["provenance"]["trigger_t"] == 100.
            assert c["weather"]["breadth"] == -10
            p = paper.open_trade(_book(summit.PULL), c, q, "signal", trigger=dict(pe, weather_trig=None))
            assert not p["conviction"]["observed"] and p["conviction"]["provenance"]["weather"] == "unavailable"
            for bad in (dict(pe, key="Z"), dict(pe, t=102.), dict(pe, t=float("nan"))):
                p = paper.open_trade(_book(summit.PULL), c, q, "signal", trigger=bad)
                assert p["conviction"]["provenance"]["trigger_t"] is None
                assert not p["conviction"]["observed"]


def test_held_estimate_integrity():
    from apex.engine import summit_odds as odds
    p = _position(entry_ask=99.)
    q = _context()["by_key"]["X"]
    t = dict(last="2026-12-18", n=20, won=8, days=2, bands=[{}]*5, weights=[0.]*10,
             books={summit.FILL: dict(won=1, n=3)}, proof=dict(brier=.18, flat=.24, trades=5, days=1))
    assert odds.chance(DAY, p, q, 100, table=t)["source"] == "entry reference"
    r = odds.chance(DAY, p, q, 170, table=t)
    assert r["p"] == 50 and r["price_basis"] == "top bid versus entry ask" and not r["full_quantity"]
    assert odds.chance(DAY, p, dict(q, age=True), 170, table=t)["p"] is None
    assert odds.chance(DAY, p, q, 100, table=dict(t, n=0))["p"] is None


def test_eligible_veto_once_for_repeated_admission():
    lead = _lead()
    ctx = _context()
    signal = dict(t=ctx["now_s"], key="X")
    cb = _book()
    with patch.object(conductor.AdaptiveConductor, "_check", return_value=None), patch.object(
            summit_entry, "decision", return_value=dict(veto=True, why="test", action="decline")) as check:
        for _ in range(2):
            assert lead._check(lead.members[0], signal, cb, {}, ctx, {}) == "Summit entry: test"
        assert check.call_count == 1
        assert lead._ui_activity["entry_declined"] == lead._ui_activity["entry_eligible"] == 1


def test_roster_rejects_partial_duplicate_reordered_or_changed_guard():
    from apex.engine.summit_policy import ManagedSummit
    variants = dict(config.VARIANTS)
    for n in config.SUMMIT_LIVE_BOOKS[1:]:
        variants[n] = dict(conductor=True, shadow_policy="summit")
    variants["summit_turn"] = {}
    order = [n for n in variants if n != "edge_clock"]
    lead = _lead()
    parallel = {"trial_summit": conductor.AdaptiveConductor(DAY, order, "summit", "trial_summit", log_dir=""),
                "trial_entry": ManagedSummit(DAY, order, "trial_entry", "entry", log_dir=""),
                "trial_plan_pressure": ManagedSummit(DAY, order, "trial_plan_pressure", "plan_pressure", log_dir="")}
    with patch.object(config, "VARIANTS", variants), patch.object(config, "SUMMIT_ENTRY_ENABLED", True):
        def check():
            summit_readiness.check_accounts("conductor", order, lead, parallel)
        check()
        x = parallel["trial_entry"]
        ms = x.members
        for bad in (ms[1:], [ms[0]]*len(ms), ms[::-1], [dict(ms[0], rule="R-unexpected")]+ms[1:], ms):
            x.members = bad
            if bad is ms:
                x.guards = list(lead.guards) + [("unexpected", 1)]
            try:
                check()
            except ValueError:
                pass
            else:
                raise AssertionError("corrupt roster accepted")


def test_publication_deferred_and_coalesced():
    # Exercise methods without importing engine_main's feed or starting services.
    src = Path(conductor.__file__).parents[1] / "engine_main.py"
    tree = ast.parse(src.read_text(encoding="utf-8"))
    methods = {f.name: f for f in ast.walk(tree) if isinstance(f, ast.FunctionDef)}
    calls, sent = [], []
    # docs/184: the entry and exit lines now call three module-level wording helpers, so they come along.
    group = [methods[k] for k in ("_money2", "account_entry_note", "account_exit_note", "conductor_exit_text",
                                  "_conductor_step", "_publish_lead_cycle")]
    import math
    from apex.engine import paper
    ns = dict(conductor_mod=conductor, audio=Box(play=calls.append), time=Box(monotonic=lambda: 1.), paper=paper, math=math)
    exec(compile(ast.Module(body=group, type_ignores=[]), str(src), "exec"), ns)
    engine = Box(books={"conductor": _book()}, champion="conductor", ev=lambda *a: None,
                 conductor=Box(step=lambda *a: ("entry", _position()), reason="held"),
                 publish=lambda: sent.append("frame"), _safe=lambda k, f, d: f())
    ctx = {}
    assert ns["_conductor_step"](engine, ctx)
    assert calls == ["entry"] and not sent
    ns["_publish_lead_cycle"](engine, ctx)
    ns["_publish_lead_cycle"](engine, ctx)
    assert sent == ["frame"] and engine.last_publish == 1.
    for m in methods.values():
        if any(isinstance(n, ast.Attribute) and n.attr == "_conductor_step" for n in ast.walk(m)):
            assert any(isinstance(n, ast.Attribute) and n.attr == "_publish_lead_cycle" for n in ast.walk(m))
