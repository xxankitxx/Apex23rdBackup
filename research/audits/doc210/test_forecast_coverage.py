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
        detail = target["forecast_exit_detail"]
        self.assertEqual(detail["reasons"], {"other_side": 1})
        self.assertEqual(detail["first"], detail["last"])
        self.assertEqual(detail["first"], dict(checked_s=e.now_s, forecast_s=e.now_s, expiry=e.w0,
                                               strike=25000., rr="CE", native="flat", reason="other_side"))
        self.assertIn("11:00:00 IST · 25000 CE · original flat", target["variant"]["issue"])
        self.assertEqual(target["variant"]["net"], 0.)
        self.assertTrue(target["variant"]["open"])
        self.assertIn("1 forecast update.", target["variant"]["issue"])
        self.assertEqual(other["forecast_exit_gaps"], 0)
        self.assertIsNone(other["forecast_exit_detail"])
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

    def test_pending_original_request_is_already_a_native_forecast_candidate(self):
        e = observation()
        packet = capture(e)
        c = Comparison(packet[1])
        held = c.variants.books[P05].pos = holding(e)
        c.pred.now = e.now_s
        c.books[P05].ctl["pending_entry"] = {"key": held["key"]}
        c.pred.before_decisions(c.books, c.variants.books, e.now_s, e.w0)
        self.assertEqual(c.pred.native_state, {})
        # A cancellation or different pending order later in the same
        # second must not change what was requested at forecast time.
        c.books[P05].ctl["pending_entry"]["key"] = held["key"].replace("CE", "PE")
        c.pred.before_decisions(c.books, c.variants.books, e.now_s + .8, e.w0)
        self.assertEqual(c.pred.native_state, {})
        c.pred.now += 1
        c.pred.before_decisions(c.books, c.variants.books, e.now_s + 1, e.w0)
        self.assertEqual(c.pred.native_state, {P05: "another entry pending"})

    def test_stale_calibrated_edge_is_flagged_without_changing_the_actual_exit(self):
        e = observation()
        pred = e.ctx["pred"]
        pred.now = e.now_s - .01  # previous integer second
        pred.cur = {(25000., 0): dict(edge=.08, edge_cal=.01)}
        packet = capture(e)
        c = Comparison(packet[1])
        c.variants.books[P05].pos = holding(e)
        c.update(*packet)
        self.assertTrue(c.variants.books[P05].pos["pending"]["reason"].startswith("FORECAST GONE"))
        c.lag_ms = 0
        report = c.report("Tracking", {})
        row = report["books"][P05]
        self.assertEqual(row["forecast_exit_gaps"], 0)  # edge present
        self.assertEqual(row["forecast_exit_detail"]["reasons"], {"stale": 1})
        self.assertEqual(row["forecast_exit_detail"]["first"]["forecast_s"], pred.now)
        self.assertIn("earlier forecast second", row["variant"]["issue"])
        self.assertFalse(c.mismatch)
        self.assertEqual(render(report).count('data-delta="" data-check="1"'), 1)
        self.assertEqual(pred.cur, {(25000., 0): dict(edge=.08, edge_cal=.01)})

    def test_first_and_last_details_persist_without_mixing_sides_or_mutating_earlier_reports(self):
        model = _ObservedPred()
        model.variant_only, model.native_state = (P05,), {P05: "flat"}
        model.checked_s = model.now = 1.
        model.line_out, model.cur = .03, {}
        gx = dict(strike=25000., rr=0)
        self.assertIsNone(copy(model).void(P05, gx, 1))
        old, _ = model.exit_warning(P05)
        model.now, model.checked_s = 2., 2.7
        model.cur = {(25000., 0): dict(edge=.02, edge_cal=None)}
        for _ in range(2):
            self.assertIsNone(copy(model).void(P05, gx, 1))
        model.now, model.checked_s = 3., 3.99
        self.assertIsNone(copy(model).void(P05, dict(strike=25100., rr=1), -1))
        model.now, model.checked_s = 4., 4.99
        model.cur[(25000., 0)]["edge_cal"] = .06
        self.assertIsNone(copy(model).void(P05, gx, 1))  # fresh again
        detail, warning = model.exit_warning(P05)
        self.assertEqual(old["reasons"], {"empty": 1})
        self.assertEqual(detail["reasons"], {"empty": 1, "no_calibrated": 1, "not_scored": 1})
        self.assertEqual(detail["first"], old["first"])
        self.assertEqual(detail["last"]["rr"], "PE")
        self.assertEqual(detail["last"]["checked_s"], 3.99)
        self.assertIn("25100 PE", warning)
        self.assertEqual(model.exit_gaps[P05], 3)
        self.assertEqual(model.exit_warning(P02), (None, ""))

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
