"""One-observation checks for the private forecast exit observer. No feed or replay."""

from copy import copy, deepcopy
import unittest

from apex.engine.pred import Pred
from research.audits.doc210.display import render
from research.audits.doc210.live_session import Comparison, _ObservedPred
from research.audits.doc210.test_live_session import capture, observation


P02, P05 = "p02_clock", "p05_adaptive"


def holding(e):
    o = e.ctx["options"][0]
    return dict(key=o["key"], id=o["id"], rr=o["rr"], strike=o["strike"], expiry=o["expiry"],
                t_in=e.now_s, trigger_t=e.now_s - 1, qty=65, entry=100., dir=1,
                best=25005., fut_in=25005.,
                gx=dict(tp=1e9, sl=1e9, hold=300, tp_prem=.05, sl_prem=.05))


class ForecastCoverage(unittest.TestCase):
    def test_private_missing_exit_edge_hides_only_affected_difference(self):
        e = observation()
        # A forecast for the same strike on the other side cannot price a call.
        e.ctx["pred"].cur = {(25000., 1): dict(edge=.01, edge_cal=.01)}
        packet = capture(e)
        c = Comparison(packet[1])
        c.variants.books[P02].pos = holding(e)
        c.update(*packet)
        c.lag_ms = 0
        report = c.report("Tracking", {})
        target, other = report["books"][P02], report["books"][P05]
        self.assertFalse(c.mismatch)
        self.assertTrue(report["comparable"])
        self.assertEqual(target["forecast_exit_gaps"], 1)
        self.assertEqual(target["variant"]["net"], 0.)
        self.assertTrue(target["variant"]["open"])
        self.assertIn("1 forecast update.", target["variant"]["issue"])
        self.assertEqual(other["forecast_exit_gaps"], 0)
        self.assertFalse(other["variant"]["issue"])
        self.assertEqual(render(report).count('data-delta="" data-check="1"'), 1)
        self.assertIn("Missing exit forecast", render(report))
        self.assertEqual(e.ctx["pred"].cur, {(25000., 1): dict(edge=.01, edge_cal=.01)})

    def test_same_original_holding_does_not_claim_variant_only_gap(self):
        e = observation()
        packet = capture(e)
        c = Comparison(packet[1])
        # A continuing holding does not generate a new wire update.
        packet[1]["updates"].pop(P05)
        for books in (c.books, c.control.books, c.variants.books):
            books[P05].pos = holding(e)
        c.update(*packet)
        self.assertFalse(c.mismatch)
        self.assertFalse(c.pred.exit_gaps)

    def test_premium_barrier_preempts_forecast_lookup(self):
        e = observation()
        packet = capture(e)
        c = Comparison(packet[1])
        c.variants.books[P02].pos = dict(holding(e), entry=90.)
        c.update(*packet)
        self.assertIn("premium", c.variants.books[P02].pos["pending"]["reason"])
        self.assertFalse(c.pred.exit_gaps)

    def test_only_exit_queries_count_and_duplicate_forecasts_are_coalesced(self):
        model = _ObservedPred()
        model.now, model.line_out, model.cur = 1., .03, {}
        model.variant_only = (P05,)
        gx = dict(strike=25000., rr=0)
        private = copy(model)
        private.edge_of(25000., 0)  # an entry lookup
        private.void(P02, gx, 1)  # a different book
        private.void(P05, dict(gx, strike=None), 1)  # other expiry
        private.line_out = None
        private.void(P05, gx, 1)  # no exit line
        self.assertFalse(model.exit_gaps)
        self.assertIsNone(copy(model).void(P05, gx, 1))
        self.assertIsNone(copy(model).void(P05, gx, 1))
        self.assertEqual(model.exit_gaps[P05], 1)
        model.now = 2.
        self.assertIsNone(copy(model).void(P05, gx, 1))
        self.assertEqual(model.exit_gaps[P05], 2)

    def test_raw_and_calibrated_exit_consume_the_correct_transmitted_edge(self):
        model = _ObservedPred()
        model.variant_only = (P02, P05)
        model.now, model.line_out = 1., .03
        model.cur = {(25000., 0): dict(edge=.015, edge_cal=.06)}
        before = deepcopy(model.cur)
        gx = dict(strike=25000., rr=0)
        self.assertTrue(model.void(P02, gx, 1).startswith("FORECAST GONE"))
        self.assertIsNone(model.void(P05, gx, 1))
        self.assertEqual(model.cur, before)
        self.assertFalse(model.exit_gaps)
        model.cur[(25000., 0)]["edge_cal"] = None
        self.assertEqual(model.void(P02, gx, 1), Pred.void(model, P02, gx, 1))
        self.assertIsNone(model.void(P05, gx, 1))
        self.assertEqual(model.exit_gaps, {P05: 1})
