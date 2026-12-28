"""Hand-built fill frames only. No market session or replay."""

from copy import deepcopy
from datetime import datetime
import json
from types import SimpleNamespace
import unittest

from apex import config
from apex.engine import conductor, paper
from apex.engine.summit_entry import fees
from research.audits.doc210.net import NetLedger


DAY = "2026-12-28"
NOW = datetime(2026, 12, 28, 10, tzinfo=config.IST).timestamp()
KEY = "NIFTY|OPT|2026-12-29|25000|CE"


def frame(t=NOW, bid=99., ask=100., age=0., depth=False):
    row = dict(key=KEY, id=0, bid=bid, ask=ask, ltp=ask, age=age)
    snap = None
    if depth:
        stamp = round((t - age) * 1e9)
        snap = dict(recv_ns=[stamp], depth_ns=[stamp], apx=[[ask, ask + 1]], aq=[[65, 2000]],
                    bpx=[[bid, bid - 1]], bq=[[65, 2000]])
    return dict(now_s=t, now_dt=datetime.fromtimestamp(t, config.IST), fut=25000.,
                by_key={KEY: row}, entry_snap=snap)


def signal(t=NOW):
    return dict(key=KEY, qty=65, entry=100., t_in=t, trigger_t=t-1)


class NetTests(unittest.TestCase):
    def setUp(self):
        self.book = paper.Book("signal", {}, DAY)
        self.cash = NetLedger(DAY)

    def test_independent_sizing_and_close_then_reopen_on_one_step(self):
        b, cash = self.book, self.cash
        b.pos = signal()
        first = frame(depth=True)
        before = deepcopy((b.to_json(), first))
        cash.update(b, first)
        self.assertEqual((b.to_json(), first), before)
        b.trades.append(dict(b.pos, t_out=NOW+1, exit=90.))
        b.pos = signal(NOW+1)
        cash.update(b, frame(NOW+1, bid=90., ask=100., depth=True))
        a = cash.trades[0]
        self.assertEqual((a["qty"], a["fill_in"], a["fill_out"]), (975, "sweep", "sweep"))
        self.assertAlmostEqual(a["fill_entry"], (65*100 + 910*101)/975)
        self.assertAlmostEqual(a["fill_exit"], (65*90 + 910*89)/975)
        self.assertTrue(cash.summary()["open"])
        self.assertEqual(cash.summary()["net"], a["net_rs"])
        b.trades.append(dict(b.pos, t_out=NOW+2, exit=111.))
        b.pos = None
        cash.update(b, frame(NOW+2, 110., 111.))
        cash.update(b, frame(NOW+2, 110., 111.))
        second = cash.trades[1]
        self.assertEqual(second["capital_before"], a["capital_after"])
        self.assertEqual(second["qty"], 845)
        self.assertEqual((cash.summary()["trades"], cash.summary()["touch"]), (2, 1))
        self.assertEqual((cash.summary()["wins"], cash.summary()["losses"]), (1, 1))
        self.assertEqual((b.capital, b.trades[1]["qty"]), (100_000., 65))
        json.dumps([cash.summary(), cash.trades], allow_nan=False)

    def test_account_round_trip_matches_real_paper_charges(self):
        account = paper.Book("test", {"conductor": True}, DAY)
        ctx = frame()
        conductor.Conductor._open(SimpleNamespace(name="test", day=DAY), account,
                                  signal(), ctx, {"book": "signal"})
        t = paper.close_trade(account, ctx, 101., "fixture", ctx["by_key"][KEY])
        self.cash.update(account, ctx)
        s = self.cash.summary()
        self.assertEqual((s["net"], s["fees"]), (t["net_rs"], t["fees_rs"]))
        self.assertGreater(t["pnl_rs"], 0)
        self.assertEqual((s["touch"], s["losses"]), (2, 1))
        t["net_rs"] += 1
        other = NetLedger(DAY)
        other.update(account, ctx)
        self.assertIsNone(other.summary()["net"])

    def test_pending_and_fee_limited_signal_round_trip(self):
        b = self.book
        b.ctl["pending_entry"] = {"key": KEY}
        self.cash.update(b, frame())
        self.assertTrue(self.cash.summary()["pending"])
        b.ctl.clear()
        b.trades.append(dict(signal(), t_out=NOW, exit=110.))
        self.cash.update(b, frame(ask=102.55))
        self.assertLessEqual(975*102.55, 100_000.)
        self.assertGreater(975*102.55 + fees(975, 975*102.55, True, DAY), 100_000.)
        self.assertEqual(self.cash.trades[0]["qty"], 910)
        self.assertFalse(self.cash.summary()["pending"])

    def test_unaffordable_signal_does_not_spend_or_poison_cash(self):
        self.book.trades.append(dict(signal(), t_out=NOW, exit=1600.))
        self.cash.update(self.book, frame(bid=1599., ask=1600.))
        self.assertEqual(self.cash.summary()["unaffordable"], 1)
        self.book.trades.append(dict(signal(NOW+1), t_out=NOW+1, exit=99.))
        self.cash.update(self.book, frame(NOW+1))
        self.assertEqual(self.cash.summary()["trades"], 1)
        self.assertEqual(self.cash.trades[0]["capital_before"], 100_000.)

    def test_bad_frames_and_native_exit_flags_are_permanent(self):
        for ctx, flag in [(frame(age=6.), None), (frame(NOW+1), None), (frame(bid=1.), None),
                          *((frame(), f) for f in ("unpriced", "adjustment", "stale_exit",
                                                    "unresolved", "late_source_exit"))]:
            with self.subTest(ctx=ctx, flag=flag):
                cash = NetLedger(DAY)
                t = dict(signal(), t_out=NOW, exit=110.)
                if flag:
                    t[flag] = True
                self.book.trades = [t]
                cash.update(self.book, ctx)
                cash.update(self.book, frame())
                self.assertTrue(cash.summary()["issue"])
                self.assertIsNone(cash.summary()["net"])
                self.assertEqual(cash.trades, [])
