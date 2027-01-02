"""Generated data only. No network, child process, feed or app launch."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

import run_apex
from apex import config, gateway
from apex.evidence_recorder import Recorder


class ObserverTest(unittest.TestCase):
    def test_cash_progress_is_independent_of_liveness(self):
        import threading
        from apex import breadth_live as cash
        basket = cash.Basket("2026-12-23", {}, {"TEST": "1"}, {})
        guard = cash.ReaderGuard(basket, {}, threading.Event())
        guard.reader = Mock()
        guard.reader.is_alive.return_value = True
        basket.reader_deadline = 120
        guard.maintain(119)
        with self.assertRaises(TimeoutError):
            guard.maintain(121)
        guard.reader.start.assert_not_called()
        self.assertEqual(cash.publication_path(), Recorder.breadth_path())

    def test_reader_must_confirm_disconnect_before_another_start(self):
        import threading
        from apex import breadth_live as cash
        basket = cash.Basket("2026-12-23", {}, {"TEST": "1"}, {})
        guard = cash.ReaderGuard(basket, {}, threading.Event())
        basket.client = SimpleNamespace(connected=True)
        guard.maintain(1)
        self.assertIsNone(guard.reader)
        self.assertEqual(basket.status, "Candle disconnect unconfirmed")
        self.assertGreater(guard.due, 1)

    def test_status_including_stale_files_and_failed_responses(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            r = SimpleNamespace(status="running", directory=lambda: root, started_ns=0)

            def check(code, state):
                reply = gateway.evidence()
                self.assertEqual(reply.status_code, code)
                self.assertEqual(reply.headers["X-Apex-Build"], "171.1")
                self.assertEqual(reply.headers["X-Apex-Observer"], state)
                self.assertIn("no-store", reply.headers["Cache-Control"])
                return reply.body

            with patch.object(gateway, "OBSERVER", None):
                check(503, "inactive")
            with patch.object(gateway, "OBSERVER", r):
                check(404, "starting")
                file = root / "current.json"
                file.write_bytes(b'{"ready":true}')
                r.started_ns = file.stat().st_mtime_ns + 1
                check(503, "starting")
                r.started_ns = 1
                self.assertEqual(json.loads(check(200, "running")), {"ready": True})
                file.write_bytes(b" " * 1_500_001)
                check(503, "unavailable")
                for state in ("stalled", "unavailable", "starting", "stopped"):
                    r.status = state
                    check(503, state)

    def test_clock_on_both_payloads(self):
        with patch.object(gateway, "T", None), patch.object(gateway.time, "time_ns", return_value=1_234_500_000):
            for b in (gateway.hb_frame(), gateway.with_ages(b'{"abc":2}')):
                parsed = json.loads(b)
                self.assertEqual(parsed["gateway_time_s"], 1.2345)
                self.assertIsNone(parsed["feed_age_ms"])

    def test_refused_login_reaches_a_page_with_no_engine_state(self):
        # 23 Dec: the engine publishes nothing before the feed's price list, so the heartbeat frame carries the reason
        for state in (0, 1, 2, 3, 4, 7, 8):
            table = Mock()
            table.c.side_effect = lambda k, s=state: s if k == "feed_state" else 0
            with patch.object(gateway, "T", table):
                for b in (gateway.hb_frame(), gateway.with_ages(b'{"abc":2}')):
                    self.assertEqual(json.loads(b).get("login_refused", False), state == 8)

    def test_wedge_stops_only_owned_child(self):
        r = Recorder(Mock())
        old, proc = Mock(), Mock()
        proc.poll.return_value = old.poll.return_value = None
        r.worker = proc
        r._pending = (old, 1.)
        r._check_pipe(60.)
        old.terminate.assert_not_called()
        proc.terminate.assert_not_called()
        r._pending = (proc, 1.)
        r.sent = 1                  # 25 Dec (K6-2): as in tests/test171_ipc.py, a worker that has taken a publication
        r.accepted_bytes = 1_000_000   # 2 Jan: more than the pipe holds, so the worker has read
        r._check_pipe(8.)
        proc.terminate.assert_not_called()
        r._check_pipe(9.)
        self.assertEqual(r.status, "stalled")
        proc.terminate.assert_called_once()
        proc.wait.assert_called_once()

    def test_write_completion_and_failure(self):
        r = Recorder(Mock())
        proc = Mock()
        proc.poll.return_value = None
        r._send(proc, 12, b"{}", b"anchor")
        self.assertEqual([c.args[0] for c in proc.stdin.write.call_args_list], [b"anchors\tanchor\n", b"12\t{}\n"])
        self.assertIsNone(r._pending)
        proc.stdin.flush.side_effect = BrokenPipeError
        with self.assertRaises(BrokenPipeError):
            r._send(proc, 14, b"fail", None)
        proc.terminate.assert_called_once()
        self.assertIsNone(r._pending)

    def test_backup_sampling_independent_of_publication(self):
        recorder, reader, backup = Recorder(Mock()), Mock(), Mock()
        backup.next_check = 0.
        backup.helper = None
        backup.pending = None
        recorder._send = Mock()
        calls = []

        def check():
            calls.append(now)
            backup.next_check = int(now)+1
            backup.helper = True
            return len(calls) if len(calls) < 4 else None

        backup.read.side_effect = check
        for now, seq in [(99.9,0), (100.05,2), (100.7,0), (101.05,0),
                         (101.8,4), (102.05,0), (103.05,6)]:
            reader.read.return_value = (seq, b"state" if seq else None)
            with patch("time.time", return_value=now):
                recorder._poll(None, reader, backup)
        self.assertEqual(calls, [100.05, 101.05, 102.05, 103.05])
        self.assertEqual([(c.args[1], c.args[3]) for c in recorder._send.call_args_list],
                         [(2, 1), (4, 2), (6, None)])
        self.assertIsNone(backup.pending)

    def test_node_requirements_match(self):
        self.assertTrue(Recorder.SCRIPT.is_file())
        with patch("shutil.which", return_value=None), patch("subprocess.check_output") as command:
            self.assertIsNone(Recorder.runtime()[0])
            command.assert_not_called()
        with patch("shutil.which", return_value="dummy"), patch("subprocess.check_output") as command:
            for v in ("v18.2.1", "wrong", "v19.99.0"):
                command.return_value = v
                self.assertIsNone(Recorder.runtime()[0])
            command.return_value = "v20.1.0\n"
            self.assertEqual(Recorder.runtime()[0], "dummy")
            command.side_effect = subprocess.TimeoutExpired("dummy", 3)
            self.assertIsNone(Recorder.runtime()[0])

    def test_private_paths(self):
        with patch.object(config, "PORT", 38908):
            self.assertEqual(Recorder.directory().name, "evidence_38908")
            self.assertEqual(Recorder.breadth_path(), Path(config.STATIC_DIR) / "live" / "nifty_breadth_38908.json")
            command = Recorder.command("dummy")
            self.assertEqual(command[-3:], [str(Recorder.directory()), str(Path(config.STATIC_DIR) / "live"), "_38908"])
            self.assertNotEqual(Recorder.breadth_path().name, "nifty_breadth.json")
        with patch.object(config, "PORT", 8780):
            self.assertEqual(Recorder.directory().name, "evidence")
            self.assertEqual(Recorder.breadth_path(), Path(config.STATIC_DIR) / "live" / "nifty_breadth.json")
            self.assertEqual(Recorder.command("dummy")[-1], "")

    def test_assets_include_unlinked_missing_and_zero_size(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            tags = {x: f'<script src="/static/{x}?v=169" onerror="this.remove()"></script>'
                    for x in run_apex.DASHBOARD_ASSETS}
            for f in (*tags, "insight-research.js", "sr-paper.js", "sr-level-books.js", "premium-lab.js",
                      "discovery234.js", "execution234.js", "forward234.js"):
                (root / f).write_text("1")
            index = root / "index.html"
            index.write_text("".join(tags.values()))
            self.assertEqual(run_apex.missing_dashboard_files(root), [])
            del tags["dashboard-health.js"]
            index.write_text("".join(tags.values()))
            (root / "held.js").unlink()
            (root / "twins.css").write_text("")
            self.assertEqual(run_apex.missing_dashboard_files(root),
                             ["/static/dashboard-health.js", "/static/held.js", "/static/twins.css"])


if __name__ == "__main__":
    unittest.main()
