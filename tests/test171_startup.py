"""Offline startup and subscription checks. No feed constructor or network."""
from datetime import date, datetime
from types import SimpleNamespace

import pytest

import run_apex
from apex import feed_breeze as fb


def test_message_only_sdk_ack_is_accepted():
    assert fb._subscription_ok({"message": "Stock ['1.1!5', '4.2!130'] subscribed successfully"})


@pytest.mark.parametrize("raises", [True, False])
def test_failed_teardown_keeps_handler_until_disconnect(raises):
    def disconnect():
        if raises:
            raise OSError("refused")
    h = SimpleNamespace(sio=SimpleNamespace(connected=True, disconnect=disconnect))
    client = SimpleNamespace(sio_rate_refresh_handler=h)
    assert fb.drop_stream(client) is False
    assert client.sio_rate_refresh_handler is h
    h.sio.connected = False
    assert fb.drop_stream(client) is True
    assert client.sio_rate_refresh_handler is None


def test_old_socket_cannot_overlap_new_join(stream, monkeypatch):
    monkeypatch.setattr(fb, "drop_stream", lambda b: False)
    monkeypatch.setattr(fb, "connect_stream", lambda b: pytest.fail("old socket still alive"))
    stream._nap = lambda wait: True
    assert stream.connect() is False
    assert stream.t.c("feed_state") == 4


@pytest.mark.parametrize("token,valid", [("4.2!100",True), ("4.2!101", False),
                                         ("1.2!100",False), ("4.2!x!100",False)])
def test_primary_depth_requires_same_contract(stream, token, valid):
    stream.token = lambda *args: ("4.1!100", token)
    i = stream.add("FO", "opt", "NIFTY", "NFO", "NIFTY", depth=True)
    row = stream.reg.items[i]
    assert row["token"] == "4.1!100"
    assert row.get("depth_token") == (token if valid else None)


def test_four_account_default_respects_explicit_controls(monkeypatch):
    env = {}
    monkeypatch.setattr(run_apex, "os", SimpleNamespace(environ=env))
    assert run_apex.child_env("live", "private")["APEX_SUMMIT_LIVE"] == "entry_plan_pressure"
    assert "APEX_SUMMIT_LIVE" not in run_apex.child_env("sim", "private")
    assert not env
    for key, value in (("LIVE", "0"), ("COMPARISON", "entry"), ("FEATURES", "plan_pressure")):
        env.clear()
        env["APEX_SUMMIT_" + key] = value
        actual = run_apex.child_env("live", "private")
        assert {k: v for k, v in actual.items() if k.startswith("APEX_SUMMIT_")} == env


@pytest.fixture
def stream(monkeypatch):
    f = fb.BreezeFeed.__new__(fb.BreezeFeed)
    fields = {"rec_state": 1, "feed_state": 2}
    f.t = SimpleNamespace(c=lambda k: fields.get(k, 0), set=fields.__setitem__, rows={"ltp": [25000.]})
    f.reg = fb.Registry()
    f.subscribed = set()
    f.w0 = date(2026, 12, 29)
    f.band_center = 25000
    f.replies, f.calls, f.writes = [], [], []
    f.rec = SimpleNamespace(put=lambda *args: f.writes.append(args[0]))
    f.reg.save = lambda t: f.writes.append("save")
    f.now = 100.
    monkeypatch.setattr(fb, "time", SimpleNamespace(time=lambda: f.now, monotonic=lambda: f.now,
        time_ns=lambda: int(f.now*1e9), sleep=lambda s: None))
    monkeypatch.setattr(fb.config, "now_ist", lambda: datetime(2026, 12, 23, 10))
    monkeypatch.setattr(fb, "connect_stream", lambda client: None)
    monkeypatch.setattr(fb, "drop_stream", lambda client: None)
    monkeypatch.setattr(fb, "log", lambda line: None)

    def subscribe(stock_token):
        f.calls.append(stock_token)
        answer = f.replies.pop(0) if f.replies else {"message": "ok"}
        if isinstance(answer, Exception):
            raise answer
        return answer

    f.breeze = SimpleNamespace(subscribe_feeds=subscribe)
    return f


def option(f, strike, rr):
    key = f"NIFTY|OPT|{f.w0}|{strike}|{rr}"
    ident = str(strike * 2 + int(rr == "PE"))
    f.reg.add(key, "opt", "NIFTY", "4.1!" + ident, strike, "call" if rr == "CE" else "put",
              f.w0.isoformat(), week=0, rr=rr)
    f.token = lambda *args: (f"4.1!{2*int(args[4])+int(args[5]=='put')}",
                             f"4.2!{2*int(args[4])+int(args[5]=='put')}")
    return "4.2!" + ident


@pytest.mark.parametrize("reply", [{"Error": "denied"}, {"error": "down"}, {"Success": False},
                                    {"success": False}, {"Status": 503}, {}, None,
                                    {"success": "false"}, {"message": "Stock not subscribed"},
                                    {"message": "Subscription failed"}, {"message": "Socket not connected"},
                                    {"message": ""}, {"Error": None}])
def test_declined_batch_never_makes_feed_live(stream, reply):
    f = stream
    f.reg.add("NIFTY|SPOT", "spot", "NIFTY", "1.1!5", seg="eq")
    f.replies = [reply, {"message": "ok"}]
    pauses = []
    f._nap = lambda s: pauses.append((s, f.t.c("feed_state"), set(f.subscribed))) or True
    assert f.connect()
    assert pauses == [(2, 1, set())]
    assert f.t.c("feed_state") == 2 and f.calls == [["1.1!5"], ["1.1!5"]]


@pytest.mark.parametrize("reply", [None, {"Error": "down"}, RuntimeError("offline")])
def test_band_failure_retries_only_unjoined_primary_without_registry_churn(stream, reply):
    f = stream
    for i in range(51):
        f.reg.add(f"name{i}", "eq", "example", f"1.1!{i}", seg="eq")
    f.replies = [{"message": "ok"}, reply, {"Success": True}]
    assert f._save_registry()
    assert len(f.subscribed) == 50
    f.maybe_recenter()
    assert len(f.calls) == 2
    f.now += 31
    f.maybe_recenter()
    f.now += 31
    f.maybe_recenter()
    assert f.calls[1:] == [["1.1!50"], ["1.1!50"]]
    assert len(f.subscribed) == 51 and f.writes == ["save", "reg"]


@pytest.mark.parametrize("held", [(24700, "CE"), (25300, "PE")])
def test_full_matrix_reserves_last_slot_for_exact_held_and_rejoins_after_reconnect(stream, held):
    f = stream
    f.reg.add("NIFTY|SPOT", "spot", "NIFTY", "1.1!5", seg="eq")
    for side, d in [("CE", -1), ("PE", 1)]:
        for j in (-1, 0, 1, 2):
            option(f, 25000 + 50*d*j, side)
    target = option(f, *held)
    f._dashboard_depths = {f"4.2!{i}" for i in range(7)}
    f.subscribed.update(f._dashboard_depths)
    f.t.set("display_atm", 100_025_000)
    f.t.set("display_held", 100_000_000 + 2*held[0] + int(held[1] == "PE"))
    f.maybe_recenter()
    assert f.calls == [[target]]
    assert len(f._dashboard_depths) == 8
    assert f.reconnect()
    assert len(f.calls[1]) == 10 and all(".1!" in tok for tok in f.calls[1])
    f.maybe_recenter()
    assert len(f.calls) == 3 and target in f.calls[2] and len(f.calls[2]) == 8
    assert all(not row.get("depth_token") for row in f.reg.items)


@pytest.mark.parametrize("reply", [{}, {"Status": 500, "Success": None}, {"success": False}])
def test_optional_rejection_cannot_consume_capacity(stream, reply):
    f = stream
    target = option(f, 24700, "CE")
    f.replies = [reply, {"Success": True}]
    f.follow_dashboard_depth(25000, (24700, "CE"))
    assert not f.subscribed
    f.now += 5
    f.follow_dashboard_depth(25000, (24700, "CE"))
    assert len(f.calls) == 1
    f.now += 26
    f.follow_dashboard_depth(25000, (24700, "CE"))
    assert f.subscribed == f._dashboard_depths == {target}
    assert f.calls == [[target], [target]]


def test_malformed_spot_cannot_kill_feed_or_move_band(stream):
    f = stream
    f.reg.add("NIFTY|SPOT", "spot", "NIFTY", "1.1!5", seg="eq")
    for bad in [float("nan"), float("inf"), float("-inf"), 0., -100.]:
        f.t.rows["ltp"][0] = bad
        f.maybe_recenter()
        assert getattr(f, "_recenter_since", None) is None
    assert not f.calls and f.band_center == 25000


def test_last_partial_join_cannot_keep_the_failed_connection_alive(stream, monkeypatch):
    f = stream
    for i in range(51):
        f.reg.add(f"name{i}", "eq", "example", f"1.1!{i}", seg="eq")
    f.replies = [{"message": "ok"}, {"Error": "down"}] * 7
    f.breeze.connected = False
    monkeypatch.setattr(fb, "drop_stream", lambda client: setattr(client, "connected", False))
    monkeypatch.setattr(fb, "connect_stream", lambda client: setattr(client, "connected", True))
    f._nap = lambda seconds: True
    assert not f.connect()
    assert f.t.c("feed_state") == 4 and not f.breeze.connected and not f.subscribed
    assert f.reconnect()
    assert f.t.c("feed_state") == 2 and f.breeze.connected and len(f.subscribed) == 51



@pytest.mark.parametrize("bad_depth", ["1.2!49400", "4.1!49400", "4.2!x!49400", "49400",
                                       "4.2!49401", None, 49400])
def test_bad_pair_does_not_consume_slots_or_abort_a_valid_role(stream, bad_depth):
    f = stream
    target = option(f, 24700, "CE")
    other = option(f, 25000, "PE")
    lookup = f.token
    f.token = lambda *args: ("4.1!49400", bad_depth) if args[4] == "24700" else lookup(*args)
    f.follow_dashboard_depth(25000, (24700, "CE"))
    assert f.calls == [[other]] and target not in f.subscribed
    f.now += 3
    f.token = lookup
    f.follow_dashboard_depth(25000, (24700, "CE"))
    assert f.calls == [[other], [target]]


def test_stale_missing_duplicate_or_backlogged_held_does_not_join(stream):
    f = stream
    f.reg.add("NIFTY|SPOT", "spot", "NIFTY", "1.1!5", seg="eq")
    f.t.set("display_atm", 100_025_000)
    f.t.set("display_held", 100_049_400)
    f.maybe_recenter()  # held key absent
    target = option(f, 24700, "CE")
    idx = f.reg.by_token["fo"]["49400"]
    f.reg.by_token["fo"]["49400"] = idx + 1
    f.now += 2
    f.maybe_recenter()
    f.reg.by_token["fo"]["49400"] = idx
    f.now += 3
    f.maybe_recenter()  # both hints stale
    f.t.set("display_atm", 105_025_000)
    f.maybe_recenter()  # only held stale
    f.now += 2
    f.t.set("display_held", 107_049_400)
    f.t.set("rec_backlog", 1)
    f.maybe_recenter()
    f.t.set("rec_backlog", 0)
    f.now += 10
    f.t.set("display_atm", 117_025_000)
    f.t.set("display_held", 117_049_400)
    assert not f.calls
    f.maybe_recenter()
    assert f.calls == [[target]]


def test_pending_primary_precedes_optional_and_waits_for_connected_session(stream, monkeypatch):
    f = stream
    f.reg.add("NIFTY|SPOT", "spot", "NIFTY", "1.1!5", seg="eq")
    target = option(f, 24700, "CE")
    f.replies = [{"Error": "rejected"}, None, {"Success": True}]
    assert f._save_registry()
    f.t.set("display_atm", 100_025_000)
    f.t.set("display_held", 100_049_400)
    f.maybe_recenter()
    f.now += 30
    f.t.set("feed_state", 3)
    f.maybe_recenter()
    assert len(f.calls) == 1
    f.t.set("feed_state", 2)
    f.maybe_recenter()
    assert len(f.calls) == 2
    f.now += 30
    monkeypatch.setattr(fb.config, "now_ist", lambda: datetime(2026, 12, 23, 16))
    f.maybe_recenter()
    assert len(f.calls) == 2
    monkeypatch.setattr(fb.config, "now_ist", lambda: datetime(2026, 12, 23, 11))
    f.t.set("display_atm", 160_025_000)
    f.t.set("display_held", 160_049_400)
    f.maybe_recenter()
    assert f.calls == [["1.1!5", "4.1!49400"]]*3 + [[target]]

