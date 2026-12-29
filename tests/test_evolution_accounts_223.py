"""Offline, isolated close-file checks. No simulation, engine imports or tape reads."""
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import tempfile
import unittest

from apex.conductor import evolution_accounts as audit
from research.audits.doc210.rules import PROFILES


DAY = "2026-12-28"
BASE = datetime.fromisoformat(DAY).replace(tzinfo=timezone(timedelta(hours=5, minutes=30))).timestamp()


def event(typ, at, **fields):
    return dict(event=typ, t=BASE + at, time=f"{at//3600:02}:{at//60%60:02}:{at%60:02}", **fields)


def evidence(closes=()):
    """Explicit cash, minute heartbeat and daily save rows."""
    ev = [event("flat", m*60) for m in range(555, 946)]
    book = dict(day=DAY, pos=None, trades=[], capital=100000.0)
    for at, net in closes:
        key = "NIFTY|OPT|2026-12-29|25400|CE"
        en = event("entry", at, book="pullback", lots=10, entry=100., key=key)
        sample = event("path", at+2, bid_basis="sweep", bid=106, key=key)
        book["capital"] += net
        sold = 100 + (net+50)/650
        data = dict(key=key, fill_in="touch", fill_out="sweep", fill_entry=100., fill_exit=sold,
                    exit=sold, net_rs=net, fees_rs=50.)
        ex = event("exit", at+20, book="pullback", capital=book["capital"], **data)
        ev.extend((en, sample, ex))
        book["trades"].append(dict(data, t_in=en["t"], time_in=en["time"], t_out=ex["t"], time_out=ex["time"],
                                   src="pullback", lots=10, qty=650, true_fill=True, entry=100.,
                                   capital_after=book["capital"]))
    return sorted(ev, key=lambda e: e["t"]), book


def jsonl(path, rows):
    path.write_text("".join(json.dumps(o) + "\n" for o in rows), encoding="utf8")


class Accounts(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.paper = self.root / "paper"
        self.paper.mkdir()
        self.save = self.paper / f"{DAY}.json"
        self.books = {}
        self.one = [(36001, 13000)]

    def add(self, pair, name="conductor"):
        events, book = pair
        path = self.paper / f"{name}_{DAY}.jsonl"
        jsonl(path, events)
        self.books[name] = book
        self.save.write_text(json.dumps(self.books), encoding="utf8")
        return path

    def live(self):
        out = audit.analyze(self.root, DAY)
        json.dumps(out, allow_nan=False)
        return out["accounts"]["conductor"]

    def test_feed_blackout_lines_are_not_coverage(self):
        # docs/225 H-04: the engine writes "flat: data blackout" once a minute while the feed is dead.
        events, book = evidence()
        for e in events:
            if 600*60 <= e["t"] - events[0]["t"] + 555*60 < 630*60:
                e["why"] = "flat: data blackout"
        self.add((events, book))
        row = self.live()
        self.assertEqual(row["blackout_rows"], 30)
        self.assertTrue(any("Journal gap" in x for x in row["coverage_issues"]))
        self.assertTrue(any("blackout about 30 min" in x for x in row["coverage_issues"]))
        # the two lines every morning before the open and at 09:15 are normal and cost nothing
        events, book = evidence()
        events[0]["why"] = "flat: data blackout"
        self.add((events, book))
        self.assertEqual(self.live()["coverage_issues"], [])

    def test_valid_idle_requires_session_and_explicit_final_save(self):
        self.assertFalse(self.live()["valid"])
        journal = self.add(evidence())
        r = self.live()
        self.assertTrue(r["valid"])
        self.assertEqual((r["end_capital"], r["trades"], r["net_rs"]), (100000, 0, 0))
        journal.write_bytes(b"")
        self.assertFalse(self.live()["valid"])
        self.add(evidence())
        self.save.unlink()
        self.assertFalse(self.live()["valid"])
        self.save.write_text("{", encoding="utf8")
        self.assertFalse(self.live()["valid"])

    def test_depth_runner_cash_and_realised_drawdown_are_separate(self):
        self.add(evidence([(36001,13000), (36101,-6000), (36201,2500)]))
        r = self.live()
        self.assertTrue(r["valid"], r["reasons"])
        self.assertEqual((r["trades"],r["won"],r["lost"],r["net_rs"]), (3,2,1,9500))
        self.assertEqual((r["runners"],r["runner_net_rs"]), (1,13000))
        self.assertEqual((r["touch_notional_rs"],r["touch_legs"],r["full_depth_trades"]), (195000,3,0))
        self.assertEqual((r["max_drawdown_rs"],r["giveback_rs"],r["worst_trade_rs"]), (6000,3500,-6000))
        self.assertEqual((r["sampled_peak_losses"],r["sweep_samples"]), (1,3))

    def test_malformed_unpaired_incomplete_and_misdated_journals(self):
        journal = self.add(evidence(self.one))
        with journal.open("ab") as f:
            f.write(b"{\n")
        self.assertEqual(self.live()["bad_lines"], 1)
        for why in ("no entry", "no sale", "repeat", "missing morning", "missing close", "wrong date", "net", "qty"):
            with self.subTest(why=why):
                ev, book = evidence(self.one)
                sale = next(e for e in ev if e["event"]=="exit")
                if why=="no entry":
                    ev = [e for e in ev if e["event"]!="entry"]
                elif why=="no sale":
                    ev.remove(sale)
                elif why=="repeat":
                    ev.insert(ev.index(sale), sale.copy())
                elif why=="missing morning":
                    ev = ev[30:]
                elif why=="missing close":
                    ev = ev[:-20]
                elif why=="wrong date":
                    ev[0]["t"] -= 86400
                elif why=="net":
                    sale["net_rs"] += 1000
                elif why=="qty":
                    book["trades"][0]["qty"] += 65
                self.add((ev, book))
                r = self.live()
                self.assertFalse(r["valid"], r)
                self.assertIsNone(r["net_rs"])

    def test_bad_save_positions_basis_and_arithmetic(self):
        for change in ({"pending":True}, {"pos":{"key":"x"}}, {"owner":{"key":"x"}},
                       {"capital":0}, {"day":"2026-12-24"}, {"trades":[]}):
            ev, book = evidence(self.one)
            book.update(change)
            self.add((ev,book))
            self.assertFalse(self.live()["valid"])
        for k, v in (("fill_out","ltp"), ("fees_rs",100), ("fees_rs",float("nan")), ("fill_entry",-12)):
            ev, book = evidence(self.one)
            book["trades"][0][k] = v
            next(e for e in ev if e["event"]=="exit")[k] = v
            self.add((ev,book))
            self.assertFalse(self.live()["valid"])

    def test_takeover_may_record_earlier_trigger_after_prior_sale(self):
        ev, book = evidence([(36001,-100), (36021,100)])
        replacement = next(e for e in ev if e["event"]=="entry" and e["t"]==BASE+36021)
        ev.insert(ev.index(replacement), event("owner", 36020))
        self.add((ev,book))
        self.assertTrue(self.live()["valid"])

    def test_intraday_gap_preserves_cash_and_disqualifies_evidence(self):
        ev, book = evidence(self.one)
        ev = [e for e in ev if not BASE+40000 < e["t"] < BASE+41000]
        self.add((ev,book))
        r = audit.analyze(self.root, DAY)
        lead = r["accounts"]["conductor"]
        self.assertTrue(lead["valid"])
        self.assertEqual(lead["net_rs"],13000)
        self.assertTrue(lead["coverage_issues"])
        self.assertTrue(r["coverage_issues"])

    def test_regime_and_non_mover_require_known_held_high(self):
        ev, book = evidence([(36001,-500), (36201,-250), (36301,-300)])
        change = book["trades"][0]
        change.update(best_prem=100, regime="RANGE", t_out=BASE+36061, time_out="10:01:01")
        next(e for e in ev if e["event"] == "exit").update(t=BASE+36061, time="10:01:01")
        ev.sort(key=lambda e:e["t"])
        self.add((ev,book))
        r = audit.analyze(self.root,DAY)
        known, unknown = r["details"]["sources"]
        self.assertEqual((known["regime"],known["non_movers"],known["peak_known"]),("RANGE",1,1))
        self.assertEqual((unknown["regime"],unknown["trades"],unknown["peak_known"]),("Unknown",2,0))
        self.assertTrue(any(c["kind"]=="Reversal" for c in r["cases"]))
        self.assertTrue(all("25400 CALL" in c["title"] for c in r["cases"]))

    def test_displacement_grouping_and_native_gross(self):
        self.add(evidence(self.one))
        self.add(evidence([(36001,3000), (36101,1000)]), "conductor_pp")
        self.add(evidence([(36101,1000), (36202,-500)]), "conductor_pf")
        self.add(evidence([(36003,2000), (36101,-1000)]), "trial_extra")
        self.books["gross"] = dict(day=DAY, trades=[dict(pnl_rs=100, gap=True)])
        self.save.write_text(json.dumps(self.books), encoding="utf8")
        r = audit.analyze(self.root, DAY, participants=["trial_extra"])
        alt = r["accounts"]["conductor_pp"]
        self.assertEqual((alt["matched"],alt["lost_runners"],alt["added"]), (1,1,1))
        self.assertEqual((alt["added_net_rs"],alt["shared_delta_rs"]), (1000,-10000))
        self.assertEqual(r["accounts"]["trial_extra"]["displaced"],1)
        # No trigger timestamps here. Group only identical source/contract/fill times.
        # The duplicated +1000 and single -1000 at 36101 count as two distinct outcomes.
        self.assertEqual(r["details"]["outside_holds"], dict(rows=4, distinct=2, positive=0, negative=1, other=1,
                                                             fill_time_only=2, sources=1, median_pct=-0.38))
        self.assertEqual(r["details"]["leaks"], dict(entry_rs=None, exit_rs=None, charges_rs=50, far_buys=0))
        self.assertEqual(r["details"]["price_bridge"]["net_loss_subset_rs"], 0)
        # what a lost runner cost is the difference on that trade, not the live account's whole trade
        self.assertLessEqual(alt["lost_runner_net_rs"], 13000)
        self.assertEqual(r["details"]["native"]["gross"]["basis"],"gross")
        self.assertIn("Runner", [x["kind"] for x in r["cases"]])
        with self.assertRaises(ValueError):
            audit.analyze(self.root, DAY, participants=["../private"])

    def shadow(self):
        p = self.root / "shadow24" / DAY / "token"
        p.mkdir(parents=True)
        side = dict(net=0, fees=0, trades=0, wins=0, losses=0, open=False, pending=False, touch=0, issue="")
        books = {k:dict(native=side.copy(), variant=side.copy(), forecast_exit_gaps=0, rule=rule)
                 for k, rule in PROFILES.items()}
        c = dict(day=DAY, session="token", status="Closed", comparable=True, issues=[], sent=12,
                 steps=12, consumed=12, gaps=0, torn=0, packet_errors=0, dropped=0, books=books)
        names = list(books)
        t = evidence(self.one)[1]["trades"][0]
        t.update(book=names[0], side="native", capital_before=100000)
        self.books = {k:dict(day=DAY, pos=None, trades=[], capital=100000) for k in names}
        self.books[names[0]].update(trades=[t.copy()],capital=t["capital_after"])
        self.save.write_text(json.dumps(self.books),encoding="utf8")
        jsonl(p/"trades.jsonl", [t])
        books[names[0]]["native"].update(trades=1,wins=1,net=13000,fees=50,touch=1)
        books[names[1]]["forecast_exit_gaps"] = 1
        books[names[2]]["variant"]["open"] = True
        books[names[3]]["variant"]["net"] = 999
        return p/"comparison.json", c

    def test_funded_comparison_conflicts_and_status(self):
        path, c = self.shadow()
        path.write_text(json.dumps(c), encoding="utf8")
        rows = audit.analyze(self.root,DAY)["shadow"]
        self.assertEqual(len(rows),24)
        self.assertEqual((rows[0]["status"],rows[0]["delta_rs"]), ("Worse",-13000))
        self.assertEqual((rows[0]["omitted_rs"],rows[0]["added_rs"],rows[0]["sizing_rs"]), (-13000,0,0))
        self.assertIn("omitted originals", rows[0]["note"])
        self.assertNotIn("Refused trades", rows[0]["note"])
        self.assertEqual(sum(r["status"]=="Excluded" and r["delta_rs"] is None for r in rows),3)
        # Twenty books that made no trade on either side: the rule changed nothing, and they are one observation.
        quiet = [r for r in rows if r["status"]=="No effect"]
        self.assertEqual((len(quiet), sum("same_as" in r for r in quiet)), (20, 19))
        self.assertFalse(any(r["status"]=="Equal" for r in rows))
        self.books[rows[0]["name"]]["trades"][0]["key"] = "another option"
        self.save.write_text(json.dumps(self.books),encoding="utf8")
        self.assertEqual(audit.analyze(self.root,DAY)["shadow"][0]["status"],"Excluded")
        for key,value in (("day","2026-12-24"),("session","other"),("consumed",10),("torn",2),
                          ("comparable",False),("status","Tracking")):
            path.write_text(json.dumps(dict(c,**{key:value})), encoding="utf8")
            self.assertEqual(audit.analyze(self.root,DAY)["shadow"],[])
        path.write_text(json.dumps(c), encoding="utf8")
        path.with_name("trades.jsonl").write_bytes(b"{")
        self.assertEqual(audit.analyze(self.root,DAY)["shadow"],[])
