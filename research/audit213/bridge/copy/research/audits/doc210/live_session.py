"""Compute private variants from the live engine's own completed decisions."""

from collections import Counter
from datetime import datetime
from types import SimpleNamespace
import time

import numpy as np

from apex import config
from apex.engine import conductor, paper
from apex.engine.gen2 import Gen2
from apex.engine.pred import Pred
from apex.engine_main import Engine
from apex.table import ROW_DTYPE
from .isolated import _Suite
from .live_bridge import PRED
from .live_evidence import LiveEvidence
from .net import NetLedger
from .rules import PROFILES


class _NoFilter:
    """Independent native-rule control. A mismatch invalidates that comparison."""
    def observe(self, engine, ctx):
        pass

    def veto(self, *args):
        return False


class _ObservedPred(Pred):
    """Use the original forecast math on transmitted edges only, without training."""

    def __init__(self):
        self.led, self.fired, self.why, self.miss = None, {}, {}, {}
        self.variant_only = ()
        self._exit_book = None
        # _private_context shallow-copies the model. Share the counters with
        # that copy, never the transient choice of which book is checking.
        self.exit_gaps = Counter()
        self._last_gap = {}

    def void(self, name, gx, d):
        self._exit_book = name
        try:
            return super().void(name, gx, d)
        finally:
            self._exit_book = None

    def edge_of(self, strike, rr, calibrated=False):
        edge = super().edge_of(strike, rr, calibrated)
        name = self._exit_book
        if edge is None and name in self.variant_only:
            # Several engine cycles can use one forecast update. Count only
            # an actual exit lookup, once per missing contract and forecast.
            mark = (self.now, strike, rr)
            if self._last_gap.get(name) != mark:
                self._last_gap[name] = mark
                self.exit_gaps[name] += 1
        return edge


def _action(book):
    p, trades = book.pos, book.trades
    waiting = book.ctl.get("owner") or book.ctl.get("pending_entry")
    return (len(trades), waiting and (waiting.get("book"), waiting.get("t"), waiting.get("key")),
            p and (p.get("src"), p["key"], p["t_in"], p["qty"], p["entry"],
                   p.get("fill_entry"), p.get("buy_fee"), p.get("fill_in")),
            bool(p and p.get("pending")), bool(book.ctl.get("takeover_wait")))


def _same_close(a, b):
    return all(a.get(k) == b.get(k) for k in
               ("key", "src", "t_in", "t_out", "qty", "entry", "exit", "reason", "net_rs", "fees_rs",
                "fill_entry", "fill_exit", "fill_in", "fill_out", "buy_fee", "capital_after"))


def _remember(obj, signals):
    obj.sig = signals
    for name, signal in signals.items():
        if signal:
            obj.fired[name, signal["id"]] = signal
    if len(obj.fired) > 4000:
        for k in sorted(obj.fired, key=lambda k: k[1])[:2000]:
            del obj.fired[k]


class Comparison:
    _session_open_epoch = Engine._session_open_epoch

    def __init__(self, first):
        meta = first["initial"]
        self.day = first["day"]
        if not config.PAPER_ONLY or not config.FILL_NEXT_PRINT:
            raise RuntimeError("Requires original next-print paper mode")
        self.books = {n: paper.Book(n, config.VARIANTS.get(n, {}), self.day) for n in meta["order"]}
        self.gates = meta["gates"]
        self.shadow_conductors = {}
        for name, members in meta["pools"].items():
            policy = self.books[name].p["shadow_policy"]
            cls = conductor.PairConductor if policy in conductor.PAIR_POLICIES else conductor.AdaptiveConductor
            instance = cls(self.day, list(self.books), policy, name, log_dir="")
            if [m["book"] for m in instance.members] != members:
                raise ValueError(f"Different pool for {name}")
            self.shadow_conductors[name] = instance
        self.control = _Suite(self, evidence=_NoFilter())
        self.variants = _Suite(self, evidence=LiveEvidence())
        self.money = {n: (NetLedger(self.day), NetLedger(self.day)) for n in PROFILES}
        self.counts = {n: Counter() for n in PROFILES}
        self.problems, self.mismatch = [], {}
        self.torn = self.dropped = self.packet_errors = 0
        self.outages = self.long_steps = 0
        self.input_warning = ""
        self.coverage = []
        self.gen = Gen2()
        self.pred = _ObservedPred()
        self.greek = {}
        self.m = SimpleNamespace()
        self.seq = 0
        self.last_close = {}
        self.max_lag_ms = 0.

    def warn(self, msg):
        if msg not in self.problems:
            self.problems.append(msg)

    def update(self, seq, row, raw):
        if seq != self.seq + 1 or self.day != row["day"]:
            raise ValueError("Interrupted comparison stream")
        if row.get("restored"):
            self.warn("Started with earlier positions or trades. Full-day results are incomplete.")
        ctx = row["ctx"]
        t = ctx["now_s"]
        self.now_dt = datetime.fromtimestamp(t, config.IST)
        if self.now_dt.date().isoformat() != self.day:
            raise ValueError("Different session date")
        if seq == 1:
            self.start = self.now_dt.strftime("%H:%M:%S")
            if config.hm(self.now_dt)*60 + self.now_dt.second > config.mins(config.MARKET_OPEN)*60 + 1:
                self.coverage.append("Late start. Compare the observed period only.")
        if self.variants.last and t < self.variants.last:
            raise ValueError("Clock moved backwards")
        self.lag_ms = round(max(0., (time.time() - t) * 1000), 1)
        self.max_lag_ms = max(self.max_lag_ms, self.lag_ms)
        if "registry" in row:
            reg = row["registry"]
            self.key, self.fut_id, self.spot_id = reg["keys"], reg["fid"], reg["spot"]
            self.w0, self.reg_version = reg["w0"], row["version"]
            self.opts = reg["opts"]
            self.domino = SimpleNamespace(eq_ids=np.asarray(reg["eq"], int), eq_w=np.asarray(reg["weights"]))
        if self.reg_version != row["version"]:
            raise ValueError("Missing instrument registration")
        if "greek" in row:
            self.greek = {int(i): v for i, v in row["greek"].items()}
        self.fwd, self._fwd_t, self._fwd_guess = row["fwd"], row["fwd_time"], row["guess"]
        self.m.snap = snap = np.frombuffer(raw, dtype=ROW_DTYPE)
        if len(snap) != config.MAX_ROWS:
            raise ValueError("Incomplete market frame")
        ctx.update(now_dt=self.now_dt, entry_snap=snap, advisors={}, pred=None, gen2=None)
        # Same raw rows, Greeks and exact clock as the original option_rows call.
        self.t = SimpleNamespace(now_ns=lambda: row["quote_ns"])
        ctx["options"] = Engine.option_rows(self, snap)
        if ctx.get("risk_only"):
            ctx.update(w0=self.w0, fut_mid=None, fut=None, spot=None, episode=None)
        ctx["by_key"] = {o["key"]: o for o in ctx["options"]}
        ctx["by_id"] = {o["id"]: o for o in ctx["options"]}
        if "gen" in row:
            _remember(self.gen, row["gen"])
            ctx["gen2"] = self.gen
        variant_only = ()
        if "pred" in row:
            sig, self.pred.now, self.pred.line_out, edges = row["pred"]
            self.pred.cur = {(k, r): dict(edge=e, edge_cal=c) for k, r, e, c in edges}
            _remember(self.pred, sig)
            ctx["pred"] = self.pred
            # Forecast selection precedes native book decisions. Compare the
            # contracts held before this frame, even on a native close.
            variant_only = tuple(n for n in PRED if self.variants.books[n].pos
                                 and self.variants.books[n].pos["key"] != (self.books[n].pos or {}).get("key"))
        for name, (ctl, pos, closed, capital) in row["updates"].items():
            b = self.books[name]
            b.ctl, b.pos, b.capital = ctl, pos, capital
            b.trades.extend(closed)
        self.dropped = max(self.dropped, row["dropped"])
        self.packet_errors = max(self.packet_errors, row["errors"])
        self.torn += int(row["torn"])
        # Feed warmup is expected before the session. Record any actual loss of
        # continuity separately from ordinary native policy refusals.
        during = config.mins(config.MARKET_OPEN) <= config.hm(self.now_dt) < config.mins(config.MARKET_CLOSE)
        guard = ctx.get("blackout") or {}
        self.outages = max(self.outages, guard.get("outages_today", 0))
        # Guard.outages_today only counts outages that have ENDED. A running
        # worker is independent of whether the native feed is ready for buys.
        if not during:
            self.input_warning = "Outside market hours. Market coverage is unverified."
        elif guard.get("on"):
            self.input_warning = "Market data guard active. " + (guard.get("why") or "Waiting for usable quotes.")
        elif ctx.get("risk_only"):
            self.input_warning = "Risk-only cycle. No usable index or futures price."
        else:
            self.input_warning = ""
        if during and (ctx.get("step_gap") or 0) > 1.0:
            self.long_steps += 1

        # The reference and filtered strategies share market rows only.
        self.pred.variant_only = ()
        self.control.step(self, ctx)
        adapter = self.control.fade
        self.pred.variant_only = variant_only
        self.variants.step(self, ctx, market_day=adapter.D if adapter else None)
        for n, (original, variant) in self.money.items():
            b, c = self.books[n], self.control.books[n]
            if n not in self.mismatch:
                changed = len(b.trades) != self.last_close.get(n, 0)
                if (_action(b) != _action(c) or b.capital != c.capital or
                        (changed and not _same_close(b.trades[-1], c.trades[-1]))):
                    self.mismatch[n] = f"Unfiltered control differed from original at {self.now_dt:%H:%M:%S}"
                self.last_close[n] = len(b.trades)
            original.update(b, ctx)
            variant.update(self.variants.books[n], ctx)
        events = self.variants.evidence.events
        for event in events:
            self.counts[event["book"]][event["decision"]] += 1
        self.variants.evidence.events = []
        self.seq = seq
        return events

    def finish(self):
        if config.hm(self.now_dt) < config.mins(config.flatten_at(self.now_dt)):
            self.coverage.append("Stopped before the usual flatten time. Partial session only.")
            return "Stopped"
        if any(b.pos or b.ctl.get("pending_entry") or b.ctl.get("owner") or b.ctl.get("takeover_wait")
               for n in PROFILES for b in (self.books[n], self.variants.books[n])):
            self.coverage.append("Some books still have holdings or pending orders at shutdown.")
            return "Stopped"
        return "Closed"

    def report(self, status, health):
        books = {}
        for name, (a, b) in self.money.items():
            native, variant = a.summary(), b.summary()
            if status in ("Stopped", "Closed"):
                for side in (native, variant):
                    if (side["open"] or side["pending"]) and not side["issue"]:
                        side["issue"] = "Unfinished at shutdown. Booked amount only."
            if name in self.mismatch:
                variant.update(net=None, issue=self.mismatch[name])
            gaps = self.pred.exit_gaps[name]
            if gaps:
                warning = (f"Missing exit forecast for a shadow-only contract on {gaps} "
                           f"forecast update{'s' if gaps != 1 else ''}. Net difference hidden.")
                variant["issue"] = " ".join(filter(None, (variant["issue"], warning)))
            books[name] = dict(rule=PROFILES[name], native=native, variant=variant,
                               forecast_exit_gaps=gaps,
                               veto=self.counts[name]["veto"], unknown=self.counts[name]["unknown"])
        issues = list(self.problems)
        gaps = max(0, health.get("sent", self.seq) - self.seq) if status == "Interrupted" else 0
        if gaps:
            issues.append(f"{gaps} unprocessed engine frame(s).")
        if status == "Tracking" and self.lag_ms > 3000:
            issues.append("The comparison is more than three seconds behind the engine.")
        coverage = list(self.coverage)
        if self.outages or self.long_steps or self.dropped or self.torn or self.packet_errors:
            coverage.append(f"Shared input diagnostics · {self.outages} feed outages · {self.long_steps} "
                            f"steps over 1 s · {self.dropped} recorder drops · {self.packet_errors} "
                            f"packet errors · {self.torn} unstable rows. Check coverage before drawing conclusions.")
        return dict(day=self.day, start=self.start, asof=self.now_dt.strftime("%H:%M:%S"), written_at=time.time(),
                    status=status, steps=self.seq, lag_ms=self.lag_ms, max_lag_ms=self.max_lag_ms,
                    comparable=not issues and status != "Interrupted", issues=issues, gaps=gaps, books=books,
                    input_warning=self.input_warning, coverage=coverage,
                    outages=self.outages, long_steps=self.long_steps,
                    dropped=self.dropped, packet_errors=self.packet_errors, torn=self.torn,
                    first=self.variants.first, last=self.variants.last, **health)
