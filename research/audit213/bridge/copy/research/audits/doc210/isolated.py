"""Native paper-book variants, deliberately outside the application registry.

IsolatedEngine is the offline entry point. The separate live worker uses
_Suite without starting an engine. No apex class or configuration is patched.
"""

from copy import copy
from pathlib import Path
from uuid import uuid4

from apex import config
from apex.engine import conductor, council, paper
from apex.engine.council.fade60 import Strategy as Fade60
from apex.engine_main import Engine

from .observations import Evidence
from .rules import PROFILES


def _sandbox(mode):
    data = Path(config.DATA_DIR).resolve()
    shared = (Path(config.ROOT) / "data").resolve()
    if mode not in ("sim", "replay") or not config.PAPER_ONLY:
        raise RuntimeError("Doc 210 requires an offline paper engine")
    if (data.parent.name != "doc210" or data.is_relative_to(shared)
            or any(not Path(p).resolve().is_relative_to(data)
                   for p in (config.RESEARCH_DIR, config.LEARN_DIR, config.PAPER_DIR,
                             config.LOG_DIR, config.INSTRUMENTS_JSON))):
        raise RuntimeError("Use private APEX_DATA under doc210 and APEX_RESEARCH inside that run")
    if not config.FILL_NEXT_PRINT or not config.REPLAY_FAST or config.PORT == 8780:
        raise RuntimeError("Require next-print entries, APEX_FAST=1 and a private APEX_PORT")


def preflight(mode):
    """Validate before allocating any resources, then supply unique IPC names."""
    _sandbox(mode)
    prefix = "doc210_" + uuid4().hex
    return prefix + "_table", prefix + "_state"


def _private_context(ctx):
    # The forecast and weather ledgers record side effects even on shadow fills.
    # Never issue fill links or add votes, fires or per-step cache entries to the
    # baseline. The market/forecast observations themselves are shared inputs.
    out = dict(ctx, _step_cache={"counts": [0, 0]}, _wx=None)
    out["fires"] = {k: dict(v) for k, v in (ctx.get("fires") or {}).items()}
    pred = ctx.get("pred")
    if pred is not None:
        out["pred"] = copy(pred)
        out["pred"].led = None
    return out


class _PaperEntries:
    """Use the real trigger, contract choice and next-print path for seven books."""

    champion = None

    def __init__(self, evidence, gates):
        self.evidence = evidence
        self.gates = list(gates)
        self.vetoed_signal = {}

    def _entry_choice(self, b, ctx, gates):
        result = Engine._entry_choice(self, b, ctx, gates)
        fire, opt, why, _ = result
        if not fire or not opt:
            return result
        fid = b.ctl.get("fire_id")
        generated = b.p.get("gen") and fid is not None
        # One generated id can be offered repeatedly for 1.5 seconds. A veto
        # consumes that id only, without creating a position or a cooldown.
        repeated = generated and self.vetoed_signal.get(b.name) == fid
        rg = ctx.get("regime") or {}
        if repeated or self.evidence.veto(
                b.name, b.name, ctx["now_s"], opt.get("key"), opt.get("rr"),
                dict(regime=rg.get("state"), regime_dir=rg.get("dir")), fid):
            if generated:
                self.vetoed_signal[b.name] = fid
            for k in (*paper._SETUP_KEYS_ALL, "want"):
                b.ctl.pop(k, None)
            return True, None, why, PROFILES[b.name]
        return result

    def step(self, b, ctx):
        paper.check_exit(b, ctx)
        Engine._entry(self, b.name, b, ctx)


class _FadeAdapter(council.Adapter):
    def __init__(self, day, expiry, evidence, market_day=None):
        # Adapter's default constructor shares LiveDay through a module cache.
        # Risk-only ticks may lack a baseline council row. Never write that cache.
        self.D = market_day if market_day is not None else council.LiveDay(day, expiry)
        self.day, self.last_i = day, -1
        self.strat = Fade60()
        self.evidence = evidence

    def step(self, eng, book, ctx):
        # Only a brand new request passed the native quote, delta, blackout
        # and kill checks. Next-print mode guarantees it cannot yet be filled.
        previous = book.ctl.get("pending_entry")
        changed = super().step(eng, book, ctx)
        pe = book.ctl.get("pending_entry")
        if pe and pe is not previous and pe["t"] == ctx["now_s"]:
            if self.evidence.veto("fade60", "fade60", pe["t"], pe["key"],
                                  ctx["by_key"][pe["key"]]["rr"]):
                del book.ctl["pending_entry"]
        return changed


class _Filtered:
    """Narrow just this account's new proposals, before any ownership change."""

    def _fired(self, books, now):
        accepted = []
        for member, pe in super()._fired(books, now):
            source = member["book"]
            key = pe.get("key")
            right = key.rsplit("|", 1)[-1] if isinstance(key, str) else None
            d = pe.get("d")
            if d is not None and d != {"CE": 1, "PE": -1}.get(right):
                right = None
            if not self.evidence.veto(self.name, source, now, key, right, pe.get("signal_trig")):
                accepted.append((member, pe))
        return accepted


class _Account(_Filtered, conductor.AdaptiveConductor):
    pass


class _Pair(_Filtered, conductor.PairConductor):
    pass


def _ledger(book):
    fields = ("src", "key", "rr", "trigger_t", "t_in", "t_out", "entry", "exit", "qty",
              "fill_entry", "fill_exit", "fill_in", "fill_out", "pnl_rs", "net_rs", "reason",
              "fees_rs", "adjustment", "unpriced", "stale_exit", "late_source_exit",
              "fill_in_why", "fill_out_why", "gap")
    return dict(capital=book.capital, holding=(book.pos or {}).get("key"),
                basis="account" if book.p.get("conductor") else "source_gross",
                pending=(book.ctl.get("owner") or book.ctl.get("pending_entry") or {}).get("key"),
                trades=[{k: t[k] for k in fields if k in t} for t in book.trades])


class _Suite:
    """All accounts observe the unmodified sources, including the original fade60."""

    def __init__(self, engine, *, evidence=None):
        self.day = engine.day
        self.steps = 0
        self.first = self.last = None
        self.evidence = Evidence() if evidence is None else evidence
        self.books, self.accounts = {}, {}
        self.entries = _PaperEntries(self.evidence, engine.gates)
        self.fade = None
        self.sources = []
        for name, native in engine.books.items():
            if (native.day != self.day or native.trades or native.pos or native.ctl
                    or native.fired_episodes or getattr(native, "last_exit_s", None) is not None
                    or native.capital != config.START_CAPITAL):
                raise RuntimeError(f"Expected a fresh baseline for {name}")
        for name in PROFILES:
            native = engine.books[name]
            p = native.p
            self.books[name] = paper.Book(name, p, self.day)
            if p.get("conductor"):
                policy = p["shadow_policy"]
                cls = _Pair if policy in conductor.PAIR_POLICIES else _Account
                account = cls(self.day, list(engine.books), policy, name, log_dir="")
                original = engine.shadow_conductors[name]
                if (original.policy != policy or account.members != original.members
                        or account.guards != original.guards or not account.members):
                    raise RuntimeError(f"Check the native pool for {name} on {self.day}")
                account.evidence = self.evidence
                self.accounts[name] = account
            elif p.get("council"):
                if name != "fade60" or p["council"] != name:
                    raise RuntimeError(f"Unexpected council strategy for {name}")
            else:
                self.sources.append(name)
        if len(self.accounts) != 16 or len(self.sources) != 7:
            raise RuntimeError("Doc 209 book families have changed")

    def step(self, engine, ctx, *, market_day=None):
        if engine.day != self.day:
            raise RuntimeError("One fresh session per Doc 210 process")
        self.evidence.observe(engine, ctx)
        private = _private_context(ctx)
        risk = bool(ctx.get("risk_only"))
        if risk and not (ctx.get("blackout") or {}).get("on"):
            # Native _risk_step returns immediately before the guard trips.
            # The evidence still needs to forget the previous market.
            self._record_step(ctx)
            return
        if not risk:
            for name in self.sources:
                self.entries.step(self.books[name], private)
        fade = self.books["fade60"]
        if not risk or fade.pos or fade.ctl.get("pending_entry"):
            if self.fade is None or self.fade.D.expiry != ctx["w0"]:
                self.fade = _FadeAdapter(self.day, ctx["w0"], self.evidence, market_day)
            self.fade.step(engine, fade, private)
        for name, account in self.accounts.items():
            b = self.books[name]
            if not risk or b.pos or b.ctl.get("owner") or b.ctl.get("takeover_wait"):
                account.step(b, engine.books, private)
        self._record_step(ctx)

    def _record_step(self, ctx):
        self.steps += 1
        self.last = ctx["now_s"]
        if self.first is None:
            self.first = self.last

    def report(self, originals):
        return dict(day=self.day, kind="snapshot", steps=self.steps, first=self.first, last=self.last,
                    proposals=[dict(evt) for evt in self.evidence.events],
                    books={n: dict(rule=PROFILES[n], native=_ledger(originals[n]), variant=_ledger(b))
                           for n, b in self.books.items()})


class IsolatedEngine(Engine):
    """Opt-in engine type for an offline harness. Owns no feed, timers or jobs."""

    def __init__(self, table, blob, mode):
        _sandbox(mode)
        name = table.shm.name
        if (not name.startswith("doc210_") or not name.endswith("_table")
                or blob.shm.name != name.removesuffix("_table") + "_state"):
            raise RuntimeError("Private Doc 210 table and state names required")
        super().__init__(table, blob, mode)
        self.variants = None
        self._variant_fault = None

    def _start_day(self, day):
        if self.variants is not None or (Path(config.PAPER_DIR) / f"{day}.json").exists():
            raise RuntimeError("Only a fresh single session is supported")
        super()._start_day(day)
        self.variants = _Suite(self)

    def _fault(self, name):
        if self._variant_fault is None:
            self._variant_fault = RuntimeError(f"Baseline fault in {name}")
        return super()._fault(name)

    def tick_nopublish(self):
        ok = super().tick_nopublish()
        if not ok and self._variant_fault is None:
            self._variant_fault = RuntimeError("Failed engine step")
        return ok

    def run_books(self, ctx):
        super().run_books(ctx)
        self._observe_variants(ctx)

    def _observe_variants(self, ctx):
        try:
            self.variants.step(self, ctx)
        except Exception as exc:
            # Engine.tick_nopublish and the native risk wrapper can catch faults.
            # Refuse a comparison even if the host continues after a failed step.
            self._variant_fault = exc
            raise

    def _risk_step(self, now_s, snap):
        changed = super()._risk_step(now_s, snap)
        if self.guard.on:
            # Native risk processing can return early if only a variant is open.
            opts = self.option_rows(snap)
            ctx = dict(now_s=now_s, now_dt=self.now_dt, fut=None, fut_mid=None, spot=None,
                       w0=self.w0, options=opts, by_key={o["key"]: o for o in opts},
                       by_id={o["id"]: o for o in opts}, blackout=self.guard.view(now_s),
                       kill=self._kill_on(), fut_age=None, episode=None, advisors={},
                       risk_only=True, entry_snap=snap)
            self._observe_variants(ctx)
        return changed

    def comparison(self):
        if (self.variants is None or self._variant_fault or not self.variants.steps
                or self.day != self.variants.day):
            raise RuntimeError("Missing or incomplete shadow session") from self._variant_fault
        return self.variants.report(self.books)
