"""Small synthetic trigger fixtures and a read-only check of the nomination list."""

import csv
import unittest
from collections import Counter
from pathlib import Path

from research.audits.doc210.rules import PROFILES, decide


CHOICES = (Path(__file__).resolve().parents[3]
           / "data/replay/batch/doc205/tables/results_shadow_choices.csv")


class Nominations(unittest.TestCase):
    def test_frozen_selection(self):
        self.assertEqual(Counter(PROFILES.values()), {
            "failed_thrust": 14, "unconfirmed_recovery": 6, "trend_conflict": 4,
        })
        self.assertNotIn("fade20", PROFILES)
        with self.assertRaises(TypeError):
            PROFILES["fade20"] = "unconfirmed_recovery"

    @unittest.skipUnless(CHOICES.is_file(), "Local Doc 209 choices table unavailable")
    def test_exact_matches_with_selected_column(self):
        with CHOICES.open(encoding="utf-8-sig", newline="") as stream:
            selected = [(r["book"], r["selected"]) for r in csv.DictReader(stream)
                        if r["verdict"] == "repeated improvement"]
        self.assertCountEqual(PROFILES.items(), selected)


class EntryRules(unittest.TestCase):
    def test_thrust_requires_a_favorable_move_then_full_reversal(self):
        for side in (1, -1):
            def check(move, end):
                return decide("failed_thrust", side, (100, 100 + side * move, 100 + side * end))

            self.assertEqual(check(2, 0), "veto")
            self.assertEqual(check(2, -1), "veto")
            self.assertEqual(check(2, 1), "allow")
            self.assertEqual(check(0, -1), "allow")

    def test_recovery_requires_a_turn_and_covering_the_prior_offer(self):
        for side in (1, -1):
            def check(turn, bid, prior_bid=8, drop=2):
                prior = 100 - side * drop
                return decide("unconfirmed_recovery", side, (100, prior, prior + side * turn),
                              ((9, 10), (prior_bid, 9), (bid, 10)))

            self.assertEqual(check(1, 9), "allow")
            self.assertEqual(check(0, 9), "veto")
            self.assertEqual(check(1, 8.99), "veto")
            self.assertEqual(check(-1, 8, prior_bid=9), "allow")
            self.assertEqual(check(-1, 8, drop=0), "allow")

    def test_trend_uses_only_trigger_regime_and_direction(self):
        for side in (1, -1):
            for state in ("BREAKOUT", "DIRECTIONAL"):
                self.assertEqual(decide("trend_conflict", side, regime=state, regime_dir=-side), "veto")
                self.assertEqual(decide("trend_conflict", side, regime=state, regime_dir=side), "allow")
            for state in ("COMPRESSION", "EXHAUSTION", "RANGE", "UNCERTAIN", "WARMING"):
                self.assertEqual(decide("trend_conflict", side, regime=state, regime_dir=-side), "allow")

    def test_incomplete_markets_have_no_veto(self):
        for bad in (None, 0, -1, True, "99", float("nan"), float("inf")):
            self.assertEqual(decide("failed_thrust", 1, (100, 101, bad)), "unknown")
        for bad in (None, (8,), (8, 7), (8, None), (False, 8), (8, float("inf"))):
            self.assertEqual(decide("unconfirmed_recovery", 1, (100, 98, 97),
                                    ((9, 10), (8, 9), bad)), "unknown")
        self.assertEqual(decide("unconfirmed_recovery", 1, (100, 98, 97)), "unknown")
        self.assertEqual(decide("failed_thrust", 1, (100, 101)), "unknown")

    def test_bad_metadata_and_unknown_rules(self):
        for side in (None, 0, 2, True, "CE"):
            self.assertEqual(decide("failed_thrust", side, (100, 101, 100)), "unknown")
        for state, direction in ((None, -1), ("MISSING", -1), ("BREAKOUT", None),
                                 ("DIRECTIONAL", True), ("DIRECTIONAL", 2)):
            self.assertEqual(decide("trend_conflict", -1, regime=state, regime_dir=direction), "unknown")
        with self.assertRaises(ValueError):
            decide("spread_toll", 1)
