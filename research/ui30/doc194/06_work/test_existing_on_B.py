"""Dashboard-only snapshot enrichment, using the feed's row dtype without a running engine."""
import json

import numpy as np
import pytest

from apex import config
import importlib.util as _u, apex.engine
_s = _u.spec_from_file_location("apex.engine._doc194", r"D:/ApexOptions/research/ui30/doc194/06_work/fix/apex/engine/dashboard_evidence.py")
_m = _u.module_from_spec(_s); _s.loader.exec_module(_m); attach_quotes = _m.attach_quotes
from apex.table import ROW_DTYPE


NOW = 1_797_827_425
EXPIRY = "2026-12-22"


def fixture():
    snap = np.zeros(4, dtype=ROW_DTYPE)
    snap["recv_ns"] = NOW * 10**9 - np.array([250, 300, 450, 600]) * 10**6
    snap["depth_ns"] = NOW * 10**9 - np.array([400, 3500, 100, 990]) * 10**6
    snap["ltt"] = NOW - 1
    snap["ltp"] = [25201., 101., 98., 1500.]
    snap["bid"] = [25200., 100., 97., 1499.]
    snap["ask"] = [25202., 102., 99., 1501.]
    snap["bqty"] = [50, 65, 130, 20]
    snap["aqty"] = [130, 260, 195, 25]
    # Row order is arbitrary. The id in each published row controls every lookup.
    state = {"heroes": [{"id": 2}, {"id": 1}], "eq": [{"id": 3, "wn": 10.38}],
             "pos": {"qty": 65, "src": "apex_edge"}, "feed": "LIVE"}
    return state, snap


def test_enriches_only_presentation_rows_and_keeps_clocks_distinct():
    state, snap = fixture()
    original = snap.tobytes()
    attach_quotes(state, snap, NOW, 0, .25, EXPIRY, NOW - .125)
    first, second = state["heroes"]
    assert (first["age_s"], first["depth_age_s"]) == (.45, .1)
    assert (first["bid"], first["ask"], first["bqty"], first["aqty"]) == (97., 99., 130, 195)
    assert (second["age_s"], second["depth_age_s"]) == (.3, 3.5)
    assert (state["eq"][0]["age_s"], state["eq"][0]["ltp"], state["eq"][0]["wn"]) == (1., 1500., 10.38)
    assert (state["fut_bid"], state["fut_ask"], state["fut_depth_age_s"], state["fut_age"]) == (
        25200., 25202., .4, .25)
    assert (state["published_s"], state["lot_size"], state["chain_expiry"]) == (NOW, config.LOT_SIZE, EXPIRY)
    assert (state["fut_trade_age_s"], state["greek_age_s"]) == (1., .125)
    assert state["pos"] == {"qty": 65, "src": "apex_edge"}
    assert state["feed"] == "LIVE"
    assert snap.tobytes() == original
    json.dumps(state, allow_nan=False)


@pytest.mark.parametrize("bad", [-1., 0., np.nan, np.inf, -np.inf])
def test_invalid_price_or_size_not_reported_as_executable(bad):
    state, snap = fixture()
    for field in ("bid", "ask", "bqty", "aqty", "ltp"):
        snap[field][:] = bad
    attach_quotes(state, snap, NOW, 0, .25, None)
    for hero in state["heroes"]:
        assert all(hero[k] is None for k in ("bid", "ask", "bqty", "aqty"))
    assert state["eq"][0]["ltp"] is None
    assert state["fut_bid"] is state["fut_ask"] is state["chain_expiry"] is None
    json.dumps(state, allow_nan=False)


@pytest.mark.parametrize("bad", [None, -1., np.inf, np.nan])
def test_missing_or_invalid_clock_does_not_become_zero_age(bad):
    state, snap = fixture()
    snap["recv_ns"][2] = 0
    snap["depth_ns"][1] = (NOW + 1) * 10**9
    snap["recv_ns"][3] = (NOW + 5) * 10**9
    attach_quotes(state, snap, NOW, 0, bad, None)
    assert state["heroes"][0]["age_s"] is None
    assert state["heroes"][1]["depth_age_s"] is None
    assert state["heroes"][1]["age_s"] == .3
    assert state["eq"][0]["age_s"] is None
    assert state["fut_age"] is None
    json.dumps(state, allow_nan=False)


@pytest.mark.parametrize("bad", [-1., 0., np.nan, np.inf])
def test_no_valid_timestamp_no_enrichment(bad):
    state, snap = fixture()
    before = json.dumps(state)
    attach_quotes(state, snap, bad, 0, .25, EXPIRY)
    assert json.dumps(state) == before


def test_partial_read_cannot_publish_a_complete_timestamp():
    state, snap = fixture()
    state["eq"].append({"id": 100})
    with pytest.raises(IndexError):
        attach_quotes(state, snap, NOW, 0, .25, EXPIRY)
    assert "published_s" not in state


def test_no_futures_row_or_rows_of_interest():
    state = {"heroes": [], "eq": []}
    # In the absence of a futures contract, the main state may contain a fresh spot age.
    attach_quotes(state, None, NOW, None, .05, None)
    assert state["published_s"] == NOW
    assert all(state.get(k) is None for k in ("fut_bid", "fut_ask", "fut_age", "fut_depth_age_s", "fut_trade_age_s"))


def test_older_session_and_first_level_size():
    state, snap = fixture()
    snap["ltt"][1] = NOW - 86400
    snap["bpx"][2, 0], snap["bq"][2, 0] = 97., 65
    attach_quotes(state, snap, NOW, 0, .25, EXPIRY, NOW - 1, NOW - 3000, (NOW - 18) * 10**9)
    first, second = state["heroes"]
    assert (first["depth_bid"], first["depth_bqty"], first["bqty"]) == (97., 65, 130)
    assert second["age_s"] is None
    assert state["chain_stamp_s"] == NOW - 18


@pytest.mark.parametrize("stamp,expected", [
    (NOW - 120., 120.), (NOW, 0.), (NOW + 1., None), (NOW + 3., None),
    (0., None), (np.nan, None), (np.inf, None)
])
def test_last_trade_clock_independent_of_recent_quote(stamp, expected):
    state, snap = fixture()
    snap["ltt"] = stamp
    attach_quotes(state, snap, NOW, 0, .25, EXPIRY)
    assert state["fut_trade_age_s"] == expected
    assert state["eq"][0]["age_s"] == (None if expected is None else max(.6, expected))
    assert state["fut_age"] == .25
    # Executability uses quoted prices and sizes, independent of the last print.
    assert state["heroes"][1]["age_s"] == .3
    json.dumps(state, allow_nan=False)


@pytest.mark.parametrize("stamp", [None, 0., np.nan, np.inf, NOW + 1.])
def test_missing_greek_timestamp(stamp):
    state, snap = fixture()
    attach_quotes(state, snap, NOW, 0, .25, EXPIRY, stamp)
    assert state["greek_age_s"] is None
    json.dumps(state, allow_nan=False)


@pytest.mark.parametrize("stamp", [NOW - 2, NOW + .5, NOW + 2])
def test_dashboard_disallows_pre_session_and_future_prints_until_observable(stamp):
    state, snap = fixture()
    snap["ltt"] = stamp
    before = snap.tobytes()
    attach_quotes(state, snap, NOW, 0, .25, EXPIRY, open_epoch=NOW - 1)
    assert state["eq"][0]["age_s"] is state["fut_trade_age_s"] is None
    assert state["fut_age"] == .25 and snap.tobytes() == before
    attach_quotes(state, snap, NOW + 2, 0, 2.25, EXPIRY, open_epoch=NOW - 1)
    if stamp < NOW - 1:
        assert state["eq"][0]["age_s"] is state["fut_trade_age_s"] is None
    else:
        assert state["eq"][0]["age_s"] == 2.6
        assert state["fut_trade_age_s"] == NOW + 2 - stamp
    assert snap.tobytes() == before
