"""Native method fixtures. No tape, app, clock loop, engine tick or broker."""

from copy import deepcopy
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace as NS
import unittest
from unittest.mock import Mock, patch

import numpy as np
from apex import config as C
from apex.engine import conductor, paper
from apex.table import ROW_DTYPE
from research.audits.doc210 import isolated as I
from research.audits.doc210.rules import PROFILES


DAY, EXP = "2026-12-28", "2026-12-29"
NOW = datetime(2026, 12, 28, 11, tzinfo=C.IST).timestamp()
CALL, PUT = (f"NIFTY|OPT|{EXP}|25000|{rr}" for rr in ("CE", "PE"))
KEYS = {"NIFTY|FUT": 0, CALL: 1, PUT: 2}


def fixture():
    books = {n: paper.Book(n, p, DAY) for n, p in C.VARIANTS.items()}
    with patch.object(C, "PAPER_DIR", ""):
        accounts = {n: conductor.comparison_conductor(DAY, list(books), n, books[n].p)
                    for n in PROFILES if books[n].p.get("conductor")}
    # Method fixture only. No IPC allocation or Engine lifecycle.
    engine = object.__new__(I.IsolatedEngine)
    vars(engine).update(day=DAY, books=books, gates=[], shadow_conductors=accounts,
                        key=KEYS, reg_version=1, fut_id=0, w0=EXP)
    return engine, I._Suite(engine)


def context(t=NOW, side=1):
    quotes = [dict(key=k, id=KEYS[k], strike=25000, week=0, rr=k[-2:], expiry=EXP,
                   ltp=100., bid=99., ask=101., age=0., delta=.62 if k == CALL else -.62)
              for k in (CALL, PUT)]
    return dict(now_s=t, now_dt=datetime.fromtimestamp(t, C.IST), w0=EXP,
                spot=25000.+side, spot_hi=25000., spot_lo=25000., spot_age=.1,
                domino={}, episode=None, advisors={}, fut=25005., fut_mid=25005.,
                regime=dict(state="BREAKOUT", dir=-side), options=quotes,
                by_key={o["key"]: o for o in quotes}, by_id={o["id"]: o for o in quotes},
                fires={"prev": {}, "cur": {}}, blackout={"on": False})


def prepare(e, s, rule, side=1, reject=True):
    ctx = context(side=side)
    ctx["regime"]["dir"] = -side if reject else side
    sign = -1 if rule == "unconfirmed_recovery" else 1
    # Seed only the bounded snapshot store. No books are stepped on these inputs.
    for ago in range(60, -1, -5):
        fields = np.zeros(3, dtype=ROW_DTYPE)
        fields["recv_ns"] = int(NOW - ago) * 10**9
        fields["ltp"][0] = 25000 + (side * sign if ago == 30 and reject else 0)
        fields["bid"][:] = 102 if ago == 60 else 99
        fields["ask"][:] = fields["bid"] + 2
        s.evidence.observe(e, dict(now_s=NOW - ago, entry_snap=fields))
    ctx["entry_snap"] = fields
    return ctx


def make_signal(b, ctx, side=1, signal_id=1):
    if b.p.get("gen"):
        name = b.p["gen"]
        sig = dict(t=NOW, id=signal_id, dir=side, ep="GEN", why="fixture", strike=25000,
                   rr=int(side < 0), expiry=EXP, forecast_id=29)
        src = NS(sig={name: sig}, why={}, fired={}, now=NOW, led=Mock(), edge_of=lambda *a: 1)
        ctx.update(gen2=src, gen3=src, pred=src)
    elif b.p.get("retest_ext"):
        b.ctl["rt"] = dict(d=side, L=25000., t=NOW-30, ext=True, run=8.)


def proposal(key, direction=-1):
    return dict(t=NOW, key=key, time="11:00:00", why="fixture",
                d=1 if key == CALL else -1, weather_trig={"delta": .62},
                signal_trig=dict(regime="BREAKOUT", regime_dir=direction))


class NativeTests(unittest.TestCase):
    def test_registered_separately_and_no_feedback(self):
        e, s = fixture()
        self.assertEqual(set(s.books), set(PROFILES))
        self.assertEqual(len(s.sources), 7)
        self.assertEqual(len(s.accounts), 16)
        self.assertIsInstance(s.accounts["conductor_p4"], conductor.PairConductor)
        for name, b in s.books.items():
            old = e.books[name]
            self.assertIsNot(old, b)
            self.assertEqual(old.p, b.p)
            self.assertIsNot(old.ctl, b.ctl)
            self.assertIsNot(old.trades, b.trades)
            self.assertEqual(b.capital, C.START_CAPITAL)
        for name, a in s.accounts.items():
            self.assertEqual(a.members, e.shadow_conductors[name].members)
            self.assertFalse(a.log_dir)
        self.assertNotIn("conductor", s.books)
        e.books["fade60"].ctl["pending_entry"] = proposal(CALL)
        self.assertEqual(len(s.accounts["conductor_fo"]._fired(e.books, NOW)), 1)
        self.assertEqual(s.evidence.events[-1]["decision"], "unknown")
        e.books["fade60"].ctl.clear()
        s.books["fade60"].ctl["pending_entry"] = proposal(CALL)
        self.assertFalse(s.accounts["conductor_fo"]._fired(e.books, NOW))

    def test_seven_native_paper_paths_both_sides_both_outcomes(self):
        for side, key in ((1, CALL), (-1, PUT)):
            for reject in (True, False):
                e, s = fixture()
                for name in s.sources:
                    with self.subTest(name=name, side=side, reject=reject):
                        b = s.books[name]
                        ctx = prepare(e, s, PROFILES[name], side, reject)
                        make_signal(b, ctx, side)
                        s.entries.step(b, I._private_context(ctx))
                        self.assertEqual(s.evidence.events[-1]["book"], name)
                        self.assertEqual(s.evidence.events[-1]["decision"], "veto" if reject else "allow")
                        self.assertIsNone(b.pos)
                        self.assertFalse(ctx["fires"]["cur"])
                        self.assertFalse(e.books[name].ctl)
                        if reject:
                            self.assertFalse(set(b.ctl) & {"pending_entry", "want", *paper._SETUP_KEYS_ALL})
                            self.assertFalse(b.fired_episodes)
                            continue
                        self.assertEqual(b.ctl["pending_entry"]["key"], key)
                        fill = dict(ctx, now_s=NOW+1, regime={"state": "DIRECTIONAL", "dir": -side})
                        n = len(s.evidence.events)
                        s.entries.step(b, I._private_context(fill))
                        self.assertEqual(len(s.evidence.events), n)
                        self.assertEqual(b.pos["trigger_t"], NOW)
                        self.assertEqual(b.pos["lots"], C.all_in_lots(C.START_CAPITAL, 100.))
                        self.assertEqual(b.pos["key"], key)
                        if ctx.get("pred"):
                            ctx["pred"].led.link.assert_not_called()

    def test_repeated_signal_cannot_slip_in_or_block_next_id(self):
        e, s = fixture()
        b = s.books["n01_ctl_flow"]
        ctx = prepare(e, s, PROFILES[b.name])
        make_signal(b, ctx)
        s.entries.step(b, ctx)
        ctx.update(now_s=NOW+.1, regime={"state": "RANGE", "dir": 1})
        s.entries.step(b, ctx)
        self.assertNotIn("pending_entry", b.ctl)
        self.assertEqual(len(s.evidence.events), 1)
        make_signal(b, ctx, signal_id=2)
        s.entries.step(b, ctx)
        self.assertIn("pending_entry", b.ctl)

    def test_fade60_real_adapter_keeps_once_per_second_and_delayed_fill(self):
        for side, key in ((1, CALL), (-1, PUT)):
            for reject in (True, False):
                e, s = fixture()
                ctx = prepare(e, s, "unconfirmed_recovery", side, reject)
                b = s.books["fade60"]
                # Supply the upstream minute proposal and a minimal council row.
                row = NS(i=0, t_open=NOW, expiry=EXP)
                with patch.object(I.council, "LiveDay", return_value=row), patch.object(
                        I.Fade60, "on_second", return_value=("BUY", 25000, key[-2:])) as upstream:
                    adapter = I._FadeAdapter(DAY, EXP, s.evidence)
                    adapter.step(e, b, ctx)
                    self.assertEqual(s.evidence.events[-1]["decision"], "veto" if reject else "allow")
                    self.assertEqual(bool(b.ctl.get("pending_entry")), not reject)
                    adapter.step(e, b, ctx)
                    if not reject:
                        row.i = 1
                        self.assertTrue(adapter.step(e, b, context(NOW + 1, side)))
                        self.assertEqual(b.pos["ep_type"], "COUNCIL")
                        self.assertEqual(b.pos["key"], key)
                    upstream.assert_called_once()

    def test_fade60_native_refusal_is_not_a_variant_veto(self):
        e, s = fixture()
        ctx = prepare(e, s, "unconfirmed_recovery")
        ctx["by_key"][CALL]["delta"] = .1
        row = NS(i=0, t_open=NOW, expiry=EXP)
        with patch.object(I.council, "LiveDay", return_value=row), patch.object(
                I.Fade60, "on_second", return_value=("BUY", 25000, "CE")):
            I._FadeAdapter(DAY, EXP, s.evidence).step(e, s.books["fade60"], ctx)
        self.assertEqual(s.evidence.events, [])
        self.assertNotIn("pending_entry", s.books["fade60"].ctl)

    def test_all_16_account_filters_are_local_and_use_the_trigger(self):
        for side, key in ((1, CALL), (-1, PUT)):
            for reject in (True, False):
                e, s = fixture()
                for name, account in s.accounts.items():
                    with self.subTest(name=name, side=side, reject=reject):
                        prepare(e, s, PROFILES[name], side, reject)
                        member = account.members[0]
                        src = e.books[member["book"]]
                        pe = proposal(key, -side if reject else side)
                        src.ctl["pending_entry"] = pe
                        before = deepcopy(pe)
                        self.assertEqual(account._fired(e.books, NOW), [] if reject else [(member, pe)])
                        self.assertEqual(s.evidence.events[-1]["decision"], "veto" if reject else "allow")
                        self.assertEqual(e.shadow_conductors[name]._fired(e.books, NOW), [(member, pe)])
                        self.assertEqual(pe, before)
                        self.assertFalse(account._fired(e.books, NOW + .1))
                        src.ctl.clear()

    def test_veto_preserves_other_candidate_and_native_ownership(self):
        e, s = fixture()
        name = "conductor_p4"
        account, b = s.accounts[name], s.books[name]
        ctx = prepare(e, s, PROFILES[name])
        first, second = [e.books[m["book"]] for m in account.members[:2]]
        first.ctl["pending_entry"] = proposal(CALL)
        second.ctl["pending_entry"] = proposal(PUT)
        with patch.object(I.conductor.rules, "register_rules", return_value={}):
            result = account.step(b, e.books, ctx)
            self.assertEqual(result[0], "owner")
            self.assertEqual(b.ctl["owner"]["book"], second.name)
            self.assertFalse(e.books[name].ctl)
            self.assertEqual([r["decision"] for r in s.evidence.events], ["veto", "allow"])
            second.ctl.clear()
            second.pos = dict(key=PUT, rr="PE", t_in=NOW+1, trigger_t=NOW, entry=100.,
                              strike=25000, expiry=EXP, time_in="11:00:01", qty=65)
            self.assertEqual(account.step(b, e.books, context(NOW+1))[0], "entry")
            self.assertEqual(b.pos["src"], second.name)
            self.assertTrue(b.pos["true_fill"])
            self.assertLessEqual(b.pos["qty"] * b.pos["fill_entry"] + b.pos["buy_fee"], C.START_CAPITAL)
            self.assertGreater((b.pos["qty"] + C.LOT_SIZE) * b.pos["fill_entry"], C.START_CAPITAL)
            self.assertEqual(second.pos["qty"], 65)
            self.assertEqual(len(s.evidence.events), 2)
            second.pos = None
            second.trades.append(dict(key=PUT, t_in=NOW+1, exit=104., reason="native exit",
                                      t_out=NOW+3, time_out="11:00:03"))
            sale = context(NOW+3)
            sale["by_key"][PUT].update(bid=103., ask=105., ltp=104.)
            self.assertEqual(account.step(b, e.books, sale)[0], "exit")
            trade = s.report(e.books)["books"][name]["variant"]["trades"][0]
            self.assertEqual(trade["reason"], "native exit")
            self.assertGreater(trade["fees_rs"], 0)
            self.assertEqual(b.capital, round(C.START_CAPITAL + trade["net_rs"], 2))
            self.assertFalse(e.books[name].trades)

    def test_single_native_dispatch_keeps_controls_and_context_separate(self):
        e, s = fixture()
        ctx = prepare(e, s, "failed_thrust")
        # Remove the current observation, provided by the isolated dispatch below.
        s.evidence.frames.popitem()
        s.evidence.latest -= 5_000_000_000
        e.variants = s
        e._variant_fault = None
        ctx["_wx"] = NS(fire_log=[])
        ctx["_step_cache"] = {"counts": [2, 3]}
        before = deepcopy({n: b.to_json() for n, b in e.books.items()})
        row = NS(i=0, t_open=NOW, expiry=EXP)
        with patch.object(I.Engine, "run_books") as baseline, patch.object(
                I.council, "LiveDay", return_value=row), patch.object(I.Fade60, "on_second", return_value=None):
            I.IsolatedEngine.run_books(e, ctx)
        baseline.assert_called_once_with(ctx)
        report = I.IsolatedEngine.comparison(e)
        self.assertEqual(report["steps"], 1)
        self.assertEqual(len(report["books"]), 24)
        self.assertEqual(report["proposals"][0]["book"], "spot_dc12_t12_first")
        self.assertEqual(report["proposals"][0]["decision"], "veto")
        self.assertEqual(before, {n: b.to_json() for n,b in e.books.items()})
        self.assertEqual(ctx["_wx"].fire_log, [])
        self.assertEqual(ctx["_step_cache"]["counts"], [2, 3])

    def test_risk_only_step_when_only_private_book_was_waiting(self):
        e, s = fixture()
        e.variants = s
        e._variant_fault = None
        ctx = context()
        e.guard = NS(on=True, view=lambda now: dict(on=True))
        e.now_dt = ctx["now_dt"]
        e.option_rows = lambda snap: ctx["options"]
        e._kill_on = lambda: False
        b = s.books["fade60"]
        b.ctl["pending_entry"] = dict(proposal(CALL), t=NOW-1, ctl={})
        row = NS(i=0, t_open=NOW, expiry=EXP)
        with patch.object(I.Engine, "_risk_step", return_value=False), patch.object(
                I.council, "LiveDay", return_value=row):
            I.IsolatedEngine._risk_step(e, NOW, None)
        self.assertNotIn("pending_entry", b.ctl)
        self.assertFalse(b.pos)
        self.assertFalse(s.evidence.events)
        self.assertEqual(s.steps, 1)

    def test_bad_or_contaminated_run_fails_closed(self):
        e, s = fixture()
        e.books["p02_clock"].trades.append({})
        with self.assertRaises(RuntimeError):
            I._Suite(e)
        e.books["p02_clock"].trades.clear()
        e.books["apex_edge"].fired_episodes.add(1)
        with self.assertRaises(RuntimeError):
            I._Suite(e)
        e._variant_fault = ValueError("data")
        e.variants = s
        with self.assertRaises(RuntimeError):
            I.IsolatedEngine.comparison(e)
        with self.assertRaises(RuntimeError):
            I.IsolatedEngine(None, None, "live")
        with TemporaryDirectory() as td:
            root = Path(td) / "doc210" / "unit"
            with patch.multiple(C, DATA_DIR=root, LEARN_DIR=root/"learning", LOG_DIR=root/"logs",
                                RESEARCH_DIR=root/"r", PAPER_DIR=root/"p", REPLAY_FAST=True,
                                PORT=18781, INSTRUMENTS_JSON=root/"i.json"):
                self.assertNotEqual(I.preflight("sim"), I.preflight("sim"))
                with self.assertRaises(RuntimeError):
                    I.IsolatedEngine(NS(shm=NS(name="apex_table_v1")), None, "sim")
                for k, v in (("REPLAY_FAST", False), ("PORT", 8780), ("PAPER_ONLY", False),
                             ("FILL_NEXT_PRINT", False), ("RESEARCH_DIR", Path(td))):
                    with patch.object(C, k, v), self.assertRaises(RuntimeError):
                        I.preflight("sim")


if __name__ == "__main__":
    unittest.main()
