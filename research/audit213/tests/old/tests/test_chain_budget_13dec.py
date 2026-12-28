"""13 Dec 2026: the broker's own daily allowance for the whole-chain call (it refused after 518 to 594 calls; the feed
ran out at 14:34 on 11 Dec). The allowance is now spread to the close and the broker's reason is logged."""
import json

from apex import config, feed_breeze as FB
from tests.test_wp1 import _fake_feed

H = 3600


def test_wait_spreads_the_allowance_to_the_close():
    assert FB.chain_wait_s(8 * H + 60, 2) == config.CHAIN_PREOPEN_POLL_S            # 08:01: slow before the open
    assert FB.chain_wait_s(8 * H + 55 * 60, 8) == 300                               # never past CHAIN_FULL_FROM
    assert FB.chain_wait_s(9 * H - 30, 8) == config.CHAIN_POLL_S
    w = FB.chain_wait_s(9 * H, 10)                                                  # 245 polls for 405 minutes
    assert abs(w - 405 * 60 / 245) < 1e-9 and config.CHAIN_POLL_S < w < 3 * config.CHAIN_POLL_S   # still fresh for the engine (stale at 3x)
    assert FB.chain_wait_s(15 * H, 100) == config.CHAIN_POLL_S                      # plenty left: never faster than the base
    assert FB.chain_wait_s(16 * H, 100) == config.CHAIN_POLL_S
    assert FB.chain_wait_s(12 * H, config.CHAIN_DAY_CALLS) is None and FB.chain_wait_s(12 * H, config.CHAIN_DAY_CALLS - 1) is None
    assert config.CHAIN_DAY_CALLS < 518                                             # the lowest count the broker refused at


def test_a_whole_day_from_an_early_start_reaches_the_close():
    for start in (8 * H + 60, 8 * H + 40 * 60, 9 * H + 10 * 60, 11 * H):            # 08:01 (11 Dec), 08:40, 09:10, a mid-day restart
        t, used, last = start, 0, None
        while t < 15 * H + 45 * 60:
            w = FB.chain_wait_s(t, used)
            assert w is not None, (start, t, used)
            used += 2; last = t; t += w
        assert used <= config.CHAIN_DAY_CALLS and 15 * H + 45 * 60 - last < 3 * config.CHAIN_POLL_S


def test_ledger_counts_chain_calls_and_keeps_them_over_a_restart(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DATA_DIR", str(tmp_path))
    t = type("T", (), {"set": lambda self, k, v: None})()
    a = FB.RestLedger(t)
    assert a.take() and a.take(chain=True) and a.take(chain=True)
    assert (a.n, a.chain) == (3, 2)
    assert json.load(open(tmp_path / "rest_ledger.json")) == {"day": a.day, "n": 3, "chain": 2}
    b = FB.RestLedger(t)
    assert (b.n, b.chain) == (3, 2)
    (tmp_path / "rest_ledger.json").write_text(json.dumps({"day": a.day, "n": 7}))  # a file from before this change
    assert FB.RestLedger(t).chain == 0


def test_a_refusal_is_named_and_stops_the_asking(monkeypatch):
    said = []
    monkeypatch.setattr(FB, "log", said.append)
    ref = {"Status": 5, "Error": "Limit exceed: API call per day: "}
    f = _fake_feed({"call": ref, "put": ref})
    f.poll_chain(); f.poll_chain()
    assert f._chain_refused and f.t.c("chain_version") == 0
    assert len(said) == 1 and "Limit exceed: API call per day" in said[0] and "partial" not in said[0]
    f = _fake_feed({"call": {"Status": 500, "Error": "Server busy"}, "put": {}})    # another error: logged, asked again later
    f.poll_chain()
    assert not getattr(f, "_chain_refused", False) and "Server busy" in said[-1]
