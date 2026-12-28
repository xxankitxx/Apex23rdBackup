"""Only small, isolated report records. No engine, quotes, tapes or broker."""
import json
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from apex.conductor import evolution_evidence as ev


DAY = "2026-12-28"
T = datetime.fromisoformat(f"{DAY}T10:00:00+05:30").timestamp()
K = "NIFTY|OPT|2026-12-29|25350|PE"
PAPER = f"paper/conductor_{DAY}.jsonl"
DETAIL = f"evidence/{DAY}.jsonl"
SR = f"evidence/sr-paper-{DAY}.jsonl"


def _event(kind, seconds, **fields):
    return dict(event=kind, t=T + seconds, time=ev._clock(T + seconds), book="apex_edge", key=K, **fields)


def _journal(**changes):
    sale = _event("exit", 10, fill_in="touch", fill_out="sweep", net_rs=126,
                  fill_entry=100, fill_exit=101, fees_rs=4)
    sale.update(changes)
    return [_event("owner", 0), _event("entry", 1, lots=2, trigger=T), sale]


def _vector(stage, **changes):
    at = {"before": T - .5, "signal": T, "fill": T + 1, "sale": T + 9}[stage]
    event = {"before": T, "signal": T, "fill": T + 1, "sale": T + 10}[stage]
    v = dict(stage=stage, trade=json.dumps([K, T + 1, "apex_edge", T]), at=at, schema=194, delivered=at + .1,
             holding=stage in ("fill", "sale"), contract=[25350, "PE"], event=event,
             six=dict(score=15, grade="Mixed", gradeVersion=2, essential=True,
                      rows=[["anchor", 15, .8, 3], ["stocks", 20, .9, -2], ["structure", 15, .5, 0],
                            ["flow", 30, 0, None]]),
             call=dict(version=4, sw=["TEST"]), readings={"winchance": {"from": {"p": 60}}}, size={"topBid": 130})
    v.update(changes)
    return v


def _row(*vectors, **changes):
    r = dict(day=DAY, at=T + 3, worker="a", trade=[K, T + 1, T, "apex_edge"], contract=[25350, "PE", 130],
             reading=[0, 85, 15, "Mixed", True, False], vectors=vectors,
             heldExit=dict(contract="25350|PE", units=130, netRs=156, bidSweep=101.4,
                           quoteAt=T + 2, depthAt=T + 2, validUntil=T + 5))
    r.update(changes)
    return r


class Diagnostics(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.write(PAPER, *_journal())

    def write(self, rel, *rows):
        p = self.root / rel
        p.parent.mkdir(exist_ok=True)
        p.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")

    def read(self):
        report = ev.analyze(self.root, DAY)
        json.dumps(report, allow_nan=False)
        return report

    def test_closes_and_seven_pretrigger_scores(self):
        self.write(DETAIL, _row(_vector("before"), _vector("fill")),
                   _row(_vector("sale"), at=T+10, heldExit=None))
        r = self.read()
        self.assertEqual(len(r["scores"]), 7)
        self.assertEqual(r["scores"][0]["result"], "For 1/1 · Against —")
        self.assertEqual(r["scores"][1]["result"], "For — · Against 1/1")
        self.assertEqual(r["scores"][2]["sample"], "0/1")
        self.assertIn("1 neutral", r["scores"][4]["note"])
        d = r["detail"]
        self.assertEqual(d["score_version"], '[194,2,4,["TEST"]]')
        self.assertEqual(d["funnel"]["moments"], 1)
        self.assertEqual(d["observer"]["sales"], 1)
        self.assertEqual(d["fill_brier"], .16)
        t = d["trade_evidence"][0]
        self.assertEqual((t["time"], t["units"], t["first_grade_s"], t["full_bid_peak"]), ("10:00:01", 130, 2, 156))

    def test_post_trigger_vector_is_not_a_pre_trigger_reading(self):
        for changes in (dict(delivered=T+.01), dict(at=T-5), dict(contract=[25300, "PE"]),
                        dict(trade=json.dumps([K, T+1, "other", T])), dict(event=T-.1), dict(missing=True)):
            with self.subTest(changes):
                self.write(DETAIL, _row(_vector("before", **changes), _vector("signal"), _vector("fill")))
                r = self.read()
                self.assertEqual(r["detail"]["observer"]["before"], 0)
                self.assertTrue(all(x["sample"] == "0/1" for x in r["scores"]))

    def test_no_after_cost_label_for_an_unsettled_or_unpriced_trade(self):
        self.write(DETAIL, _row(_vector("before"), _vector("fill"), _vector("sale")))
        for journal in (_journal()[:2], _journal(net_rs=None), _journal(fill_in="ltp"), _journal(unpriced=True)):
            with self.subTest(journal):
                self.write(PAPER, *journal)
                r = self.read()
                self.assertNotIn("fill_brier", r["detail"])
                self.assertEqual(r["scores"][0]["result"], "No matched result")
                self.assertIsNone(r["detail"]["trade_evidence"][0]["full_bid_peak"])

    def test_full_size_marks_require_quantity_depth_and_clocks(self):
        for changes in (dict(depthAt=T), dict(validUntil=T+2), dict(units=65), dict(contract="25350|CE"),
                        dict(bidSweep=None), dict(quoteAt=T+4)):
            with self.subTest(changes):
                r = _row()
                r["heldExit"].update(changes)
                self.write(DETAIL, r)
                self.assertIsNone(self.read()["detail"]["trade_evidence"][0]["full_bid_peak"])
        r = _row()
        r["heldExit"]["units"] = r["contract"][2] = 65
        self.write(DETAIL, r)
        self.assertIsNone(self.read()["detail"]["trade_evidence"][0]["full_bid_peak"])
        self.write(PAPER, *_journal(fill_exit=100, net_rs=-4))
        self.assertIsNone(self.read()["detail"]["trade_evidence"][0]["full_bid_peak"])

    def test_duplicate_snapshot_excludes_section_without_losing_funnel(self):
        self.write(DETAIL, _row(_vector("before")), _row(_vector("before")))
        r = self.read()
        self.assertIn("funnel", r["detail"])
        self.assertNotIn("observer", r["detail"])
        self.assertTrue(r["issues"])
        with (self.root/PAPER).open("ab") as f:
            f.write(b'{"broken"')
        self.assertNotIn("funnel", self.read()["detail"])

    def test_sampled_drawdown_includes_prior_cash_and_marks_in_time_order(self):
        next_trade = [_event("owner", 20), _event("entry", 21, lots=2, trigger=T+20),
                      _event("exit", 30, fill_in="sweep", fill_out="sweep", net_rs=-134,
                             fill_entry=100, fill_exit=99, fees_rs=4)]
        self.write(PAPER, *_journal(), *next_trade)

        def mark(seconds, amount, units=130):
            lag = 20 if seconds > 20 else 0
            r = _row(at=T+seconds, trade=[K, T+1+lag, T+lag, "apex_edge"])
            r["heldExit"].update(units=units, netRs=amount, quoteAt=T+seconds, depthAt=T+seconds,
                                 validUntil=T+seconds+3)
            return r

        # First position reaches +500 and settles at +126. The next falls to
        # -300 relative to the new balance. Peak minus trough is 500-(126-300).
        # Taking only the two sale values would report a drawdown of 134.
        self.write(DETAIL, mark(2, -25), mark(3, 500), mark(7, 250), mark(8, 3500, 65),
                   mark(22, -300), mark(23, 320), mark(25, -100))
        r = self.read()["detail"]["observer"]
        self.assertEqual(r["sampled_drawdown_rs"], 674)
        self.assertEqual((r["bid_samples"], r["marked_trades"], r["latest_bid_at"]), (6, 2, "10:00:25"))
        self.write(DETAIL, mark(2, 240), mark(4, -640), mark(6, 760))
        self.assertEqual(self.read()["detail"]["observer"]["sampled_drawdown_rs"], 880)
        self.write(DETAIL, mark(3, 5000, 65))
        self.assertIsNone(self.read()["detail"]["observer"]["sampled_drawdown_rs"])

    def test_missing_grade_does_not_become_zero(self):
        v = _vector("fill")
        v["six"].update(score=None, essential=False, grade="Insufficient evidence")
        v["size"]["topBid"] = None
        self.write(DETAIL, _row(v, reading=[5, 90, None, "Insufficient evidence", False, False]))
        d = self.read()["detail"]
        self.assertEqual(d["observer"]["fills"], 0)
        self.assertEqual(d["observer"]["missing_bid"], 1)
        self.assertEqual(d["observer"]["graded"], 0)
        self.assertEqual(d["fill_brier"], .16)

    def test_observer_restarts_and_mixed_versions(self):
        next_trade = [_event("owner", 20), _event("entry", 21, lots=2, trigger=T+20),
                      _event("exit", 30, fill_in="sweep", fill_out="sweep", net_rs=126,
                             fill_entry=100, fill_exit=101, fees_rs=4)]
        self.write(PAPER, *_journal(), *next_trade)
        changed = _vector("before", trade=json.dumps([K, T+21, "apex_edge", T+20]),
                          at=T+19, delivered=T+19.3, event=T+20)
        changed["six"]["gradeVersion"] = 3
        self.write(DETAIL, _row(_vector("before"), gaps=23, ageRejected=2),
                   _row(changed, at=T+23, trade=None, gaps=24, ageRejected=2, worker="b"))
        r = self.read()
        d = r["detail"]
        self.assertFalse(r["scores"])
        self.assertIsNone(d["score_version"])
        self.assertEqual(d["observer"]["workers"], 2)
        self.assertEqual(d["observer"]["counter_max"], {"gaps": 24, "ageRejected": 2})

    def test_forecasts_distinguish_censored_lapsed_and_unlinked(self):
        def sample(i):
            return dict(forecast_id=str(i), day=DAY, role="sample", issued_t=T, training_cutoff="2026-12-24",
                        forecast={"pT": {"300": .7}}, feature_cutoff_t=T,
                        target_spec=dict(barrier=.05, delay_s=1, entry="ask", mark="bid", label_version=2, horizons=[300]))
        def outcome(i, status, first=None, t=T+300):
            return dict(forecast_id=str(i), kind="outcome", status=status, t=t, first={"300": first})
        self.write(f"paper/forecasts_{DAY}.jsonl", *(sample(i) for i in range(6)), dict(sample(6), feature_cutoff_t=T+2), sample(7))
        self.write(f"paper/outcomes_{DAY}.jsonl", outcome(0, "ok", "T"), outcome(1, "ok", "A"),
                   outcome(2, "ok", "U"), outcome(3, "L"), outcome(4, "restart", t=0),
                   outcome(6, "ok", "N", t=T+303), outcome(7, "ok", "N", t=T+30))
        self.assertEqual(self.read()["detail"]["forecasts"],
                         dict(samples=8, scored=2, excluded=4, lapsed=1, unlinked=1, brier=.29))

    def test_sr_journal_closed_open_or_cash_mismatch(self):
        account = dict(day=DAY, at=T+2, revision=2, start=100000, cash=100126, policy="same",
                       signals=1, closed=1, skipped=0, ended=True)
        events = [dict(kind="sold", at=T+1, trade=dict(net=126, qty=130, entry=100, exit=101, fees=4)),
                  dict(kind="end", at=T+2)]
        self.write(SR, dict(account=account, events=events))
        self.assertEqual(self.read()["detail"]["sr"]["reported_net"], 126)
        self.write(SR, dict(account=dict(account, pos={"qty": 130}), events=events))
        self.assertIsNone(self.read()["detail"]["sr"]["reported_net"])
        self.write(SR, dict(account=dict(account, cash=100127), events=events))
        self.assertNotIn("sr", self.read()["detail"])

    def test_only_regular_performance_windows(self):
        r = dict(wall=DAY+" 15:44:11", mkt="15:43", n=100, over300=1, max=400, p95=39)
        self.write(f"logs/perf_{DAY}.jsonl", r, dict(r, mkt="08:55", max=10000), dict(r, mkt="15:46", max=181000))
        perf = self.read()["detail"]["performance"]
        self.assertEqual((perf["windows"], perf["worst_ms"], perf["over300"]), (1, 400, 1))

    def test_wrong_day_or_large_input(self):
        self.write(DETAIL, _row(day="2026-12-24"))
        self.assertNotIn("observer", self.read()["detail"])
        self.assertTrue(ev.analyze(self.root, "../bad")["issues"])
        (self.root/PAPER).write_bytes(b" " * (ev.MB + 2))
        self.assertNotIn("funnel", self.read()["detail"])


if __name__ == "__main__":
    unittest.main()
