"""Temporary report files and an empty in-memory queue. No engine, process or market data."""

from contextlib import redirect_stdout
from datetime import datetime
import io
import json
import os
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import apex
from apex import fsutil
from research.audits.doc210 import live_worker as worker


class ArchiveChecks(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.archive = worker.Archive(self.root, "2026-12-28", "sample")
        self.report = dict(day="2026-12-28", status="Tracking", written_at=1234567890,
                           comparable=True, books={}, issues=[], steps=2)

    def test_transient_refusal_warns_once_then_recovers_without_changing_report(self):
        real = fsutil.replace

        def locked(src, dst, **kwargs):
            return False if dst.endswith(".json") else real(src, dst, **kwargs)

        output = io.StringIO()
        page = self.archive.path / "comparison.html"
        with redirect_stdout(output):
            with patch.object(fsutil, "replace", side_effect=locked) as swap:
                self.archive.store(self.report)
                self.archive.store(self.report)
                self.assertEqual(swap.call_count, 4)
                self.assertIn("The JSON archive did not update", page.read_text(encoding="utf-8"))
                self.assertIn("Comparison unavailable", page.read_text(encoding="utf-8"))
            self.archive.store(self.report)
        self.assertEqual(output.getvalue().count("report did not update"), 1)
        self.assertEqual(output.getvalue().count("updates resumed"), 1)
        self.assertEqual(self.report["issues"], [])
        self.assertTrue(self.report["comparable"])
        self.assertNotIn("The JSON archive did not update", page.read_text(encoding="utf-8"))
        self.assertEqual(json.loads((self.archive.path / "comparison.json").read_bytes()), self.report)

    def test_every_terminal_status_surfaces_either_failure_without_more_swaps(self):
        for status in ("Closed", "Stopped", "No observations", "Interrupted"):
            for results, names in [
                ([True, False], "comparison.html"),
                ([False, True], "comparison.json"),
                ([False, False], "comparison.json, comparison.html"),
                ([PermissionError(), True], "comparison.json \\(PermissionError\\)"),
            ]:
                with self.subTest(status=status, names=names), patch.object(worker, "_write", side_effect=results) as out:
                    with self.assertRaisesRegex(worker.FinalSnapshotError, names):
                        self.archive.store(dict(self.report, status=status))
                    self.assertEqual(out.call_count, 2)

    def test_final_refusal_exits_unsuccessfully_with_diagnostic_and_no_second_save(self):
        # Stop before the first frame. Exercise the shutdown exception handler
        # without real account imports, shared memory, a PID check or a subprocess.
        ring = worker.ring
        memory = SimpleNamespace(buf=bytearray(ring.HEADER))
        ring.put(memory.buf, ring.STOP, 1)
        token = "a" * 32
        folder = self.root / "shadow24"
        private = folder / "state" / token
        cfg = SimpleNamespace(DATA_DIR=str(private), PAPER_ONLY=True, FILL_NEXT_PRINT=True,
                              now_ist=lambda: datetime(2026, 12, 28, 15, 45))
        real = worker._write
        made = []

        def once(path, data, **kwargs):
            made.append(path.name)
            if path.name == "comparison.html" and made.count(path.name) == 2:
                return False
            return real(path, data, **kwargs)

        output = io.StringIO()
        with (patch.dict(os.environ), patch.object(apex, "config", cfg, create=True),
              patch.dict(sys.modules, {worker.__package__ + ".live_session": SimpleNamespace(Comparison=None)}),
              patch.object(worker, "uuid4", return_value=SimpleNamespace(hex=token)),
              patch.object(worker, "_alive", return_value=True),
              patch.object(worker, "_worker_priority", return_value=None),
              patch.object(worker, "_write", side_effect=once), redirect_stdout(output)):
            with self.assertRaises(SystemExit) as exit_status:
                worker.serve(memory, 0, self.root, 8780)
        self.assertEqual(exit_status.exception.code, 1)
        self.assertEqual(made, ["current.txt", "comparison.json", "comparison.html",
                                "comparison.json", "comparison.html"])
        path = folder / self.report["day"] / token
        self.assertIn("comparison.html", (path / "worker_error.txt").read_text(encoding="utf-8"))
        self.assertIn("FinalSnapshotError", output.getvalue())
        self.assertEqual(json.loads((path / "comparison.json").read_bytes())["status"], "No observations")


if __name__ == "__main__":
    unittest.main()
