"""Only local buffers, generated metadata and private OS handles. No live feed."""
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from research.audits.doc210 import live_bridge as ring, test_live_session as fixtures
from research.audits.doc210.display import render
from research.audits.doc210.live_worker import _health


class HandoffHealth(unittest.TestCase):
    def test_unchanged_projection_does_not_freeze_any_of_150_rows(self):
        eng, cap = fixtures.observation(), ring.Capture()
        eng.greek = {i: dict(delta=None, iv=None, theta_min=None, vega=None, gamma=None)
                     for i in range(150)}

        def grab():
            eng.last_greeks += .3
            data, raw = cap.encode(eng)
            self.assertEqual(bytes(raw), eng.ctx["entry_snap"].tobytes())
            self.assertEqual(ring.dumps(ring.orjson.loads(data)["greek"]), ring.dumps(eng.greek))
            return data

        first = grab()
        projection = cap.greek_projection
        eng.greek[149]["iv"] = -0.0
        eng.greek[0]["delta"] = .501
        second = grab()
        self.assertIs(cap.greek_projection, projection)
        eng.greek[83] = dict(eng.greek[83], gamma=.002)
        grab()
        self.assertIsNot(cap.greek_projection, projection)
        eng.greek[1] = eng.greek.pop(1)
        grab()
        eng.reg_version += 1
        grab()
        self.assertIsNone(ring.orjson.loads(first)["greek"]["149"]["iv"])
        self.assertIn(b'"iv":-0.0', second)
        self.assertIsNone(ring.orjson.loads(second)["greek"]["83"]["gamma"])

    def test_independent_minute_highs_and_signed_budget(self):
        eng = fixtures.observation()
        buf = bytearray(ring.HEADER + ring.STRIDE)
        sender = ring.Producer(buf)
        base = eng._shadow24_time // ring.MINUTE_NS * ring.MINUTE_NS
        for i, (offset, us) in enumerate(((0, 1565), (1, 4946), (59, 1564), (60, 115), (61, 132)), 1):
            eng._shadow24_time = base + offset * 1_000_000_000 + 999_999_999
            with patch.object(ring.time, "perf_counter_ns",
                              side_effect=(0, us * 1000 - 100, us * 1000)):
                sender.send(eng, deadline=65_450_300)
            self.assertFalse(sender.paused, sender.detail)
            seq, meta, raw = ring.read_one(buf)
            self.assertEqual(seq, i)
            self.assertEqual(meta["ctx"]["now_ns"], eng._shadow24_time)
            self.assertEqual(raw, eng.ctx["entry_snap"].tobytes())
        out = _health(buf)
        self.assertEqual(out["peak_frame"], 2)
        self.assertEqual(out["peak_budget_us"], 65450.3)
        self.assertEqual(out["budget_crossings"], 0)
        self.assertIsNone(out["peak_check_us"])
        self.assertFalse(out["peak_forecast"] or out["peak_greeks"] or out["peak_registry"])
        self.assertEqual(out["peak_updates"], 0)
        self.assertTrue(out["peak_step_ist"].endswith(":01.999"))
        self.assertEqual([(p["frame"], p["us"]) for p in out["minute_peaks"]], [(5, 132), (2, 4946)])
        self.assertEqual(out["minute_peaks"][1]["step_ist"], out["peak_step_ist"])
        self.assertEqual(out["minute_peaks"][1]["prepare_us"], out["peak_prepare_us"])
        self.assertEqual(out["minute_peaks"][0]["prepare_us"], 131.9)
        self.assertIsNone(out["minute_peaks"][0]["check_us"])
        html = render(dict(out, worker_priority="ABOVE_NORMAL_PRIORITY_CLASS"))
        for s in ("Handoff highs by minute", "4.946 ms", "0.132 ms", "no worker check",
                  out["peak_step_ist"], "expected below normal"):
            self.assertIn(s, html)
        ring.put(buf, ring.MINUTE_VERSION, 11)
        self.assertEqual(_health(buf)["minute_peaks"], [])
        self.assertEqual(_health(buf)["peak_frame"], 2)
        ring.put(buf, ring.PEAK_VERSION, 5)
        self.assertNotIn("peak_step_ist", _health(buf))

    def test_check_inside_peak_and_no_poll_between_due_times(self):
        e, link = fixtures.observation(), fixtures.LiveSessionTests.link()
        link._probe = Mock(side_effect=[False, True])
        ring.put(link.buf, ring.HEART, 1_000_000)
        with (patch.object(ring.time, "perf_counter_ns", side_effect=[
                1_029_549_700, 1_034_157_500, 1_034_495_400, 1_100_000_000,
                1_100_040_000, 1_100_050_000, 2_000_000_000]),
              patch.object(ring.time, "monotonic_ns", side_effect=[
                  2_000_000, 2_500_000, 1_002_000_000, 1_002_050_000])):
            link.after_step(e, True, 1.)
            self.assertEqual(ring.read_one(link.buf)[0], 1)
            link.after_step(e, True, 1.1)
            self.assertEqual(ring.read_one(link.buf)[0], 2)
            self.assertEqual(link._probe.call_count, 1)
            link.after_step(e, True, 2.)
        self.assertTrue(link.paused)
        self.assertEqual(ring.get(link.buf, ring.FAULT), 4)
        self.assertEqual(link._probe.call_count, 2)
        out = _health(link.buf)
        self.assertEqual(out["sent"], 2)
        self.assertEqual(out["peak_frame"], 1)
        self.assertEqual(out["peak_check_us"], 500.)
        self.assertEqual(out["peak_other_prepare_us"], 4107.8)
        self.assertEqual(out["peak_prepare_us"], 4607.8)
        self.assertEqual(out["peak_publish_us"], 337.9)
        self.assertEqual(out["peak_budget_us"], 65450.3)
        self.assertEqual(out["max_capture_us"], 4945.7)
        self.assertTrue(out["peak_registry"] and out["peak_forecast"] and out["peak_greeks"])
        self.assertGreater(out["peak_updates"], 0)
        self.assertEqual(out["peak_pending"], 0)
        self.assertIn("includes 500.0 µs worker check", render(out))

    def test_collision_brings_check_forward_without_deferring_any_check_or_frame(self):
        eng, link = fixtures.observation(), fixtures.LiveSessionTests.link()
        link._probe = Mock(return_value=False)
        for i, (at, one_hz, count) in enumerate(((1., True, 1), (2., True, 2), (2.3, False, 2),
                                               (2.4, False, 3), (3., True, 3), (3.4, False, 4)), 1):
            eng.last_1hz = eng.now_s if one_hz else eng.now_s - .4
            link.after_step(eng, True, at)
            self.assertFalse(link.paused, link.detail)
            self.assertEqual(link._probe.call_count, count)
            self.assertEqual(ring.read_one(link.buf)[0], i)
            if i == 1:
                self.assertTrue(_health(link.buf)["peak_one_hz"])
                self.assertTrue(_health(link.buf)["minute_peaks"][0]["one_hz"])
        self.assertEqual(link.check_at, 4.4)

    def test_absent_handle_falls_back_and_old_headers_remain_readable(self):
        self.assertIsNone(ring._worker_probe(SimpleNamespace()))
        buf = bytearray(ring.HEADER)
        for field, value in ((ring.PEAK_VERSION, 8), (ring.PEAK_SEQ, 4), (ring.MAX_NS, 42000)):
            ring.put(buf, field, value)
        old = _health(buf)
        self.assertEqual(old["peak_frame"], 4)
        self.assertNotIn("peak_check_us", old)
        self.assertNotIn("no worker check", render(old))
        self.assertNotIn("Handoff highs by minute", render(old))

    @unittest.skipUnless(sys.platform == "win32" and sys.maxsize == 2**63 - 1, "Windows x64")
    def test_zero_wait_uses_real_unsignalled_and_signalled_handles(self):
        import ctypes as c
        k = c.WinDLL("kernel32.dll")
        k.CreateEventW.restype = c.c_void_p
        handle = c.c_void_p(k.CreateEventW(None, True, False, None))
        self.assertTrue(handle.value)
        try:
            proc = SimpleNamespace(_handle=handle.value, poll=Mock(side_effect=AssertionError))
            probe = ring._worker_probe(proc)
            self.assertFalse(probe())
            self.assertTrue(k.SetEvent(handle))
            self.assertTrue(probe())
            proc.poll.assert_not_called()
        finally:
            k.CloseHandle(handle)

    @unittest.skipUnless(sys.platform == "win32" and sys.maxsize == 2**63 - 1, "Windows x64")
    def test_unexpected_wait_uses_normal_poll_and_only_zero_timeout(self):
        wait = Mock(side_effect=[0xFFFFFFFF, OSError(), 258, 0])
        proc = SimpleNamespace(_handle=123, poll=Mock(side_effect=[None, 0]))
        with patch("ctypes.PyDLL", return_value=SimpleNamespace(WaitForSingleObject=wait)):
            probe = ring._worker_probe(proc)
        self.assertEqual([probe() for _ in range(4)], [False, True, False, True])
        self.assertEqual(proc.poll.call_count, 2)
        self.assertTrue(all(call.args[1] == 0 for call in wait.call_args_list))
