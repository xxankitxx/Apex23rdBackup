"""Protect book order, entry observations, tail accounting and the panel writer."""
import json
from datetime import datetime
from types import SimpleNamespace

from apex import config, engine_main
from apex.engine import conductor, indpanel, paper, weather, weather4


def _book(name, **params):
    return paper.Book(name, params, "2026-12-21")


def _ctx():
    dt = datetime(2026, 12, 21, 10, 30, tzinfo=config.IST)
    return dict(now_dt=dt, now_s=dt.timestamp(), w0="2026-12-22", spot=25200., fut=25210.,
                fires={"cur": {}, "prev": {"PE": 1}}, _step_cache={"counts": [0, 0]})


OPT = dict(key="NIFTY|OPT|2026-12-22|25200|CE", id=42, strike=25200., rr="CE",
           expiry="2026-12-22", ltp=90., ask=90.1, bid=89.9, age=.1, delta=.51,
           iv=13.2, gamma=.002, theta_min=-.06)


def test_shared_quote_keeps_distinct_triggers_and_per_book_history(monkeypatch):
    ctx = _ctx()
    a, b = _book("a"), _book("b")
    a.ctl["trig_str"] = 18.
    b.ctl["trig_str"] = 33.
    b.trades.append(dict(pnl_rs=-30., t_out=ctx["now_s"]-5, rr="CE", ret_pct=-1.))
    ctx["_books"] = {"a": a, "b": b}
    monkeypatch.setattr(paper, "save_status", lambda: {"last_ms": 1.})
    paper.request_entry(a, ctx, OPT, "first trigger")
    monkeypatch.setattr(paper, "save_status", lambda: {"last_ms": 2.})
    paper.request_entry(b, ctx, dict(OPT), "second trigger")
    one, two = [book.ctl["pending_entry"]["weather_trig"] for book in (a,b)]
    assert one is not two and ctx["_step_cache"]["counts"] == [2, 1]
    assert [one["trigger"], two["trigger"]] == ["first", "second"]
    assert [one["trig_str"], two["trig_str"]] == [18, 33]
    assert [one["agree_same"], two["agree_same"]] == [0, 1]
    assert [one["n_today"], two["n_today"]] == [0, 1]
    assert [one["all_n_today"], two["all_n_today"]] == [1, 0]
    assert [one["save_last_ms"], two["save_last_ms"]] == [1., 2.]
    assert one["lin_rule_hash"] == two["lin_rule_hash"]
    assert not any(k.endswith("_error") for k in one)
    one["vega"] = -8
    assert two["vega"] != -8


def test_quote_changes_and_time_changes_invalidate_observations(monkeypatch):
    monkeypatch.setattr(paper, "save_status", lambda: {})
    ctx = _ctx()
    book = _book("one")
    for change in ({}, {}, {"ask": 91.}, {"age": 2.}, {"iv": 15.}, {"rr": "PE"}):
        opt = dict(OPT, **change)
        direction = 1 if opt["rr"] == "CE" else -1
        expected = weather.photo(dict(ctx, _step_cache=None), direction, opt, book)
        assert weather.photo(ctx, direction, opt, book) == expected
    ctx["now_s"] += .05
    weather.photo(ctx, 1, OPT, book)
    ctx["spot"] += .1
    weather.photo(ctx, 1, OPT, book)
    assert ctx["_step_cache"]["counts"] == [8, 1]


def test_peer_snapshot_updates_inside_same_step():
    ctx = _ctx()
    books = ctx["_books"] = {name:_book(name) for name in ("a_one","a_two","b")}
    generated = books["gen_x"] = _book("gen_x", gen="generated")
    twin = books["twin"] = _book("twin", twin=True)
    a, other = books["a_one"], books["a_two"]
    ctx["by_key"] = {OPT["key"]: OPT}
    def add(book, n):
        book.trades.append(dict(t_out=ctx["now_s"]-1, pnl_rs=n, rr="CE"))
    def get(book):
        out = {}
        weather4._p_books(out, ctx, 1, OPT, book, {}, {}, 25200, ctx["now_s"])
        return out
    for b in books.values():
        add(b, 1)
    for n in [-1, -1, -1, -1]:
        add(other, n)
    x = get(a)
    assert x["all_n_today"] == 6 and x["all_win_today"] == .333
    assert x["all_last5_same_win"] == 1 and x["all_last_same_won"]
    assert get(generated)["all_n_today"] == get(twin)["all_n_today"] == 8
    assert get(other)["all_n_today"] == 2
    other.pos = dict(key=OPT["key"], entry=89.)
    y = get(a)
    assert y["fam_busy"] == y["held_same"] == y["held_same_winning"] == 1
    assert get(other)["held_same"] == 0
    other.pos = None
    add(books["b"], -1)
    z = get(a)
    assert z["all_n_today"] == 7 and not z["all_last_same_won"] and z["fam_busy"] == 0
    assert z["all_last5_same_win"] == 1


def test_slow_tick_evidence_is_bounded_and_pairs_phases_with_same_tick():
    eng = engine_main.Engine.__new__(engine_main.Engine)
    eng.now_dt = _ctx()["now_dt"]
    eng.t = SimpleNamespace(last_torn=0)
    eng._thread_ms = 216.
    eng._feed_updates = 370
    eng._trigger_stats = (55, 53)
    lp = {}
    for ms in [101, 300, 301, 335, 375, 501, 610, 411]:
        eng._tail_sample(lp, ms, {"step:books": .26, "book:x": .22, "step:market": .02})
    assert lp["tail"]["over100"] == 8
    assert sum(lp["tail"]["over300_by_phase"].values()) == 6
    worst = lp["tail"]["worst"]
    assert len(worst) == 5 and worst[0]["ms"] == 610
    assert worst[0]["photos"] == 55 and worst[0]["reused"] == 53
    assert worst[0]["thread_cpu_ms"] == 216 and worst[0]["feed_updates_during_tick"] == 370
    assert worst[0]["phases_ms"]["unattributed"] == 330  # nested book time isn't additive


def test_snapshot_bytes_still_match_existing_panel_protocol(tmp_path):
    path = tmp_path / "panel.json"
    data = {"value": [None, 0, 1.25, True, "₹", "आ"], "nested": {"x": "a\nb"}}
    assert indpanel.write_json(str(path), data)
    assert path.read_bytes() == json.dumps(data, separators=(",", ":")).encode("utf8")


def test_fill_copies_isolate_evidence_and_preserve_internal_aliases():
    import copy
    extra = {"evidence": [0, 3]}
    photo = dict(value=0.01, code="CE", ok=True, n=1, missing=None, nested=extra)
    source = dict(entry=98.5, weather_trig=photo, other=photo, detail=extra, pending={"t": 0})
    first, second = [conductor._copy_position(source) for _ in range(2)]
    assert first == second == copy.deepcopy(source)
    assert first["weather_trig"] is first["other"] and first["weather_trig"]["nested"] is first["detail"]
    first["detail"]["evidence"].append(2)
    first["other"]["n"] = 0
    first["pending"]["t"] = 2
    assert second == source and extra["evidence"] == [0, 3] and photo["n"] == 1
    for value in (None, [extra], {1: extra}):
        src = {"weather_trig": value}
        assert conductor._copy_position(src) == copy.deepcopy(src)


def test_account_logs_flush_each_step_reopen_and_release(tmp_path):
    path = tmp_path / "conductor_2026-12-21.jsonl"
    account = conductor.Conductor("2026-12-21", [], log_dir=str(tmp_path))
    eng = engine_main.Engine.__new__(engine_main.Engine)
    eng.conductor, eng.shadow_conductors = account, {}
    eng._account_logs(True)
    def logged():
        return [json.loads(line)["event"] for line in path.read_text("utf8").splitlines()]
    try:
        account._log(_ctx(), "A")
        first = account._log_handle
        assert first and logged() == ["A"]
        account._log(_ctx(), "B")
        assert first is account._log_handle and logged() == ["A", "B"]
        first.close()
        account._log(_ctx(), "C")
        assert first is not account._log_handle and logged() == ["A", "B", "C"]
        last = account._log_handle
    finally:
        eng._account_logs(False)
    assert last.closed and account._log_handle is None
    account._log(_ctx(), "D")
    assert logged() == ["A", "B", "C", "D"] and account._log_handle is None
    with path.open("rb") as fh:
        initial = fh.read()
    path.rename(path.with_suffix(".first"))
    restarted = conductor.Conductor("2026-12-21", [], log_dir=str(tmp_path))
    for event in ("A", "B", "C", "D"):
        restarted._log(_ctx(), event)
    assert path.read_bytes() == initial


def test_log_open_failure_retries_the_batch_in_order(tmp_path):
    folder = tmp_path / "unavailable"
    account = conductor.Conductor("2026-12-21", [], log_dir=str(folder))
    account.keep_log_open(True)
    try:
        account._log(_ctx(), "first")
        assert len(account._rows) == 1 and account._log_handle is None
        folder.mkdir()
        account._log(_ctx(), "next")
        assert not account._rows
        data = (folder / "conductor_2026-12-21.jsonl").read_text("utf8")
        assert [json.loads(line)["event"] for line in data.splitlines()] == ["first", "next"]
    finally:
        account.keep_log_open(False)
