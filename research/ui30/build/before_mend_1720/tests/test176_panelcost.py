"""Generated worker views, mixed strike keys and single-attempt file handoff."""
from types import SimpleNamespace as NS

import numpy as np
import pytest

from apex import engine_main
from apex.engine import indpanel, moneymap


@pytest.mark.parametrize("width", [0, 1, 13, 48])
def test_money_map_matches_clean_writer_bytes_and_keeps_raw_values(width, tmp_path):
    strikes = list(range(23800, 26200, 50))
    chain = {str(k): dict(call=k * 40, put=k * 30) for k in strikes}
    quotes = {(k, side): k / 17. for k in strikes[:width] for side in ("CE", "PE")}
    mm = moneymap.Live("day", "expiry")
    mm.minute(0, 25000., chain, quotes)
    feed = {key: key[0] * 100. for key in quotes}
    view = mm.minute(1, 25020., chain, quotes, 0., feed)
    if width < len(strikes):
        assert np.isnan(view["rows"][0]["c"]["px"])
    for item in (view, mm.saved()):
        expected, actual = tmp_path / "before", tmp_path / "after"
        assert indpanel.write_json(str(expected), indpanel._clean(item))
        assert indpanel.write_panel(str(actual), item)
        assert actual.read_bytes() == expected.read_bytes()
    assert mm.view() is view
    if width < len(strikes):
        assert np.isnan(view["rows"][0]["c"]["px"])


def test_money_map_mixed_keys_feed_updates_first_occurrence():
    chain = {100: {"call": 1}, "100": {"call": 2, "put": 3}, "150": {}, 150: {"put": 4}, 200.: None}
    feed = {(100, "CE"): 25., (100, "PE"): 0., (125, "CE"): 8., (150, "CE"): -1.,
            (np.int64(150), "PE"): 9., (200, "PE"): np.nan, (250, "CE"): 18.}
    mm = moneymap.Live("day", "expiry")
    v = mm.minute(0, 130., chain, {}, oi_feed=feed)
    assert [(row["k"], row["c"]["oi"], row["p"]["oi"]) for row in reversed(v["rows"])] == [
        (100, 25., 0.), (100, 2., 3.), (150, 0., 9.), (150, 0., 4.), (200, 0., 0.)]
    assert v["n_feed"] == 3


@pytest.mark.parametrize("value", [1., np.float64(np.nan), -np.inf, np.float32(np.inf)])
def test_minute_writes_preserve_scalars_and_do_not_retry_io(monkeypatch, value):
    view = {"name": "NaN & \u20b9", "nested": [(np.int32(2), np.float32(.1), np.bool_(True), -0., value)]}
    monkeypatch.setattr(indpanel, "_write_payload", lambda _, text: text)
    expected = indpanel.write_json("", indpanel._clean(view))
    writes = []

    def fail(path, text):
        writes.append((path, text))
        raise ValueError("file error")

    monkeypatch.setattr(indpanel, "_write_payload", fail)
    with pytest.raises(ValueError, match="file error"):
        indpanel.write_panel("unused", view)
    assert writes == [("unused", expected)]


@pytest.mark.parametrize("failure", [None, "map", "book"])
def test_worker_keeps_both_writes_in_order_and_releases_on_error(monkeypatch, failure):
    e = engine_main.Engine.__new__(engine_main.Engine)
    e.day, e.w0, e.mode = "day", "expiry", "live"
    e.moneymap = moneymap.Live(e.day, e.w0)
    e.pressure = NS(oi={"100": {"call": 20., "put": 10.}}, expiry=e.w0, chain_age=2.)
    e._mm_path, e._mm_m = "map", -1
    d = NS(t_open=0., i=0, fwd=[100.], col={(100, "CE"): 0},
           bid=np.array([[2.]]), ask=np.array([[3.]]), oi=np.array([[21.]]))
    jobs, writes, errors = [], [], []

    def write(path, text):
        writes.append(path)
        if path == failure:
            raise OSError("disk")
        return False  # Refused replace still permits the second file.

    monkeypatch.setattr(engine_main, "threading", NS(Thread=lambda target, **_: NS(start=lambda: jobs.append(target))))
    monkeypatch.setattr(engine_main, "log", errors.append)
    monkeypatch.setattr(moneymap, "book_path", lambda _: "book")
    monkeypatch.setattr(indpanel, "_write_payload", write)
    e._moneymap_feed(60., d, True)
    assert e._mm_busy and len(jobs) == 1 and not writes
    jobs.pop()()
    assert not e._mm_busy
    assert writes == (["map"] if failure == "map" else ["map", "book"])
    assert len(errors) == int(failure is not None)
    assert e.moneymap.err == ("OSError('disk')" if failure else None)
