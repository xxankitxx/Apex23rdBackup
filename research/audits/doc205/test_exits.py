"""Local in-memory checks for the two independent Doc 205 exit overlays."""
import json
import unittest
from copy import deepcopy
from datetime import datetime

from apex import config
from apex.engine.summit_entry import fees
from research.audits.doc205.exit_rules import initialize, evaluate


class ExitScenarios(unittest.TestCase):
    def setUp(self):
        self.start_trade()

    def start_trade(self, mode="AE", d=1):
        self.d = d
        self.opened = datetime(2026, 12, 8, 11, tzinfo=config.IST).timestamp()
        self.side = "CE" if d > 0 else "PE"
        self.key = "NIFTY|OPT|2026-12-08|25900|" + self.side
        self.other = self.key[:-2] + ("PE" if d > 0 else "CE")
        self.pos = dict(key=self.key, t_in=self.opened, rr=self.side, dir=d,
                        fill_entry=100., entry=95., qty=975, buy_fee=round(fees(975, 97500, True, "2026-12-08"), 2),
                        fill_in="sweep", fut_in=25910., spot_in=25900.,
                        orb={"or_hi":25900., "or_lo":25860.} if d > 0 else {"or_hi":25940., "or_lo":25900.})
        ctx = self.frame(-1, 100, movement=0, mirror_bid=70.)
        self.state = initialize("spot_orb45", {"key":self.key},ctx)
        self.state["enabled"] = mode

    def frame(self, sec, bid=94, *, movement=-6, mirror_bid=78., breadth=.71, delay=.05):
        now = self.opened + sec
        stamp = round((now-delay)*1e9)
        opt = dict(id=0, key=self.key, bid=bid, ask=bid+.15, ltp=bid, age=delay)
        other = dict(id=1, key=self.other, bid=mirror_bid, ask=mirror_bid+.2, age=.1)
        snap = dict(depth_ns=[stamp], recv_ns=[stamp], bpx=[[bid, bid-.5]], bq=[[650, 650]], bqty=[650])
        return dict(now_s=now, now_dt=datetime.fromtimestamp(now, config.IST), entry_snap=snap,
                    spot=25900.+self.d*movement, spot_age=.2,
                    fut_mid=25910.+self.d*movement, fut_age=.15,
                    regime=dict(state="DIRECTIONAL", dir=-self.d, breadth=breadth),
                    blackout={"on":False}, by_key={self.key:opt, self.other:other})

    def step(self, sec, bid=94., **kwargs):
        return evaluate(self.state, self.pos, self.frame(sec, bid, **kwargs))

    def test_full_after_fee_mark_and_later_depth(self):
        original = deepcopy(self.pos)
        context = self.frame(1)
        before = deepcopy(context)
        first = evaluate(self.state, self.pos, context)
        self.assertAlmostEqual(first["trigger_bid"], 94.-.5/3)
        self.assertLess(first["net_pct"], -6.3)
        self.assertIsNone(first["bid"])
        self.assertEqual(context, before)
        self.assertEqual(self.pos, original)
        self.assertEqual(self.step(2)["state"], "awaiting fresh depth")
        self.assertIsNone(self.step(2.1, 96, delay=.1)["bid"])
        ctx = self.frame(2.2, 96)
        ctx["entry_snap"]["depth_ns"] = [round((self.opened+2.)*1e9)]
        self.assertIsNone(evaluate(self.state,self.pos,ctx)["bid"])
        result = self.step(2.3, 97.)
        self.assertAlmostEqual(result["bid"], 97.-.5/3)
        self.assertIsNone(result["exit_a"])
        self.assertEqual(result["exit_e"], "E early failure")
        self.assertEqual(result["trigger_t"], self.opened+2)
        self.assertEqual(self.pos, original)
        json.dumps(result,allow_nan=False)

    def test_call_and_put_deterioration(self):
        for d in (1,-1):
            self.start_trade("A",d)
            self.step(1, 113., movement=15.)
            self.step(2, 105.)
            self.step(3, 104.)
            result = self.step(3.2, 102.)
            self.assertEqual(result["exit_a"], "A premise lost")
            self.assertIsNone(result["exit_e"])
            self.assertEqual(result["anchor"], "opening boundary")
            self.assertTrue(result["lost"] and result["adverse"])

    def test_native_exit_pending_blackout_and_risk_have_priority(self):
        for field in ("pending", "unresolved", "risk_only", "blackout"):
            self.start_trade()
            self.step(1)
            self.step(2)
            ctx = self.frame(2.2)
            if field in ("pending","unresolved"):
                self.pos[field] = True
            else:
                ctx[field] = {"on":True} if field == "blackout" else True
            self.assertIsNone(evaluate(self.state,self.pos,ctx)["bid"])
            self.assertNotIn("intent", self.state)
            self.assertNotIn("peak", self.state)

    def test_no_same_quote_exit_and_unfilled_expires(self):
        self.step(1)
        self.step(2)
        for sec in (2.1, 3, 4, 5, 6, 7):
            ctx = self.frame(sec)
            ctx["entry_snap"]["recv_ns"][0] = round((self.opened + 2)*1e9)
            self.assertIsNone(evaluate(self.state,self.pos,ctx)["bid"])
        self.assertEqual(self.step(7.1)["state"],"unfilled exit expired")
        self.assertEqual(self.state["expired"],1)
        self.assertIsNone(self.step(7.2)["bid"])

    def test_insufficient_and_torn_books_never_trigger(self):
        for sec in range(1,9):
            ctx = self.frame(sec)
            snap = ctx["entry_snap"]
            opt = ctx["by_key"][self.key]
            if sec == 1:
                snap["bqty"][0] = 20  # visible first level cannot exceed quote size
            elif sec == 2:
                snap["bpx"][0][0] -= 1
            elif sec == 3:
                snap["depth_ns"][0] = round(self.opened*1e9)
            elif sec == 4:
                opt["age"] = 6.
            elif sec == 5:
                opt["age"] = -.1
            elif sec == 6:
                opt["key"] = self.other
            elif sec == 7:
                opt["ask"] = opt["bid"] - .10
            else:
                snap["depth_ns"][0] += int(1e9)
            self.assertEqual(evaluate(self.state,self.pos,ctx)["state"], "no whole bid")
        self.assertNotIn("peak", self.state)

    def test_frozen_pullback_and_proxy(self):
        self.pos.pop("orb")
        self.pos["pb"] = {"pbx":25882.}
        first = self.step(1, 94)
        self.assertEqual(first["anchor"],"pullback extreme")
        self.assertFalse(first["lost"])
        self.pos["pb"]["pbx"] = 25900.
        self.assertFalse(self.step(2)["lost"])
        self.start_trade()
        self.pos.pop("orb")
        self.assertEqual(self.step(1)["anchor"],"trigger spot proxy")

    def test_no_counter_evidence_no_exit(self):
        self.step(1, 113., movement=15.)
        for n in range(2,6):
            result = self.step(n, 103., mirror_bid=65., breadth=.2)
            self.assertIsNone(result["bid"])
        self.assertNotIn("intent", self.state)
        # If the future points with the trade, breadth of .8 is only .2 against.
        ctx = self.frame(6, 103., mirror_bid=60., breadth=.8)
        ctx["regime"]["dir"] = 1
        self.assertAlmostEqual(evaluate(self.state,self.pos,ctx)["breadth_against"],.2)

    def test_runner_under_e_requires_both_confirmations(self):
        for mode in ("E","AE"):
            self.start_trade(mode)
            self.step(1, 125., movement=25., mirror_bid=65.)
            for n in (2,3,4):
                self.assertIsNone(self.step(n, 105., mirror_bid=63.)["bid"])
            self.assertNotIn("intent", self.state)
            self.step(5, 105.)
            self.step(6, 105.)
            result = self.step(6.2, 104.)
            self.assertEqual(result["exit_e"], "E runner failed")

    def test_stall_needs_coverage_and_confirmed_loss(self):
        self.start_trade("E")
        for n in range(1,300):
            self.assertIsNone(self.step(n,99.)["bid"])
        self.assertEqual(self.step(300,99.)["state"],"stall")
        self.step(301,99.)
        self.assertEqual(self.step(301.2, 98.)["exit_e"], "E stall")
        self.start_trade("E")
        for n in range(1,307):
            self.step(n,99., delay=.1 if n%2==0 else 6.)
        self.assertNotIn("intent",self.state)

    def test_giveback_separate_from_initial_loss(self):
        self.start_trade("E")
        self.step(1, 107., movement=7.)
        self.step(2, 99.)
        self.step(3, 99.)
        self.assertEqual(self.step(3.1, 99.)["exit_e"], "E giveback")
        self.start_trade("A")
        self.step(1, 107., movement=7.)
        for n in range(2,6):
            self.assertIsNone(self.step(n,99.)["bid"])

    def test_repeated_snapshot_and_bad_index_input(self):
        self.step(1)
        self.assertEqual(self.step(2,delay=1.05)["state"], "unchanged quote or depth")
        ctx = self.frame(3)
        ctx["spot_age"] = 6
        self.assertEqual(evaluate(self.state,self.pos,ctx)["state"],"stale underlying")
        self.assertNotIn("intent",self.state)
        self.assertEqual(self.step(10)["state"], "sampling gap")
        self.assertNotIn("peak", self.state)

    def test_no_cross_trade_or_ltp(self):
        self.step(1)
        self.pos["t_in"] += .1
        self.assertEqual(self.step(2)["state"], "position mismatch")
        self.start_trade()
        self.pos["fill_in"] = "ltp"
        self.assertEqual(self.step(1)["state"], "invalid opening data")


if __name__ == "__main__":
    unittest.main()
