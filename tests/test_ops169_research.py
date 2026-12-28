"""Pure arithmetic and admission checks. No study, recording, benchmark or process."""
import datetime as dt
import importlib.util
import json
import sys
import tempfile
import unittest
from decimal import Decimal as D
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from research.audits.doc156 import dated_costs

ROOT = Path(__file__).resolve().parents[1]


def local_module(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    obj = importlib.util.module_from_spec(spec)
    with patch.object(sys, "path", sys.path[:]):
        spec.loader.exec_module(obj)
    return obj


class ResearchGuardTest(unittest.TestCase):
    def test_study_clock_and_pause(self):
        # Stub the worker modules even at import time. No access to study assets.
        fake = SimpleNamespace(ASOF="2026-12-21", FIRST="2026-10-17", TRACK=(),
                               sha=None, write=None, BASE=ROOT / "data/replay/batch/doc151")
        modules = {k: fake for k in ("worker", "batch", "score", "bookcheck")}
        with patch.dict(sys.modules, modules):
            study = local_module("private_gate", "research/audits/doc151/run.py")
        at = dt.datetime(2026, 12, 24, 16, tzinfo=study.IST)
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self.assertFalse(study.permitted(at - dt.timedelta(seconds=1), root))
            self.assertFalse(study.permitted(at - dt.timedelta(days=1), root))
            self.assertTrue(study.permitted(at.astimezone(dt.timezone.utc), root))
            self.assertFalse(study.permitted(at + dt.timedelta(hours=12), root))
            (root / "pause").touch()
            self.assertFalse(study.permitted(at, root))
            self.assertTrue((root / "pause").is_file())

    def test_nested_manifests_and_exclusive_comparison(self):
        nightly = local_module("private_nightly", "research/nightly_all.py")
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            batch = root / "batch"
            folder = batch / "doc156" / "fake_day"
            folder.mkdir(parents=True)
            manifest = folder / "run.json"
            manifest.write_text(json.dumps({"status": "running"}))
            self.assertEqual(nightly.running_replays(batch), (["fake_day"], []))
            self.assertEqual(nightly.running_replays(batch, manifest.stat().st_mtime + 9999), ([], ["fake_day"]))
            manifest.write_text(json.dumps({"status": "complete"}))
            self.assertIsNone(nightly.busy(d, batch))
            lock = nightly.Lock(str(root / "summit_comparison.lock"))
            self.assertTrue(lock.acquire())
            try:
                self.assertIn("Summit comparison", nightly.busy(d, batch))
            finally:
                lock.release()
            self.assertIsNone(nightly.busy(d, batch))

    def test_exact_slice_and_cash_boundaries(self):
        cost = dated_costs.charge
        old, new = "2026-10-30", "2026-11-02"
        for buy in (True, False):
            self.assertEqual(cost(old, 1755, 91000, buy), cost(new, 1755, 91000, buy))
            self.assertEqual(cost(new, 1820, 91000, buy) - cost(old, 1820, 91000, buy), D("23.60"))
        trade = dict(entry=50, exit=50)
        for day, expected in ((old, 1820), (new, 1755)):
            r = dated_costs.price(day, trade, 91075, "fees", (None, None))
            self.assertEqual(r["qty"], expected)
            self.assertEqual(r["capital"], D(91075) - r["charges"])
        with self.assertRaises(ValueError):
            cost("2027-01-01", 65, 400, True)

    def test_both_sides_and_unknown_later_capital(self):
        trade = dict(entry=50, exit=51, entry_bid=49, entry_ask=50, exit_bid=51, exit_ask=52,
                     key="x", t_in=1, t_out=2, trade_age_in=1, exit_quote_age=1)
        event = dict(age=1, depth_age=1, aligned=True, key="x")
        buy = dict(event, bid=49, ask=50, t=1, levels=[[50, 3000]])
        sell = dict(event, bid=51, ask=52, t=2, levels=[[51, 3000]])
        day = "2026-12-22"
        data = [trade, dict(trade, t_in=3, t_out=4, exit_quote_age=None), dict(trade, t_in=5, t_out=6)]
        daily, rows = dated_costs.ledger(day, "s", data, {("s", 1, "buy"): buy, ("s", 1, "sell"): sell}, 100000)
        self.assertEqual(rows[0]["touch_pnl"], rows[0]["depth_pnl"])
        self.assertEqual(rows[0]["touch_qty"], 1950)
        self.assertIsNone(daily["touch"])
        self.assertIsNone(daily["depth"])
        self.assertEqual(rows[1]["touch_issue"], rows[2]["touch_issue"])
        self.assertNotIn("touch_pnl", rows[2])
        for pair in ((dict(buy, levels=[[50, 1]]), sell), (buy, dict(sell, levels=[[51, 100]])),
                     (dict(buy, aligned=False), sell), (buy, dict(sell, depth_age=6))):
            with self.assertRaises(ValueError):
                dated_costs.price(day, trade, 100000, "depth", pair)


if __name__ == "__main__":
    unittest.main()
