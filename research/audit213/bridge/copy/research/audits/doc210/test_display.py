"""In-memory presentation checks. No browser, engine or market data required."""

from copy import deepcopy
import unittest

from research.audits.doc210.display import render
from research.audits.doc210.rules import PROFILES


def pair():
    original = dict(net=-1000.12, fees=12.34, trades=2, wins=1, losses=1, open=True,
                    pending=False, touch=1, issue="")
    return dict(rule="failed_thrust", native=original,
                variant=dict(original, net=-995.06, fees=7.80, trades=1, wins=0,
                             open=False, pending=True, touch=0),
                veto=3, unknown=2)


class Display(unittest.TestCase):
    def setUp(self):
        self.book = pair()
        self.report = dict(day="2026-12-28", asof="10:00:02", status="Tracking",
                           written_at=1234567890, issues=[], comparable=True,
                           steps=42, lag_ms=27, gaps=0, books={"conductor_alt": self.book})

    def test_booked_difference_and_independent_positions(self):
        self.book["variant"]["unaffordable"] = 2
        page = render(self.report)
        for value in ("-1,000.12", "-995.06", "+5.06", "12.34", "7.80", "Holding", "Pending",
                      "Shadow · unaffordable orders 2", "failed_thrust", "27 ms", "10:00:02",
                      'data-veto="3"', 'data-unknown="2"', 'data-active="1"', "closed trades only"):
            self.assertIn(value, page)
        self.assertNotIn("Comparison unavailable", page)
        self.book["variant"]["net"] = -1000.13
        self.assertIn('class="delta down">-0.01', render(self.report))
        self.book["variant"]["net"] = -1000.12
        self.assertIn('data-delta="0.0"', render(self.report))

    def test_unpriced_leg_suppresses_only_affected_delta(self):
        self.report["books"]["conductor_f2"] = pair()
        for changes in (dict(net=None), dict(net=float("nan")), dict(fees=None),
                        dict(issue="missing exit frame")):
            with self.subTest(changes=changes):
                self.book["native"] = dict(pair()["native"], **changes)
                page = render(self.report)
                self.assertIn('data-delta="" data-check="1"', page)
                self.assertIn("Original · " + changes.get("issue", "Incomplete pricing"), page)
                self.assertEqual(page.count("+5.06"), 1)

    def test_session_problems_block_comparison(self):
        for changes in (dict(comparable=False), dict(gaps=1), dict(issues=["frame missing"])):
            with self.subTest(changes=changes):
                page = render(dict(self.report, **changes))
                self.assertIn("Comparison unavailable", page)
                self.assertNotIn("+5.06", page)
                self.assertIn('data-delta=""', page)

    def test_empty_or_final_snapshot_does_not_claim_tracking(self):
        page = render(dict(self.report, status="Stopped", books={}, lag_ms=None))
        self.assertIn("No book snapshots available.", page)
        self.assertIn('data-stamp="0" role="alert" hidden', page)
        self.assertIn('data-stamp="1234567890"', render(self.report))
        self.assertIn("Snapshot over 45 seconds old", render(self.report))

    def test_text_is_escaped_and_render_is_read_only(self):
        payload = '</script><img src="bad">&'
        self.book["native"]["issue"] = payload
        report = dict(self.report, issues=[payload], books={payload: self.book})
        original = deepcopy(report)
        page = render(report)
        self.assertEqual(report, original)
        self.assertNotIn(payload, page)
        self.assertEqual(page.count("&lt;/script&gt;&lt;img"), 3)
        self.assertNotIn("https://", page)
        self.assertNotIn("fetch(", page)

    def test_each_profile_has_one_pair_and_no_basket_total(self):
        books = {name: dict(pair(), rule=rule) for name, rule in PROFILES.items()}
        page = render(dict(self.report, books=books))
        self.assertEqual(page.count("<tbody "), len(PROFILES))
        for name in PROFILES:
            self.assertEqual(page.count(f"<code>{name}</code>"), 1)
        self.assertNotIn(f"{5.06 * len(books):+,.2f}", page)
