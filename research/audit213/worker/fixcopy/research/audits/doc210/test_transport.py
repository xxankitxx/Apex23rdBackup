"""Shared slot ownership and loss checks, with no market or simulation."""
from collections import deque
from unittest import TestCase
from unittest.mock import patch

from research.audits.doc210 import live_bridge as B
from research.audits.doc210.live_worker import _health
from research.audits.doc210.display import render
from research.audits.doc210.test_live_session import observation, NOW, CALL


class TransportTests(TestCase):
    def test_peak_budget_and_preexisting_delay(self):
        e = observation()
        buf = bytearray(B.HEADER + B.STRIDE)
        B.initialize(buf)
        sender = B.Producer(buf)
        with patch.object(B.time, "perf_counter_ns", side_effect=[
                100000000, 101000000, 102000000, 110000000, 111000000, 114000000]):
            sender.send(e, deadline=101000000)
            B.read_one(buf)
            sender.send(e, deadline=100000000)
        report = _health(buf)
        self.assertEqual(report["peak_frame"], 2)
        self.assertEqual(report["peak_budget_us"], -10000)
        self.assertEqual(report["max_excess_us"], 4000)
        self.assertEqual(report["budget_crossings"], 1)
        self.assertEqual(report["already_late"], 1)
        self.assertIn("10.00 ms already late", render(dict(report, books={})))
        B.put(buf, B.PEAK_VERSION, 5)  # writer interrupted between fields
        self.assertNotIn("peak_frame", _health(buf))

    def test_full_16ms_peak_fits_with_sufficient_budget(self):
        buf = bytearray(B.HEADER + B.STRIDE)
        sender = B.Producer(buf)
        e = observation()
        with patch.object(B.time, "perf_counter_ns", side_effect=[75000000, 75100000, 91406600]):
            sender.send(e, deadline=95000000)
        report = _health(buf)
        self.assertEqual(report["max_capture_us"], 16406.6)
        self.assertEqual(report["peak_budget_us"], 20000)
        self.assertEqual(report["budget_crossings"], 0)
        self.assertEqual(report["max_excess_us"], 0)

    def test_reader_lag_wrap_and_restart(self):
        # Exercise many full wraps with an unread suffix, followed by
        # alternating empty, partially drained and full queues.
        e = observation()
        raw = memoryview(e.ctx["entry_snap"]).cast("B")
        waiting = deque()
        with patch.object(B, "SLOTS", 5):
            buf = bytearray(B.HEADER + B.SLOTS * B.STRIDE)
            sender = B.Producer(buf)
            def send():
                seq = sender.seq + 1
                cold = not waiting
                raw[-8:] = seq.to_bytes(8, "little")
                e.greek[1]["iv"] = seq
                e.last_greeks += .3
                sender.send(e)
                self.assertFalse(sender.paused)
                if cold:
                    self.assertEqual(sender.slot, 0)
                waiting.append((seq, bytes(raw)))
            def read():
                num, expected = waiting.popleft()
                seq, meta, data = B.read_one(buf)
                self.assertEqual((seq, meta["greek"]["1"]["iv"]), (num, num))
                self.assertTrue(data == expected)
            for _ in range(6):
                for _ in range(5):
                    send()
                for _ in range(23):
                    read()
                    send()
                while waiting:
                    read()
                self.assertIsNone(B.read_one(buf))
                send()
                read()
            self.assertEqual(B.get(buf, B.HEAD), B.get(buf, B.TAIL))

    def test_invalid_slot_never_acknowledged(self):
        buf = bytearray(B.HEADER + B.STRIDE)
        B.Producer(buf).send(observation())
        buf[B.SLOT_MAP] = B.SLOTS
        with self.assertRaisesRegex(ValueError, "slot"):
            B.read_one(buf)
        self.assertEqual(B.get(buf, B.TAIL), 0)

    def test_every_return_to_flat_emits_an_update(self):
        e = observation()
        name = "conductor_p4"
        b = e.books[name]
        cap = B.Capture()
        def changes():
            return B.orjson.loads(cap.encode(e)[0])["updates"]
        self.assertIn(name, changes())
        self.assertFalse(changes())
        for k, v in (("pending_entry", dict(t=NOW, key=CALL)), ("takeover_wait", True),
                     ("owner", dict(t=NOW, key=CALL, book="p05_adaptive"))):
            b.ctl[k] = v
            self.assertIn(k, changes()[name][0])
            del b.ctl[k]
            self.assertNotIn(k, changes()[name][0])
            self.assertFalse(changes())
        b.pos = dict(t_in=NOW, key=CALL)
        self.assertEqual(changes()[name][1]["key"], CALL)
        b.pos["pending"] = dict(reason="exit")
        self.assertTrue(changes()[name][1]["pending"])
        b.pos = None
        b.trades.append(dict(key=CALL, net_rs=100.))
        self.assertEqual(changes()[name][1:3], [None, [dict(key=CALL, net_rs=100.)]])
        self.assertFalse(changes())
        b.trades.append(dict(key=CALL, net_rs=-101.))
        self.assertEqual(changes()[name][2], [dict(key=CALL, net_rs=-101.)])
        b.trades.clear()
        with self.assertRaisesRegex(ValueError, "reset"):
            changes()
