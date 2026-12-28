"""One-shot observations and transport state tests. No ticks or tape."""
from types import SimpleNamespace as NS
import unittest
from unittest.mock import patch

import numpy as np

from apex import config as C
from apex.engine.gen2 import Gen2
from apex.engine_main import Engine
from apex.table import ROW_DTYPE
from research.audits.doc210.test_isolated import fixture, context, NOW, make_signal, proposal, CALL
from research.audits.doc210 import live_bridge as B
from research.audits.doc210.live_session import Comparison

from research.audits.doc210.live_worker import _health
from research.audits.doc210.display import render


def observation(t=NOW):
    e, _ = fixture()
    e.ctx = ctx = context(t)
    snap = np.zeros(C.MAX_ROWS, dtype=ROW_DTYPE)
    snap["recv_ns"] = int(t * 1e9) - 123456789
    snap["ltt"] = t - .25
    snap["ltp"][:3] = [25005, 100, 100]
    snap["bid"][:3] = [25004, 99, 99]
    snap["ask"][:3] = [25006, 101, 101]
    e.now_dt, e.now_s = ctx["now_dt"], t
    ctx.update(spot_hi=25020., spot_lo=24980., kill=False, entry_snap=snap, gen2=Gen2(),
               pred=NS(now=t, sig={}, line_out=.03, cur={}))
    e.domino = NS(eq_ids=np.array([3, 4]), eq_w=np.array([1., 2.]))
    e._shadow24_time = int(t * 1e9)
    e.t = NS(c=lambda n: 0, now_ns=lambda: e._shadow24_time + 123456)
    e.spot_id = 3
    e.opts = ctx["options"]
    e.last_greeks = t
    e.greek = {i: dict(delta=o["delta"], iv=12.7, theta_min=-.21) for i, o in enumerate(e.opts, 1)}
    ctx["options"] = Engine.option_rows(e, snap)
    ctx["by_key"] = {o["key"]: o for o in ctx["options"]}
    ctx["by_id"] = {o["id"]: o for o in ctx["options"]}
    return e


def capture(e):
    buf = bytearray(B.HEADER + B.STRIDE)
    sender = B.Producer(buf)
    sender.send(e)
    return B.read_one(buf)


class LiveSessionTests(unittest.TestCase):
    @staticmethod
    def link():
        link = object.__new__(B.Link)
        B.Producer.__init__(link, bytearray(B.HEADER + B.STRIDE * 2))
        link.proc = NS(poll=lambda: None)
        link.birth = B.time.monotonic_ns()
        link.check_at = 0.
        link.log = lambda *_: None
        B.put(link.buf, B.HEART, B.time.monotonic_ns())  # a worker that is up
        return link

    def test_header_never_publishes_temporary_zero(self):
        buf = bytearray(B.HEADER)
        B.put(buf, B.TAIL, 1000)
        seen = []

        class Next:
            def __index__(self):
                seen.append(B.get(buf, B.TAIL))
                return 1001

        B.put(buf, B.TAIL, Next())
        self.assertEqual(seen, [1000])
        with self.assertRaises((ValueError, OverflowError)):
            B.put(buf, B.TAIL, -1)
        self.assertEqual(B.get(buf, B.TAIL), 1001)

    def test_nothing_is_sent_and_nothing_fails_before_the_first_heartbeat(self):
        # 28 Dec: the worker needs 5 to 150 s to load the engine library on a busy laptop. Until its first
        # heartbeat nothing is sent and nothing is a fault; the first frame then carries the whole state.
        e, link = observation(), self.link()
        B.put(link.buf, B.HEART, 0)
        link.birth = B.time.monotonic_ns() - 100_000_000_000
        e._shadow24_faults = {"pred start"}
        link.after_step(e, True, 1.)
        self.assertFalse(link.paused)
        self.assertEqual(link.seq, 0)
        self.assertNotIn("_shadow24_faults", e.__dict__)
        link.birth = B.time.monotonic_ns() - 301_000_000_000      # it never came up in five minutes
        link.after_step(e, True, 3.)
        self.assertEqual(B.get(link.buf, B.FAULT), 6)
        link = self.link()                                         # up, then silent for more than 12 s
        B.put(link.buf, B.HEART, B.time.monotonic_ns() - 13_000_000_000)
        link.after_step(observation(), True, 1.)
        self.assertEqual(B.get(link.buf, B.FAULT), 6)
        link = self.link()                                         # up: the first frame goes at once
        link.after_step(observation(), True, 1.)
        self.assertEqual((link.seq, link.paused), (1, False))

    def test_only_confirmed_pre_start_retry_can_have_no_frame(self):
        e, link = observation(), self.link()
        day, books = e.day, e.books
        e.day, e.books, e._start_fail = None, {}, (day, 10, "test")
        e._shadow24_faults = {"pred start"}
        link.after_step(e, False, 1.)
        self.assertFalse(link.paused)
        e.day, e.books, e._start_fail = day, books, None
        link.after_step(e, True, 2.)
        self.assertEqual(link.seq, 1)
        e.day, e.books, e._start_fail = None, {}, (day, 12, "test")
        link.after_step(e, False, 3.)
        self.assertEqual(B.get(link.buf, B.FAULT), 3)
        link = self.link()
        link.after_step(observation(), False, 1.)
        self.assertEqual(B.get(link.buf, B.FAULT), 3)

    def test_record_only_and_unrelated_faults_do_not_stop_the_comparison(self):
        e, link = observation(), self.link()
        e._shadow24, e._err_t = link, {}
        with patch("apex.engine_main.log"):
            for name in ("pred note", "conductor alignment", "dashboard account conductor"):
                Engine._fault(e, name)
            self.assertFalse(getattr(e, "_shadow24_faults", None))
            Engine._fault(e, "entry unrelated_book")
            link.after_step(e, True, 1.)
            self.assertEqual(link.seq, 1)
            Engine._fault(e, "entry n01_ctl_flow")
            link.after_step(e, True, 2.)
        self.assertTrue(link.paused)
        self.assertEqual(link.seq, 1)
        self.assertEqual(B.get(link.buf, B.FAULT), 5)
        self.assertEqual(link.detail, "entry n01_ctl_flow")

    def test_sender_includes_poll_in_deadline_accounting(self):
        e, link = observation(), self.link()
        with patch.object(B.time, "perf_counter_ns", side_effect=[1_094_000_000, 1_095_200_000, 1_096_000_000]):
            link.after_step(e, True, 1.)
        self.assertEqual(_health(link.buf)["budget_crossings"], 1)
        self.assertEqual(_health(link.buf)["max_capture_us"], 2000)
        self.assertEqual(_health(link.buf)["peak_prepare_us"], 1200)
        self.assertEqual(_health(link.buf)["peak_publish_us"], 800)
        self.assertEqual(_health(link.buf)["peak_budget_us"], 1000)
        self.assertEqual(_health(link.buf)["max_excess_us"], 1000)

    def test_forecast_refresh_does_not_freeze_signals_or_reuse_replaced_edges(self):
        e, sender = observation(), B.Capture()
        pred = e.ctx["pred"]
        pred.cur = {(25000, 0): dict(edge=1., edge_cal=2.)}
        first = B.orjson.loads(sender.encode(e)[0])["pred"]
        pred.sig["p02_clock"] = {"id": 77}
        again = B.orjson.loads(sender.encode(e)[0])["pred"]
        self.assertEqual(first[-1], again[-1])
        self.assertNotEqual(first[0], again[0])
        pred.cur = {(25000, 0): dict(edge=-1., edge_cal=-2.)}
        self.assertEqual(B.orjson.loads(sender.encode(e)[0])["pred"][-1][0][2:], [-1., -2.])
        pred.now += 1
        pred.cur.clear()
        self.assertEqual(B.orjson.loads(sender.encode(e)[0])["pred"][-1], [])

    def test_native_all_in_sweep_and_buy_fee_survive_the_wire(self):
        e = observation()
        name = "conductor_p4"
        account = e.shadow_conductors[name]
        member = account.members[0]["book"]
        owner = dict(book=member, key=CALL, t=NOW - 1)
        b = e.books[name]
        b.ctl["owner"] = owner.copy()
        snap = e.ctx["entry_snap"]
        snap["aqty"][1] = snap["bqty"][1] = 65
        snap["depth_ns"][1] = snap["recv_ns"][1]
        for field, values in (("apx", [101, 102]), ("aq", [65, 2000]),
                              ("bpx", [99, 98]), ("bq", [65, 2000])):
            snap[field][1, :2] = values
        e.books[member].pos = dict(t_in=NOW, trigger_t=NOW-1, entry=100., qty=65, key=CALL,
                                   rr="CE", strike=25000, expiry=e.w0, time_in="11:00:00")
        account.step(b, e.books, e.ctx)
        packet = capture(e)
        c = Comparison(packet[1])
        for suite in (c.control, c.variants):
            suite.books[name].ctl["owner"] = owner.copy()
        c.update(*packet)
        self.assertFalse(c.mismatch)
        original, variant = c.money[name]
        self.assertEqual(original._held, variant._held)
        order = original._held
        self.assertEqual(order["fill_in"], "sweep")
        self.assertEqual(order["qty"], 975)
        self.assertAlmostEqual(order["fill_entry"], (65*101 + 910*102)/975)
        self.assertEqual(order["buy_fee"], b.pos["buy_fee"])
        self.assertEqual(variant.summary()["net"], 0.)

    def test_concurrent_proposals_preserve_all_sixteen_native_owner_choices(self):
        e = observation()
        for ac in e.shadow_conductors.values():
            e.books[ac.members[0]["book"]].ctl["pending_entry"] = proposal(CALL)
        for name, ac in e.shadow_conductors.items():
            ac.step(e.books[name], e.books, e.ctx)
        packet = capture(e)
        c = Comparison(packet[1])
        events = c.update(*packet)
        self.assertEqual(len(e.shadow_conductors), 16)
        self.assertEqual({event["book"] for event in events}, set(e.shadow_conductors))
        self.assertFalse(c.mismatch)
        self.assertFalse(c.problems)
        for name in e.shadow_conductors:
            self.assertEqual(e.books[name].ctl["owner"]["key"], c.control.books[name].ctl["owner"]["key"])

    def test_control_matches_real_pending_while_private_signal_declines(self):
        e = observation()
        b = e.books["n01_ctl_flow"]
        make_signal(b, e.ctx)
        e.ctx["pred"] = None
        e.champion = "conductor"
        Engine._entry(e, b.name, b, e.ctx)
        pe = b.ctl["pending_entry"]
        packet = capture(e)
        self.assertNotIn("restored", packet[1])
        c = Comparison(packet[1])
        events = c.update(*packet)
        self.assertEqual(Engine.option_rows(c, c.m.snap), e.ctx["options"])
        self.assertEqual(len(c.money), 24)
        self.assertFalse(c.mismatch)
        self.assertIs(c.control.fade.D, c.variants.fade.D)
        self.assertEqual(c.control.books[b.name].ctl["pending_entry"]["key"], pe["key"])
        self.assertNotIn("pending_entry", c.variants.books[b.name].ctl)
        self.assertIs(pe, b.ctl["pending_entry"])
        self.assertEqual([(x["book"], x["decision"]) for x in events], [(b.name, "veto")])
        self.assertEqual(c.report("Tracking", {})["books"][b.name]["veto"], 1)
        with self.assertRaisesRegex(ValueError, "Interrupted"):
            c.update(*packet)
        self.assertEqual(c.finish(), "Stopped")
        self.assertIn("Unfinished", c.report("Stopped", {})["books"][b.name]["native"]["issue"])
        c.now_dt = c.now_dt.replace(hour=16)
        self.assertEqual(c.finish(), "Stopped")

    def test_opening_pause_not_a_missing_handoff(self):
        e = observation(NOW - 105*60)
        e.ctx.update(risk_only=True, blackout={"on": True, "outages_today": 0})
        packet = capture(e)
        c = Comparison(packet[1])
        c.update(*packet)
        self.assertFalse(c.mismatch)
        self.assertIsNone(c.variants.fade)
        c.lag_ms = 0
        report = c.report("Tracking", {"sent": 1})
        self.assertTrue(report["comparable"])
        self.assertIn("Market data guard active", render(report))
        self.assertFalse(report["coverage"])
        self.assertEqual(report["gaps"], 0)
        c.now_dt = c.now_dt.replace(hour=16)
        self.assertEqual(c.finish(), "Closed")
        invalid = c.report("Interrupted", {"sent": 3})
        self.assertFalse(invalid["comparable"])
        self.assertEqual(invalid["gaps"], 2)

    def test_pre_guard_gap_cannot_advance_pending_order(self):
        e = observation()
        e.ctx["risk_only"] = True
        packet = capture(e)
        c = Comparison(packet[1])
        c.variants.books["fade60"].ctl["pending_entry"] = {"key": "x"}
        c.update(*packet)
        self.assertIsNone(c.variants.fade)
        self.assertFalse(c.variants.evidence.frames)
        self.assertEqual(c.variants.steps, 1)
        self.assertIn("Risk-only cycle", render(c.report("Tracking", {})))

    def test_restored_and_divergent_state_disclosed(self):
        e = observation()
        e.ctx["risk_only"] = True
        e.books["p05_adaptive"].ctl["pending_entry"] = {"key": "y", "t": NOW - 1}
        packet = capture(e)
        c = Comparison(packet[1])
        c.update(*packet)
        self.assertEqual(list(c.mismatch), ["p05_adaptive"])
        report = c.report("Stopped", {})
        self.assertFalse(report["comparable"])
        self.assertIn("earlier positions", render(report))
        self.assertIsNone(report["books"]["p05_adaptive"]["variant"]["net"])

    def test_overflow_never_overwrites_an_unread_frame(self):
        e = observation()
        buf = bytearray(B.HEADER + B.STRIDE)
        sender = B.Producer(buf)
        with patch.object(B, "SLOTS", 1):
            sender.send(e)
            sender.send(e)
            self.assertTrue(sender.paused)
            self.assertEqual(B.get(buf, B.FAULT), 1)
            self.assertEqual(B.read_one(buf)[0], 1)
            self.assertIsNone(B.read_one(buf))
            sender.send(e)
            self.assertEqual(sender.seq, 1)

    def test_cadence_and_sparse_updates(self):
        e = observation()
        buf = bytearray(B.HEADER + B.STRIDE)
        sender = B.Producer(buf)
        with patch.object(B, "SLOTS", 1), patch.object(
                B.time, "perf_counter_ns", side_effect=[1, 2, 4, 6, 7, 7, 8, 8, 9]):
            sender.send(e, deadline=3)
            first = B.read_one(buf)[1]
            self.assertTrue(first["registry"])
            self.assertTrue(first["greek"])
            sender.send(e, deadline=5)
            following = B.read_one(buf)[1]
            for name in ("registry", "greek", "initial"):
                self.assertNotIn(name, following)
            self.assertEqual(following["updates"], {})
            e.last_greeks += .3
            e.reg_version += 1
            sender.send(e, deadline=10)
            third = B.read_one(buf)[1]
            self.assertIn("greek", third)
            self.assertIn("registry", third)
            self.assertEqual(_health(buf)["budget_crossings"], 1)
            self.assertEqual(_health(buf)["already_late"], 1)

    def test_bad_context_and_failed_worker_are_isolated(self):
        e = observation()
        buf = bytearray(B.HEADER + B.STRIDE)
        sender = B.Producer(buf)
        del e.ctx["entry_snap"]
        sender.send(e)
        self.assertEqual(B.get(buf, B.FAULT), 2)
        self.assertEqual(sender.seq, 0)
        link = object.__new__(B.Link)
        B.Producer.__init__(link, buf)
        link.check_at = 0.
        link.proc = NS(poll=lambda: 1)
        messages = []
        link.log = messages.append
        link.after_step(e, True, 1.)
        self.assertEqual(B.get(buf, B.FAULT), 4)
        self.assertEqual(len(messages), 1)
        self.assertEqual(link.seq, 0)
