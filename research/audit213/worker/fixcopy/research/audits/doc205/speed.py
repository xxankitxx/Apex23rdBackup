"""Headless research adapter for a dedicated, disposable full-day replay process.

Install after setting the dated overrides, before creating the engine. This does
not remove any source or account: Summit reads a 115-book crowd, and even books
outside that crowd contribute held contracts to the adaptive forecast. The feed
parser, step clock, signal, forecast, accounting, final save and day-end paths
remain native. Only presentation, restart snapshots and duplicate calculations
are avoided. Wall-clock metrics in the diagnostic photos will naturally differ.
"""
from bisect import bisect_left
from operator import itemgetter
from pathlib import Path
import os


_TIME = itemgetter(0)


def _check_worker(c):
    path = os.environ.get("APEX_DATA")
    if (not path or not c.PAPER_ONLY or not c.REPLAY_FAST
            or os.environ.get("APEX_FAST") != "1"
            or os.environ.get("APEX_LAUNCH_MODE") == "live"
            or Path(path).resolve() != Path(c.DATA_DIR).resolve()
            or Path(path).resolve() == (Path(c.ROOT) / "data").resolve()):
        raise RuntimeError("speed.install requires a private APEX_DATA and paper FAST replay")


def _forward_view(engine, now, seconds):
    """Same membership as the [lower, upper) scan in Engine._fwd_view.

    Engine._feed_fwd appends in increasing time, including the buffered first
    seconds, and only expires from the left or clears. The native _range_bounds
    cache validates deque identity, length, endpoints, indices, and is reset
    after each one-second history update. The quote and its age are never cached.
    """
    if engine._basis_med is None or not engine._fwd_fresh(now):
        return {"spot": None, "spot_hi": None, "spot_lo": None, "spot_age": None, "pb": {"ok": False}}
    h = engine.fspot_hist
    high = low = None
    if h and h[-1][0] - h[0][0] >= seconds - 5:
        start = bisect_left(h, now - seconds, key=_TIME)
        end = bisect_left(h, now - 0.5, key=_TIME)
        if end - start >= 0.8 * seconds:
            high, low = engine._range_bounds("forward205", h, start, end)
    return {"spot": float(engine.fwd) - engine._basis_med, "spot_hi": high, "spot_lo": low,
            "spot_age": now - engine._fwd_t, "pb": engine._pb_view_f}


def _hero_cache(native):
    def heroes(self):
        # load_registry changes version and replaces the key map. Never re-use
        # coordinates from another version, ATM, or weekly expiry.
        atm = getattr(self, "atm", None)
        if atm is None:
            return []
        key = (self.reg_version, id(self.key), self.w0, atm)
        saved = getattr(self, "_hero205", None)
        if saved is None or key != saved[0]:
            saved = self._hero205 = (key, native(self))
        return saved[1].copy()
    return heroes


def install():
    """For the one-process replay worker only. Returns the active adapter manifest."""
    from apex import config as c
    _check_worker(c)
    from apex import engine_main as em
    from apex.engine import paper

    cls = em.Engine
    if getattr(cls, "_offline205", None):
        return cls._offline205
    init = cls.__init__

    def replay_init(self, table, blob, mode):
        _check_worker(c)
        if mode != "replay":
            raise RuntimeError("headless adapter only supports a dedicated replay process")
        init(self, table, blob, mode)

    cls.__init__ = replay_init
    # replay_fast.run performs paper.save_books(full=True) at stop, and
    # Engine.end_day does another full save. Only the restart file churn inside
    # run_books/_risk_step is omitted. No folder may be reused after a failure.
    paper.save_books_async = lambda books, day: True
    cls._exit_signature = lambda self: ()
    # Pressure signatures affect only restart snapshot timing, not policy state.
    cls._live_pressure_state = lambda self: ()
    cls.publish = lambda self: None
    # Board, Voice and Commentary are outputs. Keep signals, adviser computation,
    # weather photos, the full trigger ledger and all nine original accounts.
    em.ideas_mod.Board = lambda *a, **k: None
    em.Voice = lambda *a, **k: None
    em.Commentary = lambda *a, **k: None
    cls._fwd_view = lambda self, now_s: _forward_view(self, now_s, c.SPOT_DC_S)
    cls.heroes = _hero_cache(cls.heroes)
    cls._offline205 = dict(full_sources=True, step=c.REPLAY_STEP_S, intermediate_saves=False,
                           final_native_save=True, dashboard=False, forward_range="native indexed bounds",
                           heroes="per registry ATM expiry", decisions=True)
    return cls._offline205
