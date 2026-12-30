"""
ENGINE process — everything that thinks, isolated from the tick path.

Every 100 ms of system time (wall clock live; virtual clock in sim/replay):
  sample the shared table -> buyers/sellers flow -> Greeks (4 Hz) -> pressure
  zones (on new chain) -> domino/basket + episode -> force detector ->
  advisors -> every variant's paper book (exits, then entries)
Every 500 ms: publish the full state for the dashboard, plus immediate lead updates.
At the close (or a date change): save books, write the trades CSV, record the
day for learning, run the learning loop, start the new day with its decisions.
"""
import bisect
import gc
import json
import math
import os

import sys
import threading
import time
import traceback
from collections import deque
from datetime import datetime
from itertools import islice
from operator import itemgetter

import numpy as np

from . import fsutil
from . import audio, config, greeks, host_perf
from .engine import learning, paper
from .engine.extras import BankLead, EpisodeLog, LagMeter, Straddle, event_today
from .engine.straddle_watch import StraddleWatch
from .engine.gex import GexMap
from .engine.guard import RESUME_S, DataGuard, in_session
from .engine.ledger import Ledger
from .engine.commentary import Commentary
from .engine.voice import Voice               # 13 Nov: the Conductor's voice (display only)
from .engine.regime import Regime
from .engine.dashboard_evidence import attach_quotes
from .engine import missed as missed_mod      # 7 Nov: missed-signal recorder (replays, APEX_RECORD_MISSED=1)
try:                                     # 5 Nov: display-only quant evidence (needs scipy)
    from .engine.quantview import QuantView
    QUANT_IMPORT_ERROR = None
except Exception as _e:                  # pragma: no cover - reported at new_day (docs/34 F05): the photograph's model items would be empty
    QuantView = None
    QUANT_IMPORT_ERROR = f"{type(_e).__name__}: {_e}"
from .engine.impulse import ImpulseWindow
from .engine.weather import Weather   # 7 Nov: stage 2, the weather photograph (observer)
from .engine import weather as weather_mod
from .engine import weather5                  # 10 Nov: photo v5 (docs/38 section 6)
from .engine import summit as summit_mod          # 15 Dec: conductor_summit (docs/146)
from .engine import conductor as conductor_mod   # 8 Nov: the Conductor's account (docs/28 §7)
from .engine import alignment as alignment_mod
from .engine import avwap as avwap_mod           # 5 Dec: the five-day AVWAP (card line, shadow account conductor_av)
from .engine.daystate import DayState, load_prior, save_day
from .engine import strike_levels as sl_mod
from .engine import ideas as ideas_mod
from .engine import edge as edge_mod
from .engine.domino import Domino
from .engine.flow import CLS, REFILL, Flow
from .engine.levels import Force, Pressure
from .engine.market import Market
from .feed_core import Registry
from .table import StateBlob, Table, clean, FEED_STATES

EXIT_SAVE_MIN_S = 20.0     # 10 Dec: was 10 (each save rewrites the 18-50 MB books file, about 100 ms of the step). 13 Nov: least time between two exit-state saves (trail / best moved, no trade)
SHADOW_SAVE_MIN_S = 20.0   # 10 Dec: was 5, same reason; a trade of the account or a priority book still saves at once. coalesce research shadow book trade saves while keeping priority books immediate (0s)
PUBLISH_EVERY_S = 0.5      # 13 Nov: the dashboard's state, twice a second (was 4 times; display only, ~650 s CPU a day)
START_RETRY_S = 30.0       # 15 Nov: a day that failed to start is retried this often; the engine does not trade meanwhile
END_DAY_TRIES, END_DAY_RETRY_S = 5, 30.0   # 15 Nov: the close (save, record) is retried when a part of it fails
NO_PRICE_SAY_S = 60.0      # 15 Nov: "no futures and no index price" is said this often while it lasts


class DayNotStarted(RuntimeError):
    """The trading day could not be started (15 Nov). The engine refuses to run until it can: the step raises this, so
    the heartbeat does not advance, and the loop reports it once a minute instead of a traceback twice a second."""


def forward_ref(spot, fut_px, spot_bad):
    """The reference price of the parity forward: the index when it is finite AND trusted, else the future, else NaN.
    15 Nov (review): an index print the spot guard had rejected stayed the reference, and greeks.synthetic_forward's
    150-point sanity bound then REPLACED a sound parity forward by that print (the vendor index has printed +501
    points while its receive time stayed fresh). The forward is the champion family's only signal."""
    if np.isfinite(spot) and not spot_bad:
        return float(spot)
    return float(fut_px) if np.isfinite(fut_px) else float("nan")

try:                                       # C-34: the decision tape groups reasons like the report does
    from .engine.diagnostics import reason_class as _reason_class
except Exception:                          # pragma: no cover - fall back to the text before the first ":"
    _reason_class = None

LOG = None
MKT = {"dt": None}                         # C-77: the engine's market clock, for log lines


def log(msg):
    mdt = MKT.get("dt")
    mkt = f" mkt={mdt.strftime('%H:%M:%S')}" if mdt is not None else ""
    # 10 Nov: the date is on every line (the log is appended across days; 9 Nov's lines could not be told from 8 Nov's)
    line = f"{datetime.now(config.IST).strftime('%Y-%m-%d %H:%M:%S')}{mkt} ENGINE {msg}"
    print(line, flush=True)
    try:
        LOG.write(line + "\n"); LOG.flush()
    except Exception:
        pass


def reason_cls(why, fired=False):
    """Category of the champion's reason (diagnostics.reason_class, or the text up to its first ':')."""
    if _reason_class is not None:
        try:
            return _reason_class({"decision_at_cross": why or "", "fired": bool(fired)})
        except Exception:
            pass
    return "TAKEN" if fired else (why or "").split(":")[0].strip()


def _append_jsonl(path, rec):
    """Append one JSON line; never raises (a full disk must not stop the loop)."""
    try:
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(clean(rec), default=str) + "\n")
        return True
    except Exception:
        return False


def _pos_finite(x):
    try:
        x = float(x)
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) and x > 0 else None


def _interp_atm_iv(strikes, K, iv, F, ce_j=None, pe_j=None):
    """O-1 observer: IV at the forward F, linear in strike between the two strikes bracketing F,
    each strike's IV being the mean of its finite CE and PE IVs. None if F is not bracketed.
    (T02: with ce_j/pe_j — the row of each strike's CE and PE, -1 if absent — the per-strike means are
    one vector pass: one finite leg -> that value (v + 0.0), two -> (ce + pe) / 2.0, as np.mean does.)"""
    pts = []
    if ce_j is not None:
        c = np.where(ce_j >= 0, iv[ce_j], np.nan)
        q = np.where(pe_j >= 0, iv[pe_j], np.nan)
        fc, fp = np.isfinite(c), np.isfinite(q)
        cnt = fc.astype(float) + fp.astype(float)
        with np.errstate(invalid="ignore", divide="ignore"):
            mean = (np.where(fc, c, 0.0) + np.where(fp, q, 0.0)) / cnt
        for k, mv, n in zip(strikes, mean.tolist(), cnt.tolist()):
            if n > 0:
                pts.append((float(k), float(mv)))
    else:
        for k in strikes:
            v = iv[K == k]
            v = v[np.isfinite(v)]
            if v.size:
                pts.append((float(k), float(v.mean())))
    if not pts or F is None or not np.isfinite(F):
        return None
    lo = [p for p in pts if p[0] <= F]
    hi = [p for p in pts if p[0] >= F]
    if not lo or not hi:
        return None
    (k0, v0), (k1, v1) = lo[-1], hi[0]
    if k1 == k0:
        return v0
    return v0 + (v1 - v0) * (F - k0) / (k1 - k0)


def fnum(x, nd=2):
    try:
        x = float(x)
    except (TypeError, ValueError):
        return None
    return round(x, nd) if math.isfinite(x) else None


def _display_quantity(x):
    """Equivalent to fnum(x, 0) for dashboard rows, including signed zero."""
    try:
        x = float(x)
    except (TypeError, ValueError):
        return None
    if x.is_integer():
        return x
    if not math.isfinite(x):
        return None
    # Non-integral binary64s have magnitude below 2**52. Nearest-even
    # rounding fits exactly, including the negative sign on a zero result.
    units = round(x)
    return float(units) if units else math.copysign(0., x)


def _preload_tradecard():
    """Resolve optional display modules before the first live engine step."""
    try:
        from .engine import tradecard, winchance
        from .engine.tradecard import leaders
        # First publication, including a restored position. Leave probability files
        # to the original first read and refresh schedule.
        from .engine import summit_net, summit_odds, trade_conviction
    except Exception:
        # The guarded panel path can retry later. The account has no
        # dependency on the optional card or any of its data files.
        return False
    return True


def _preload_avwap_panels():
    """Import display code at live startup. Keep data and model reads in their original feeds."""
    try:
        from .engine import revisit, revprob, moneymap, sidewatch, sidewatch_samples, track, agree
        # Side watch needs the calendar and file reader even if the matching
        # council strategy has not run yet. Only import code here.
        from .engine.council import mem_brk
    except Exception:
        # Leave the guarded per-panel imports in place, including for a later retry.
        return False
    return True


def _preload_trade_path():
    """23 Dec: import what the first trade of the day needs before the market opens, not on the step that takes it.
    Code only: every data and model file keeps its original first read. The guarded imports in place stay."""
    try:
        from .engine import conditions, premium_plan, feature_quality, reach, weather5, holdtwin
    except Exception:
        return False
    return True


def _settle_memory():
    """23 Dec: once, when the start-up is over. A full garbage collection walks every object the engine holds (about
    100,000 after the start), with everything stopped. What the start built stays all day, so after one collection
    it is set aside and later collections walk only what came since. No reading or rule depends on it."""
    gc.collect()
    gc.freeze()


def _publish_clock():
    try:
        return time.perf_counter_ns()
    except Exception:
        return None


class _PublicationStats:
    """Live calls only. Keep exact count and worst even if the percentile window fills."""
    def __init__(self):
        self.oversize = 0
        self.ns = deque(maxlen=4096)  # normally ~120 calls/minute
        self.n = 0
        self.worst = None

    def add(self, elapsed, now, cpu, updates, phases):
        self.n += 1
        self.ns.append(elapsed)
        if self.worst is None or elapsed > self.worst[0]:
            self.worst = elapsed, now, cpu, updates, phases

    def merge(self, tick):
        self.oversize += tick.oversize
        self.n += tick.n
        self.ns.extend(tick.ns)
        if tick.worst and (self.worst is None or tick.worst[0] > self.worst[0]):
            self.worst = tick.worst

    def report(self):
        if not self.n:
            return dict(n=0, sampled=0, oversize=self.oversize, max_ms=None, p95_ms=None, p99_ms=None, worst=None)
        xs = sorted(self.ns)
        elapsed, now, cpu, updates, phases = self.worst
        def ms(ns):
            return round(ns / 1e6, 3) if ns is not None else None
        names = ("rows_display", "state", "slow_parts", "write_state")
        worst = dict(mkt=now.strftime("%H:%M:%S.%f")[:-3], ms=ms(elapsed),
                     thread_cpu_ms=ms(cpu), feed_updates_during_publish=updates,
                     phases_ms=dict(zip(names, map(ms, phases))))
        # Match the tick percentile convention in _perf_minute.
        return dict(n=self.n, sampled=len(xs), oversize=self.oversize, max_ms=ms(elapsed),
                    p95_ms=ms(xs[int(len(xs)*.95)]), p99_ms=ms(xs[int(len(xs)*.99)]), worst=worst)


class _PhaseCalls:
    """One live minute. Keep the detached phase map only for each worst call."""
    _saves = ("save books (trade)", "save books (shadow)", "save exit state")

    def __init__(self):
        self.samples = {k: [] for k in ("one_hz", "run_books", "run_books_with_save",
                                        "run_books_without_save", "book_save")}
        self.worst = {}

    def _add(self, key, seconds, now, tick_ms, ph, cpu=None):
        self.samples[key].append(seconds)
        if key not in self.worst or seconds > self.worst[key][0]:
            self.worst[key] = seconds, now, tick_ms, ph, cpu

    def add(self, ph, now, tick_ms, one_cpu=None, books_cpu=None):
        # step:one-hz closes on idle ticks too. Only active calls time edge snapshot.
        if "edge snapshot" in ph and "step:one-hz" in ph:
            self._add("one_hz", ph["step:one-hz"], now, tick_ms, ph, one_cpu)
        if "step:books" in ph:
            books = ph["step:books"]
            self._add("run_books", books, now, tick_ms, ph, books_cpu)
            for name in self._saves:  # mutually exclusive, synchronous part of async save only
                if name in ph:
                    self._add("book_save", ph[name], now, tick_ms, ph)
                    self._add("run_books_with_save", books, now, tick_ms, ph, books_cpu)
                    break
            else:
                self._add("run_books_without_save", books, now, tick_ms, ph, books_cpu)

    def report(self):
        result = {}
        for key, samples in self.samples.items():
            xs = sorted(samples)
            n = len(xs)
            if not n:
                result[key] = dict(n=0, max_ms=None, p95_ms=None, p99_ms=None, worst=None)
                continue
            elapsed, now, tick_ms, ph, cpu = self.worst[key]
            # Dict insertion order places details between their lap boundaries.
            # e.g. exclude "quant view" if first timed during day startup. Book
            # and publication timings can overlap, so never sum nested timers.
            if key == "book_save":
                details = self._saves
            else:
                start, end = (("step:greeks", "step:one-hz") if key == "one_hz"
                              else ("step:pre-books", "step:books"))
                names = list(ph)
                details = names[names.index(start) + 1:names.index(end)] if start in ph else ()
            top = max((name for name in details if name in ph), key=ph.get, default=None)
            worst = dict(mkt=now.strftime("%H:%M:%S.%f")[:-3], tick_ms=round(tick_ms, 3),
                         top_phase=top, top_ms=round(ph[top] * 1000, 3) if top else None)
            if cpu is not None:
                worst["thread_ms"] = round(cpu * 1000, 3)  # coarse on Windows, can exceed wall time
            if top == "avwap" and "avwap:bars" in ph:
                worst["parts_ms"] = {name: round(v * 1000, 3) for name, v in ph.items()
                                     if name.startswith("avwap:")}
            result[key] = dict(n=n, max_ms=round(elapsed * 1000, 3), worst=worst,
                               p95_ms=round(xs[int(n * .95)] * 1000, 3),
                               p99_ms=round(xs[int(n * .99)] * 1000, 3))
        return result


def _watch_series_part(rows, previous):
    """Reuse unchanged five-cell chart rows, even after the window rolls."""
    from .table import dumps_part

    old = previous.get("cells", ()) if previous else ()
    keep = 0
    if old and rows and type(rows[0]) is list and len(rows[0]) == 5:
        first = rows[0][0]
        start = next((i for i, row in enumerate(old) if row[0] is first), len(old))
        if len(old) - start <= len(rows):
            # Check all cells directly against immutable row snapshots. Equality
            # would hide edits such as 0.0 -> -0.0 or an int replaced by a float.
            for row, (t, px, ce, pe, expected) in zip(rows, islice(old, start, None)):
                if type(row) is not list or len(row) != 5:
                    return dumps_part(rows), ()
                a, b, c, d, e = row
                if a is not t or b is not px or c is not ce or d is not pe or e is not expected:
                    break
            else:
                keep = len(old) - start
                if not start and keep == len(rows):
                    return previous["series"], old

    # Only exact numbers and null are immutable here. A subclass can even
    # override type equality, so test the types by identity too.
    added = rows[keep:] if keep else rows
    for row in added:
        if type(row) is not list or len(row) != 5:
            return dumps_part(rows), ()
        for x in row:
            if type(x) is not float and type(x) is not int and x is not None:
                return dumps_part(rows), ()
    cells = tuple(map(tuple, added))
    if not keep:
        return dumps_part(rows), cells
    text = previous["series"]
    if start:
        # With only numbers/null inside each row, "]," can only separate complete rows.
        text = "[" + text.split("],", start)[-1]
    if added:
        text = text[:-1] + "," + dumps_part(added)[1:]
    return text, old[start:] + cells


_BOOK_STATS = paper.Book.stats


def _variant_part(books, previous):
    """Reuse the sorted JSON only if every row is unchanged in registry order.

    Validate the same trade revisions as Book.stats every time. Hold the actual
    totals tuple and native scalars so identities cannot be recycled or alias
    opposite zero signs. Nonstandard books keep their own stats implementation.
    """
    from .table import dumps_part
    old = previous.get("variant_rows", ()) if previous else ()
    canonical = paper.Book.stats is _BOOK_STATS
    same = len(old) == len(books)
    entries = []
    rows = []
    for i, book in enumerate(books.values()):
        if not canonical or type(book) is not paper.Book or "stats" in book.__dict__:
            rows.append(book.stats())
            entries.append(None)
            same = False
            continue
        totals = book._stats_totals()
        name, capital = book.name, book.capital
        entry = old[i] if i < len(old) else None
        if (entry is not None and entry[0] is totals and entry[1] is name and entry[2] is capital
                and (book.pos is None or type(book.pos) is dict) and entry[3]["open"] is bool(book.pos)):
            rows.append(entry[3])
            entries.append(entry)
            continue
        same = False
        row = book._stats_row(totals)
        rows.append(row)
        # Metaclasses can override type equality. Only cache native numbers.
        if (type(name) is str and (type(capital) is float or type(capital) is int)
                and (type(totals[3]) is float or type(totals[3]) is int)
                and (type(totals[4]) is float or type(totals[4]) is int)):
            entries.append((totals, name, capital, row))
        else:
            entries.append(None)
    if same and old:
        return previous["variants"], old
    def _by_money(s):                                 # docs/186 A10: a row with no readable total sorts last
        v = s.get("pnl_rs") if isinstance(s, dict) else None
        return -v if isinstance(v, (int, float)) and not isinstance(v, bool) and v == v else math.inf
    rows.sort(key=_by_money)
    return dumps_part(rows), entries


def _money2(x):
    return f"₹{x:+,.2f}" if isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x) else "unknown"


def account_entry_note(x):
    """docs/184 (183 C-02): the account's own purchase beside the rule price in the ENTRY line. "" for a trade that
    is not a true-fill account trade. Words only: nothing reads this back."""
    b = paper.fill_basis(x)
    if b is None:
        return ""
    paid = x.get("fill_entry")
    px = f"{paid:.2f}" if isinstance(paid, (int, float)) and math.isfinite(paid) else "unknown"
    return f" · account paid {px}" + (" estimated" if b["estimated"] else "") + f" ({b['text']})"


def account_exit_note(x):
    """docs/184 (183 C-02): the account's own result for the EXIT line, with the pricing method of EACH leg. The
    line used to say "after charges at order-book prices" for every true-fill trade, also when a leg had fallen to
    the top quote or to the rule's own price. A result that rests on such a leg is called estimated."""
    b = paper.fill_basis(x)
    if b is None:
        return ""
    return (f" · account after charges {_money2(x.get('net_rs'))}" + (" estimated" if b["estimated"] else "")
            + f" ({b['text']})")


def conductor_exit_text(x, capital):
    """The account's EXIT line. The first figures are the RULE's (the source book's prices, before charges), exactly
    as the line always had them; on a true-fill trade they are labelled so and the account's own result follows
    (account_exit_note). The page reads the sign of that result for its cue and banner (app.js exitCue)."""
    return (f"{x['rr']} {x['strike']:.0f} {x['lots']} lots · {x['entry']:.2f} → {x['exit']:.2f} "
            f"= {x['pnl_pts']:+.2f} pts / ₹{x['pnl_rs']:+,.0f}"
            + (" (rule price, before charges)" if x.get("true_fill") else "")
            + f" · {x['reason']} · via {x.get('src')}"
            + account_exit_note(x)
            + f" · capital ₹{capital:,.0f}")


def account_basis(book, true_day, active=True):
    """docs/184 (183 C-02): what the account row's money rests on, for the four-account publisher.
      basis          "gross_source_prices"  before the true-fill day (the source's prices, no charges)
                     "net_order_book"       after charges, every leg so far through the visible order book
                     "net_estimated"        after charges, but a leg (closed, or the open position's purchase) was
                                            priced at the top quote or at the rule's own price
                     "net_unverified"       missing or unreadable pricing evidence
                     "inactive"             no active account
      estimated      the same fact as a yes/no (None when unknown or inactive)
      open_fill_in   the open position's purchase basis ("sweep" | "touch" | "ltp"), else None
      acct           Book.stats()["acct"]: account wins, losses, net, the rule-price total and the cash bridge
    Display only. A ledger that cannot be read gives acct None; it never stops the row."""
    if not true_day:
        return dict(basis="gross_source_prices", estimated=False if active else None, open_fill_in=None, acct=None)
    if not active or book is None:
        return dict(basis="inactive" if not active else "net_unverified", estimated=None, open_fill_in=None, acct=None)
    try:
        acct = book.stats().get("acct")
    except Exception:                                  # noqa: BLE001  a damaged ledger is reported by its own row
        return dict(basis="net_unverified", estimated=None, open_fill_in=None, acct=None)
    pos = book.pos if isinstance(book.pos, dict) else None
    open_in = pos.get("fill_in") if pos and pos.get("true_fill") else None
    if ((acct and (acct.get("incomplete") or acct.get("legacy_n")))
            or (not acct and getattr(book, "trades", None))
            or (book.pos is not None and (open_in not in ("sweep", "touch", "ltp")
                or not isinstance(pos.get("fill_entry"), (float, int)) or isinstance(pos.get("fill_entry"), bool)
                or not math.isfinite(pos["fill_entry"]) or pos["fill_entry"] <= 0))
            # docs/186 A6: an open true fill whose purchase charge is lost would book zero for it at the close
            or (pos is not None and pos.get("true_fill") and not _finite_number(pos.get("buy_fee")))):
        return dict(basis="net_unverified", estimated=None, open_fill_in=open_in, acct=acct)
    weak = bool(acct and acct.get("estimated")) or open_in not in (None, "sweep")
    return dict(basis="net_estimated" if weak else "net_order_book", estimated=weak, open_fill_in=open_in, acct=acct)


def _finite_number(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def exit_is_flat(x):
    """docs/186 A8: a true-fill exit whose net is exactly 0 (or unreadable) is neither a win nor a loss, so the
    speaker stays silent for it. Never true for any other trade. Display only."""
    return bool(x.get("true_fill")) and (not _finite_number(x.get("net_rs")) or x["net_rs"] == 0)


class _BasisWindow:
    """FIFO samples plus a sorted index of immutable, finite float spreads.

    Only the sample sequence goes to a warm checkpoint. Plain deques, mutable
    rows and non-finite values retain the original full-window calculations.
    """
    def __init__(self, rows=(), maxlen=None):
        self._rows = deque(rows, maxlen=maxlen)
        self._reindex()

    @property
    def maxlen(self):
        return self._rows.maxlen

    @staticmethod
    def _indexable(row):
        return (type(row) is tuple and len(row) == 2 and type(row[1]) is float
                and math.isfinite(row[1]))

    def _reindex(self):
        self.ordered = (sorted(map(_HIST_PRICE, self._rows))
                        if all(map(self._indexable, self._rows)) else None)

    def __iter__(self):
        return iter(self._rows)

    def __len__(self):
        return len(self._rows)

    def __getitem__(self, i):
        return self._rows[i]

    def __setitem__(self, i, row):
        self._rows[i] = row
        self._reindex()

    def clear(self):
        self._rows.clear()
        self.ordered = []

    def extend(self, rows):
        try:
            self._rows.extend(rows)
        finally:
            self._reindex()

    def append(self, row):
        if self._rows.maxlen is not None and len(self._rows) == self._rows.maxlen:
            if not self._rows.maxlen:
                return
            self.popleft()
        self._rows.append(row)
        if self.ordered is not None:
            if self._indexable(row):
                # Newest among equal values, just like Python's stable sort.
                bisect.insort_right(self.ordered, row[1])
            else:
                self.ordered = None

    def popleft(self):
        row = self._rows.popleft()
        if not self._rows:
            self.ordered = []
        elif self.ordered is not None:
            del self.ordered[bisect.bisect_left(self.ordered, row[1])]
        return row


def _expire_basis(rows, now_s):
    # A gap can expire hundreds of samples at once. Rebuild the index once
    # instead of deleting from the middle once per expired sample. Keep the
    # same FIFO test even for out-of-order timestamps.
    expired = 0
    while rows and now_s - rows[0][0] > 1800:
        rows.popleft()
        expired += 1
        if expired == 32 and isinstance(rows, _BasisWindow):
            # Commit each removal as before, even if a later restored
            # timestamp raises. Only defer maintenance of the sorted index.
            fifo = rows._rows
            try:
                while fifo and now_s - fifo[0][0] > 1800:
                    fifo.popleft()
            finally:
                rows._reindex()
            return


def _basis_reference(rows, *, upper):
    """Spot guard uses the upper middle. Forward history averages the middle pair."""
    mid = len(rows) // 2
    ordered = rows.ordered if isinstance(rows, _BasisWindow) else None
    if upper:
        if ordered is None:
            ordered = sorted(b for _, b in rows)
        return ordered[mid]
    if ordered is None:
        return float(np.median([b for _, b in rows]))
    # As in np.median, run NumPy's mean on the one or two central
    # float64 values, retaining signed-zero, overflow and error handling.
    return float(np.mean(ordered[(len(rows) - 1) // 2:mid + 1]))


_HIST_TIME = itemgetter(0)
_HIST_PRICE = itemgetter(1)


class _MinuteWorker:
    """One live panel's single waiting slot. Each panel already gates on busy.

    Thread.start waits for a new OS thread to run. Paying that cost for every
    panel during one engine step also lets earlier writers interrupt later
    launches. Start once before entering the loop instead. The callback keeps
    exactly the same data and busy/exception policy as the per-minute thread.
    """
    def __init__(self, name):
        self._cv = threading.Condition()
        self._pending = None
        self._closed = False
        self._thread = threading.Thread(target=self._run, name=name, daemon=True)
        self._thread.start()

    def submit(self, work):
        with self._cv:
            if self._closed or self._pending is not None or not self._thread.is_alive():
                raise RuntimeError("minute worker unavailable")
            self._pending = work
            self._cv.notify()

    def _run(self):
        while True:
            with self._cv:
                while self._pending is None and not self._closed:
                    self._cv.wait()
                if self._pending is None:
                    return
                fn, self._pending = self._pending, None
            try:
                fn()
            except Exception:
                # Panel functions release busy in finally. A broken error
                # logger must not disable later submissions to this worker.
                try:
                    log(traceback.format_exc())
                except Exception:
                    pass
            finally:
                del fn  # Release the day and captured rows even while idle.

    def close(self):
        with self._cv:
            self._closed = True
            self._cv.notify()

    def join(self, timeout):
        self._thread.join(timeout)
        return not self._thread.is_alive()


class _ShadowWriter:
    """One live writer for the replaceable shadow display, separate from book saves.

    Keep the two newest waiting snapshots if storage stalls. All I/O, including
    recovery diagnostics, runs outside the condition. Idle workers retire.
    """
    IDLE_S = 7.5

    def __init__(self, write):
        self.write = write
        self.condition = threading.Condition()
        self.pending = deque(maxlen=2)
        self.superseded = self._reported = 0
        self.worker = None
        self.closing = False

    def submit(self, path, view):
        with self.condition:
            if self.closing:
                raise RuntimeError("shadow writer closed")
            if self.worker is None or not self.worker.is_alive():
                worker = threading.Thread(target=self._drain, name="shadow-books", daemon=True)
                worker.start()
                self.worker = worker
            if len(self.pending) == self.pending.maxlen:
                self.superseded += 1
            self.pending.append((path, view))
            self.condition.notify()

    @staticmethod
    def _warn(message):
        try:
            log(message)
        except Exception:
            pass  # A broken console must not strand the next display update.

    def _drain(self):
        failed = False
        while True:
            with self.condition:
                self.condition.wait_for(lambda: self.pending or self.closing, timeout=self.IDLE_S)
                if not self.pending:
                    self.worker = None
                    return
                path, view = self.pending.popleft()
            try:
                if self.write(path, view) is False:
                    raise OSError("snapshot replacement refused")
            except Exception as exc:
                if not failed:
                    self._warn(f"shadow display write: {type(exc).__name__}: {exc}")
                failed = True
                continue
            finally:
                del view
            failed = False
            with self.condition:
                skipped = 0 if self.pending else self.superseded - self._reported
                self._reported += skipped
            if skipped:
                self._warn(f"shadow display caught up: {skipped} waiting snapshots superseded")

    def close(self, timeout=1.0):
        with self.condition:
            self.closing = True
            worker = self.worker
            self.condition.notify()
        if worker is not None:
            worker.join(timeout)
            if worker.is_alive():
                self._warn("shadow display write still pending at shutdown")


def _strike_iv_mean(values):
    """Arithmetic mean for one or two ordinary IVs, otherwise NumPy semantics."""
    a = values[0]
    if type(a) is float and 1e-100 < a < 1e100:
        if len(values) == 1:
            return a
        if len(values) == 2:
            b = values[1]
            if type(b) is float and 1e-100 < b < 1e100:
                return (a + b) / 2.0
    return float(np.mean(values))


class Engine:
    def __init__(self, table: Table, blob: StateBlob, mode: str):
        self.t, self.blob, self.mode = table, blob, mode
        if mode == "live":
            _preload_tradecard()
            _preload_avwap_panels()
            _preload_trade_path()
        if hasattr(gc, "set_threshold"):
            gc.set_threshold(3000, 15, 30)
        self._health_cache = None
        self.m = Market()
        self.flow = Flow(config.MAX_ROWS)
        self.pressure = Pressure()
        self.gex = GexMap()
        self.force = Force()
        self.reg_version = -1
        self.items = []
        self.domino = None
        self.events = deque(maxlen=120)
        self.guard = DataGuard()             # D-063: no decisions on frozen or just-resumed data
        self._day_hi = self._day_lo = None   # today's futures high / low, shown in the header
        self._last_step_s = None
        self.tainted_spikes = set()
        self._gap_on = True
        self.greek = {}                      # row id -> dict(iv, delta, theta_min, vega)
        self.iv_hist = deque(maxlen=900)     # (t, atm_iv) at 1 Hz
        self.fut_hist = deque()               # D-114/D-115: (t, futures mid) at 1 Hz, 35 min
        self._spot_bad = ""                   # D-132: why the Nifty index print is not trusted right now ("" = trusted)
        self._basis_hist = _BasisWindow()            # D-132: (t, future - spot) over the last 30 valid minutes
        self._sp_chg = None                   # D-132: (t, spot value, future at that time) of the last change in spot
        self.impulse = ImpulseWindow(config.PB_WINDOW_S)   # D-134: 45-min spot window for the pullback book
        self._pb_view = {"ok": False}
        self.day_state = None                 # D-141: session extremes, range mode, opening range, prior-day levels
        self.spot_hist = deque()              # D-116: (t, Nifty spot) at 1 Hz, in session, SPOT_DC_S long
        self.oi_hist = deque(maxlen=1900)    # (t, {id: oi}) at 1 Hz (heroes + futures); 8 Nov: 30 min for docs/27 item 37
        self._ohist = {}                     # 28 Oct night: option id -> deque of (t, iv, tbq, mid, delta, gamma, theta, ttq) at 1 Hz
        self._ohist_t = -1e9
        self._ohist_on = True                # 8 Nov: always on, the weather photograph reads it (docs/27 items 49-52)
        self._wf3_t = -1e9                   # 8 Nov: the photograph's v3 per-second feed and views
        self._adv_t, self._adv_dir = -1e9, {}
        self._fires_prev = {}
        # 29 Oct midday: books with spot_src="fwd" read a spot-unit put-call-parity forward instead of Nifty spot
        self._fwd_on = any(v.get("spot_src") == "fwd" for v in config.VARIANTS.values())
        self._reset_fwd()
        self._fwd_t = None
        self.last_greeks = self.last_publish = self.last_1hz = 0.0
        self.day = None
        self.books = {}
        self.lstate = learning.load_state()
        self.last_reason = ""
        self.loop_ms = 0.0
        self.advisors = {}
        self.ctx = {}
        self.straddle = Straddle()
        self.watch = StraddleWatch()          # fixed-strike straddle: spikes, gamma leg, ATM rolls
        self._watch_err = 0.0
        self.bank = BankLead()
        self.lag = LagMeter()
        self.eplog = None
        self._err_t = {}                     # C-07: name -> last time a fault was logged (throttle)
        self.engine_ok_s = None              # C-08: market time of the last step that completed
        self._exit_sig = None                # C-11: open-position exit state as last saved
        self._exit_sig_t = None
        self._shadow_dirty = False           # research shadow trade changed since last save
        self._shadow_save_t = None
        self._dec_cls = None                 # C-34: last champion reason class written to the tape
        self._dec_n = 0
        self.atm_iv_interp = None            # O-1 observer: ATM IV interpolated at F (never a trigger input)
        self.ideas = None                    # 29 Oct: the Ideas board (observers only, never read by a book)

    # ── fault isolation (C-07) ─────────────────────────────────────────────
    _kill_t, _kill_v = -1e18, False
    missed = None                       # 7 Nov: the missed-signal recorder (replays only)

    def _kill_on(self):
        """The kill-switch file, checked at most every 0.5 s of wall time (one stat cost ~1.7 ms on Windows, every
        100-ms step). Entries stop within half a second of the file appearing."""
        now = time.monotonic()
        if now - self._kill_t >= 0.5:
            self._kill_t = now
            self._kill_v = bool(config.KILL_FILE and os.path.exists(config.KILL_FILE))
        return self._kill_v

    # ── where the time goes (10 Nov) ───────────────────────────────────────
    # On 9 Nov the engine stood still for up to 8.5 s per step and nothing said why: the tick-time line gave three
    # numbers and no cause. Every step now carries its own account: exclusive laps of step() ("step:<part>", they add
    # up to the step), every _safe() call by name, every book by name, the save, the publish. _loop_stat() reports it.
    _ph = None                          # this tick's {phase: seconds}; None = not measuring
    _lap_t = 0.0
    perf = None                         # the last finished minute, published with the state

    _one_cpu = _books_cpu = None

    @staticmethod
    def _phase_clock(start=0.0):
        try:
            return time.thread_time() - start
        except Exception:
            return None  # A diagnostic cannot prevent the next book from running.

    def _ph_add(self, name, dt):
        ph = self._ph
        if ph is not None:
            ph[name] = ph.get(name, 0.0) + dt

    def _lap(self, name):
        """Close one exclusive part of step(): the time since the previous lap goes to "step:<name>"."""
        now = time.perf_counter()
        self._ph_add("step:" + name, now - self._lap_t)
        self._lap_t = now

    def _safe(self, name, fn, default=None):
        """Run fn(); on an exception log it (at most once a minute per name) and return default.
        Advisors and observers go through here so one fault can never skip the books' exits.
        10 Nov: the call is timed under its name (see _loop_stat)."""
        t0 = time.perf_counter()
        try:
            return fn()
        except Exception:
            self._fault(name)
            return default
        finally:
            self._ph_add(name, time.perf_counter() - t0)

    def _fault(self, name):
        """Log the exception being handled, at most once a minute per name."""
        # Only decision failures can invalidate an observed book. Report-only
        # callbacks (e.g. "pred note" and "conductor alignment") are independent.
        if getattr(self, "_shadow24", None) is not None and (
                name in ("pred", "pred start", "gen2", "risk step", "conductor", "risk conductor")
                or name.startswith(("council ", "entry ", "exit ", "conductor ",
                                    "risk council ", "risk conductor ")) and name != "conductor alignment"):
            self.__dict__.setdefault("_shadow24_faults", set()).add(name)
        now = time.monotonic()
        if config.SUMMIT_LIVE_PARALLEL and "conductor" in name.split():
            account = name.split()[-1]
            if account in config.live_books(getattr(self, "day", None)):
                self.__dict__.setdefault("_account_faults", {})[account] = self.now_s
        if config.SUMMIT_LIVE_PARALLEL and name.startswith(("council ", "risk council ", "entry ", "exit ")):
            # Only a failed source evaluation in this step invalidates its vote.
            self.__dict__.setdefault("_peer_faults", {})[name.rsplit(" ", 1)[-1]] = self.now_s
        if now - self._err_t.get(name, -1e9) > 60:
            self._err_t[name] = now
            log(f"{name} faulted: " + traceback.format_exc().strip().splitlines()[-1])

    # ── registry ───────────────────────────────────────────────────────────
    def load_registry(self):
        v = int(self.t.c("reg_version"))
        if v == self.reg_version or v <= 0:
            return
        reg = Registry.load()
        self.reg_version = v
        old_key = getattr(self, "key", {})
        self.items = reg["items"]
        self.key = {it["key"]: it["id"] for it in self.items}
        moved = any(self.key.get(k) != i for k,i in old_key.items())
        if moved:                                   # a feed restart re-numbered rows: history is void
            log("instrument ids changed — resetting price history")
            self.m = Market()
            self.flow = Flow(config.MAX_ROWS)
            self.greek = {}
            self.iv_hist.clear(); self.oi_hist.clear()
            if getattr(self, "summit_peers", None) is not None:
                self.summit_peers = type(self.summit_peers)()
        self.opts = [it for it in self.items if it["kind"] == "opt"]
        self.fut_id = self.key.get("NIFTY|FUT")
        self.spot_id = self.key.get("NIFTY|SPOT")
        if self.spot_id is None:
            log("registry has no NIFTY|SPOT row — the spot-breakout books cannot trade")
            self.ev("DATA", "no Nifty index row in the registry: the spot books cannot trade")
        self.m.mid_rows = (self.fut_id,) if (config.FUT_PRICE_IS_MID and self.fut_id is not None) else ()
        self.bn_id = self.key.get("BANKNIFTY|FUT") or self.key.get("BANKNIFTY|SPOT")
        if self.domino is None:
            self.domino = Domino(self.items, config.MAX_ROWS)
        else:
            self.domino.reload(self.items, config.MAX_ROWS)
        exps = sorted({it["expiry"] for it in self.opts})
        self.w0 = exps[0] if exps else ""
        self.w1 = exps[1] if len(exps) > 1 else ""
        log(f"registry v{v}: {len(self.items)} instruments, weekly {self.w0}, next {self.w1}")

    # ── day lifecycle ──────────────────────────────────────────────────────
    def _account_logs(self, keep_open):
        accounts = (getattr(self, "shadow_conductors", None) or {}).values()
        for account in (getattr(self, "conductor", None), *accounts):
            if isinstance(account, conductor_mod.Conductor):
                account.keep_log_open(keep_open)

    def start_day(self, day):
        """15 Nov (review): a day that fails to start is NOT a started day. The body sets self.day first and can raise
        later (the photograph check: "refusing to run"); the next step then saw the day as started and carried on, with
        books but with no ledger and no commentary. Now the day and its books are dropped and the start is retried
        every START_RETRY_S; until it succeeds the step raises DayNotStarted and nothing trades."""
        try:
            self._account_logs(False)
            self._start_day(day)
            if self.mode == "live":
                self._account_logs(True)
        except Exception as e:
            self.day, self.books = None, {}
            self._start_fail = (day, time.monotonic() + START_RETRY_S, f"{type(e).__name__}: {e}")
            raise
        self._start_fail = None

    def _start_day(self, day):
        self._shadow_cache_key = None  # A restored map can reuse a retired map id.
        self._shadow_t = 0.0
        self._slow = None  # A restart or rollover may land inside the one-second chart TTL.
        self.day = day
        self._account_faults = {}
        self._peer_faults = {}
        self.summit_clock = self.summit_peers = None
        self.summit_entry = None
        if config.SUMMIT_ENTRY_ENABLED:
            from .engine.summit_entry import EntryTape
            self.summit_entry = EntryTape()
        if config.SUMMIT_COMPARISON or config.SUMMIT_FEATURES:
            from .engine.summit_policy import SpotClock, Peers
            self.summit_clock, self.summit_peers = SpotClock(), Peers()
        self.armed_ep = None
        self.eplog = EpisodeLog(day)
        self.lag = LagMeter()
        self.straddle = Straddle()
        if getattr(self, "watch", None) is not None:
            self.watch.close()
        self.watch = StraddleWatch(day)
        if getattr(self, "ideas", None) is not None:
            self._safe("ideas close", self.ideas.close)
        self.ideas = (self._safe("ideas board", lambda: ideas_mod.Board(day, log=log), None)
                      if getattr(config, "IDEAS_ON", False) else None)
        self.lstate = learning.load_state()
        for note in (self._safe("stale tmp cleanup", paper.clean_stale_tmp, None) or []):
            log(note)                                # 10 Nov: a torn .tmp from a killed process is removed, and said
        if config.SUMMIT_LIVE_PARALLEL:
            from .engine import summit_readiness
            loaded = paper.load_books(day, strict=True)
        else:
            loaded = paper.load_books(day)
        if paper.LAST_LOAD_NOTE:
            log(paper.LAST_LOAD_NOTE)
        champ = self.lstate["champion"]
        if champ not in config.VARIANTS or champ in config.CONTROLS:
            log(f"learning state names champion {champ!r}, not a registered variant — using {config.CHAMPION_DEFAULT}")
            champ = self.lstate["champion"] = config.CHAMPION_DEFAULT
        books = {}
        for name, params in config.VARIANTS.items():
            books[name] = (loaded or {}).get(name) or paper.Book(name, params, day)
        base = config.VARIANTS[champ].get("raw_of") or champ   # 8 Nov: with the Conductor as champion, RAW stays c20_9x's ungated twin
        books["RAW"] = (loaded or {}).get("RAW") or paper.Book("RAW", config.VARIANTS[base], day)
        # D-067: each CANDIDATE advisor trades as a hard gate on its own copy of the champion
        for a in self.lstate.get("candidates", {}):
            name = learning.GATED_PREFIX + a
            books[name] = (loaded or {}).get(name) or paper.Book(name, config.VARIANTS[base], day)
        self.books = books
        self.champion = champ
        # 8 Nov (owner): the Conductor's account mirrors the pool books (apex/engine/conductor.py); the book order
        # here is the same-tick tiebreak order, recorded in every run manifest
        self.conductor = None
        if conductor_mod.BOOK in books:
            # 15 Dec (owner): conductor_summit from config.SUMMIT_FROM, the plain account before it
            self.conductor = conductor_mod.live_conductor(day, list(books))
            if config.SUMMIT_LIVE_PARALLEL:
                summit_readiness.check_restored(day, loaded, (m["book"] for m in self.conductor.members))
        # 13 Nov: shadow Conductors (books with a shadow_policy), stepped right after the live one, never the champion
        previous = getattr(getattr(self, "avwap", None), "close_journal", None)
        if previous is not None:
            self._safe("previous AVWAP journal", previous)
        self.avwap = None                                # 5 Dec: today's minute bars of the future (card, conductor_av)
        try:
            self.avwap = avwap_mod.Live(day)
            self.avwap.keep_open = self.mode == "live"
        except Exception:
            log("AVWAP: could not start (the card line and conductor_av have no reading today)")
        self.summit_tape, self._summit_saved = None, 0.0  # 15 Dec: the future's mid a second, for the summit rules
        self.summit_chain = None                         #         and the option quotes of the last seconds
        try:
            self.summit_chain = summit_mod.ChainHist()
            self.summit_tape = summit_mod.Tape(day)
            if self.mode == "live":
                self.summit_tape.prior = self._safe(
                    "Summit prior ranges", lambda: tuple(summit_mod.prev_ranges(summit_mod.folder(), day)), ())
                got = self.summit_tape.load(summit_mod.folder())
                for _ in range(8):                       # 16 Dec (review): a file that is there but locked for a moment
                    if got or not getattr(self.summit_tape, "load_error", None):    # (a scanner) is read again, for up
                        break                            # to 2 s: the first save would otherwise write today's tape away
                    time.sleep(0.25)
                    got = self.summit_tape.load(summit_mod.folder())
                if got:
                    log(f"SUMMIT tape: today's saved tape read back ({self.summit_tape.k + 1} seconds)")
                elif getattr(self.summit_tape, "load_error", None):
                    log(f"SUMMIT tape: the saved tape could not be read ({self.summit_tape.load_error}); the tape starts "
                        "now, so the rules that need the day's open or range are skipped today")
        except Exception:
            log("SUMMIT tape: could not start (the summit rules that read the future are skipped today)")
        self.indpanel = None                             # 6 Dec: the indicator panel (apex/engine/indpanel.py)
        try:
            from .engine import indpanel as indpanel_mod
            # the panel's two files are written by the live engine and by any run that has a dashboard to show them
            # (a replay or a simulator on its own port writes indicators_<port>.json); never by a --fast replay or a test
            shown = self.mode == "live" or (not config.REPLAY_FAST and "PYTEST_CURRENT_TEST" not in os.environ)
            self.indpanel = indpanel_mod.Panel(day, spawn=shown)
        except Exception:
            log("indicator panel: could not start (the dashboard's indicator panel has no reading today)")
        self.shadow_conductors = {}
        for n, b in books.items():
            if b.p.get("conductor") and b.p.get("shadow_policy") and n != conductor_mod.BOOK:
                try:                                     # 15 Dec: one shadow that cannot be built never stops the day
                    self.shadow_conductors[n] = conductor_mod.comparison_conductor(day, list(books), n, b.p)
                except Exception as e:
                    if config.SUMMIT_LIVE_PARALLEL and n in config.live_books(day):
                        raise RuntimeError(f"Required Summit account {n} failed to start") from e
                    log(f"CONDUCTOR shadow {n}: could not start ({type(e).__name__}: {e}); it does not trade today")
        if config.SUMMIT_LIVE_PARALLEL:
            summit_readiness.check_accounts(champ, books, self.conductor, self.shadow_conductors)
            if self.summit_tape is None or self.summit_chain is None:
                raise RuntimeError("Required Summit inputs failed to initialize")
            names = list(config.live_books(day)[1:])
            # 23 Dec: from config.PAIR_FROM the live account is the pair (conductor.PairConductor), not a feature set
            lead = "pair" if config.pair_on(day) else config.SUMMIT_FEATURES
            log(f"LIVE PAPER champion={self.champion} conductor={lead} parallel={names}")
        if getattr(self.conductor, "summit_fault", None):
            log(f"CONDUCTOR SUMMIT COULD NOT START ({self.conductor.summit_fault}): the plain account "
                "(the four books, the rules live until 15 Dec) is trading in its place today")
        if self.conductor is not None:
            log(f"CONDUCTOR pool as of {day}: {len(self.conductor.members)} pair(s)"
                + (f" (APEX_POOL_ASOF={self.conductor.asof})" if self.conductor.asof else "")
                + "".join(f" · {m['book']}+{m.get('rule') or 'free'}/{m.get('standing')}"
                          + ("/filler" if conductor_mod.tier_of(m) == 2 else "") for m in self.conductor.members))
            try:                                     # 16 Nov (docs/65): live guards, and each filler's bench verdict
                for line in self.conductor.describe():
                    log("CONDUCTOR " + line)
            except Exception as e:                   # a line of the log: never a reason not to start
                log(f"CONDUCTOR start-of-day description failed: {type(e).__name__}: {e}")
            if not self.conductor.members:           # 15 Nov (review): never silent. An unreadable pool file read as empty
                why = (self.conductor.pool or {}).get("error")
                self._pool_warn = ("CONDUCTOR HAS NO POOL: "
                                   + (f"the pool file is unreadable ({why})" if why else "no entry is active today")
                                   + ". The live account will not trade")
                log(self._pool_warn)
        self._photo_checked = False
        self.gates = list(self.lstate.get("gates", []))
        self.guard.new_day()
        self._day_hi = self._day_lo = None
        self.tainted_spikes = set()
        self.regime = Regime()                   # D-069: market state, session-aware, no look-ahead
        for k in ("_syn_state", "_ofi_state", "_frozen_prev", "_frozen_t"):     # 7 Nov (B18): edge.py's EWMA / OFI state is per day, as in a replay
            self.__dict__.pop(k, None)
        self.quant = self._safe("quant view", QuantView, None) if QuantView else None   # 5 Nov: display only
        self.impulse = ImpulseWindow(config.PB_WINDOW_S)   # D-134: a new day starts a new impulse window
        self._pb_view = {"ok": False}
        self._reset_fwd()
        self.day_state = DayState(day, load_prior(day))     # D-141
        self.weather = Weather(day)                          # 7 Nov (stage 2): the photograph's histories, per day
        from .engine.gen2 import Gen2                        # 9 Nov (docs/37): the second-generation books' signals
        self.gen2 = Gen2()
        from .engine.gen3 import Gen3                        # 10 Nov (docs/38 s7): S01 and S03 shadow signals
        self.gen3 = Gen3()
        from .engine.pred import Pred                        # 10 Nov (docs/41): prediction-driven shadow signals
        self.pred = self._safe("pred start", lambda: self._pred_start(day), None)
        self._pred_sec, self._pred_grid = None, None
        probs = weather_mod.static_check()                   # 8 Nov (owner): never run without the whole photograph
        if QuantView is None:                                # docs/34 F05: a missing scipy must be visible, not silent
            probs = list(probs) + [f"quant models unavailable (QuantView import failed: {QUANT_IMPORT_ERROR}); "
                                   "the HMM / Hawkes / GEX / SVI items of the photograph would be empty — pip install -r requirements.txt"]
        if probs:
            log("WEATHER photograph incomplete — refusing to run: " + "; ".join(probs))
            raise RuntimeError("weather photograph incomplete: " + "; ".join(probs))
        self.strike_lv = self._safe("strike levels", lambda: sl_mod.StrikeLevels(day, sl_mod.load_prior(day)), None)
        self._sl_last = 0.0                                  # 27 Oct: each strike's own support / resistance
        self._restore_warm(day)                  # D-120: a same-day restart keeps the regime and the price histories
        if getattr(self, "ledger", None) is not None:
            self.ledger.close()
        self.ledger = Ledger(day)                # D-070: every candidate, taken or not
        if getattr(self, "missed", None) is not None:
            self._safe("missed close", self.missed.close)
        self.missed = (missed_mod.MissedRecorder(day, config.PAPER_DIR) if missed_mod.enabled() else None)
        self.commentary = Commentary(day, paper_dir=config.PAPER_DIR, log=log)   # council 5: the live-trade commentary
        self.voice = Voice()             # 13 Nov (owner point 4): the Conductor's own first-person voice, display only
        self._exit_sig, self._exit_sig_t = self._exit_signature(), None
        self._dec_cls, self._dec_n = None, 0
        self.ev("SYSTEM", f"day {day} · champion {champ} · gates {', '.join(self.gates) or 'none'} · "
                          f"capital ₹{books[champ].capital:,.0f}")
        if getattr(self, "_pool_warn", None):
            self.ev("SYSTEM", self._pool_warn)
            self._pool_warn = None

    # ── D-120 (council 4, m06/m25): warm state across a same-day restart ──────────
    # Each restart on 19 Oct rebuilt the regime (10 min WARMING, empty VWAP/percentiles) and emptied the
    # 1-Hz price histories (the 30-min trend and the 12-min spot range): with the regime gate live that
    # is 10-27 min of blindness per restart. The state is pickled every WARM_SAVE_S and restored if the
    # file is from today and younger than WARM_MAX_AGE_S. The domino's scales are deliberately NOT
    # restored (instrument ids can change on a restart); they re-learn in a few minutes.
    def _warm_path(self, day):
        return os.path.join(config.PAPER_DIR, f"warm_{day}.pkl")

    def _summit_accounts(self):
        return {conductor_mod.BOOK: getattr(self, "conductor", None),
                **getattr(self, "shadow_conductors", {})}

    def _summit_warm(self):
        # Entries use contract keys. Only the peer basket depends on numeric row ids.
        return dict(day=self.day, registry=getattr(self, "key", {}),
                    tape=getattr(self, "summit_entry", None), peers=getattr(self, "summit_peers", None),
                    chain=getattr(self, "summit_chain", None),
                    accounts={name: (c.features, c._entry_notes, c._entry_review)
                              for name,c in self._summit_accounts().items() if hasattr(c, "_entry_notes")})

    def _restore_summit(self, st):
        if not st or st.get("day") != self.day:
            return
        for key, attr in (("tape","summit_entry"), ("chain","summit_chain"), ("peers","summit_peers")):
            current = getattr(self, attr, None)
            if key == "peers" and st.get("registry") != getattr(self, "key", {}):
                continue
            if current is not None and isinstance(st.get(key), type(current)):
                setattr(self, attr, st[key])
        for name, c in self._summit_accounts().items():
            row = st.get("accounts", {}).get(name)
            if row and hasattr(c, "_entry_notes") and c.features == row[0]:
                c._entry_notes, c._entry_review = row[1:]

    @staticmethod
    def _write_warm(path, state, tape):
        import pickle
        try:
            tmp = path + ".tmp"
            with open(tmp, "wb") as f:
                f.write(state)
                if tape is not None:
                    # Separate records bound each serialization pass. Atomic
                    # rename publishes all frames together with their metadata.
                    pickle.dump((tape.last, tape.times, len(tape.frames)), f, protocol=5)
                    for item in tape.frames.items():
                        pickle.dump(item, f, protocol=5)
                    f.flush()
                    os.fsync(f.fileno())
            fsutil.replace(tmp, path)
        except Exception:
            log("warm checkpoint write failed: " + traceback.format_exc().strip().splitlines()[-1])

    @staticmethod
    def _read_warm(path):
        import pickle
        with open(path, "rb") as f:
            st = pickle.load(f)
            if st.get("extra_frames"):
                from .engine.summit_entry import EntryTape
                tape = EntryTape()
                tape.last, tape.times, count = pickle.load(f)
                tape.frames = dict(pickle.load(f) for _ in range(count))
                st["summit_v2"]["tape"] = tape
            return st

    def _save_warm(self):
        import pickle
        try:
            writer = getattr(self, "_warm_writer", None)
            if writer is not None and writer.is_alive():
                return
            st = {"t": self.now_s, "regime": self.regime, "fut_hist": list(self.fut_hist),
                  "summit_clock": getattr(self, "summit_clock", None),
                  "summit_v2": self._summit_warm(),
                  "spot_hist": list(self.spot_hist), "day_hi": self._day_hi, "day_lo": self._day_lo,
                  "impulse": self.impulse.dump(),
                  "fspot_hist": list(self.fspot_hist), "impulse_f": self.impulse_f.dump(),
                  "basis_f": list(self._basis_f), "basis_med": self._basis_med,
                  "day_state": self.day_state.dump() if self.day_state is not None else None}
            path = self._warm_path(self.day)
            tape = st["summit_v2"].pop("tape", None)
            if tape is None:
                self._write_warm(path, pickle.dumps(st, protocol=5), None)
            else:
                st["extra_frames"] = True
                # Freeze mutable session state before the step advances. The
                # additional market history and disk I/O stay off the step.
                self._warm_writer = threading.Thread(name="EntryCheckpoint", daemon=True,
                    target=self._write_warm, args=(path, pickle.dumps(st, protocol=5), tape.checkpoint()))
                self._warm_writer.start()
        except Exception:
            if self.now_s - getattr(self, "_warm_err", 0) > 300:
                self._warm_err = self.now_s
                log("warm state save: " + traceback.format_exc().strip().splitlines()[-1])

    def _finish_checkpoints(self):
        """Bounded wait at clean shutdown only. Never race an earlier file swap."""
        for name in ("_summit_saver", "_warm_writer"):
            previous = getattr(self, name, None)
            if previous is not None:
                previous.join(timeout=5)
                if previous.is_alive():
                    log(f"stop: {name} still busy, retained previous checkpoint")
                    continue
            if name == "_summit_saver":
                tape = getattr(self, "summit_tape", None)
                if tape is not None and tape.k >= 0 and not tape.save(summit_mod.folder()):
                    log("stop: final Summit range or history save failed")
            elif not self.day_is_over():
                self._save_warm()
                writer = getattr(self, "_warm_writer", None)
                if writer is not None:
                    writer.join(timeout=5)
                    if writer.is_alive():
                        log("stop: final warm checkpoint still pending")

    def _restore_warm(self, day):
        path = self._warm_path(day)
        if self.mode != "live" or not os.path.exists(path):
            return
        try:
            st = self._read_warm(path)
            age = time.time() - float(st.get("t") or 0)
            if not 0 <= age <= getattr(config, "WARM_MAX_AGE_S", 1800):
                log(f"warm state {age:.0f} s old — not restored")
                return
            self._restore_summit(st.get("summit_v2"))
            self.regime = st["regime"]
            if getattr(self, "summit_clock", None) is not None and st.get("summit_clock") is not None:
                self.summit_clock = st["summit_clock"]
            self.regime.after_gap()              # the restart itself is a gap: its 5-min windows re-check
            self.fut_hist = deque(st.get("fut_hist") or [])
            self.spot_hist = deque(st.get("spot_hist") or [])
            if st.get("impulse"):
                self.impulse = ImpulseWindow.load(st["impulse"], config.PB_WINDOW_S)
                self._pb_view = self.impulse.view()
            if st.get("day_state") and st["day_state"].get("day") == day:
                self.day_state = DayState.load(st["day_state"])
            if st.get("impulse_f"):
                self.fspot_hist = deque(st.get("fspot_hist") or [])
                self.impulse_f = ImpulseWindow.load(st["impulse_f"], config.PB_WINDOW_S)
                self._pb_view_f = self.impulse_f.view()
                self._basis_f = _BasisWindow(st.get("basis_f") or [])
                self._basis_med = st.get("basis_med")
            self._day_hi, self._day_lo = st.get("day_hi"), st.get("day_lo")
            self._hist_cols = None
            self.ev("SYSTEM", f"restart: regime and price histories restored ({age:.0f} s old)")
        except Exception:
            log("warm state restore: " + traceback.format_exc().strip().splitlines()[-1])

    def end_day(self, force=False):
        """Close the day: books, trades, levels, the day's record, then the learning step.
        15 Nov (review): the day is marked done only AFTER its record is on disk. It used to be marked first, so one
        failed save or record (a locked file) was never retried and the day's record could be lost. Every part of the
        close is idempotent, so a failure is retried: END_DAY_TRIES attempts, END_DAY_RETRY_S apart (force: now)."""
        if not self.books or getattr(self, "_learned", "") == self.day:
            return
        k, now = getattr(self, "_end_try", None), time.monotonic()
        n = 1
        if k and k[0] == self.day:
            if k[1] >= END_DAY_TRIES or (now < k[2] and not force):
                return
            n = k[1] + 1
        self._end_try = (self.day, n, now + END_DAY_RETRY_S)
        self._safe("account logs", lambda: self._account_logs(False))
        try:
            paper.save_books(self.books, self.day, full=True)    # 10 Nov: the day's last file never comes from the cache
            paper.write_trades_csv(self.books[self.champion], self.day)
            save_day(self.day_state)                 # D-141: tomorrow's prior-day levels
            self._safe("strike levels save", lambda: sl_mod.save_day(getattr(self, "strike_lv", None)))
            self.ledger.close()                      # unresolved candidates are written before learning reads them
            if getattr(self, "missed", None) is not None:   # 7 Nov: every missed-signal episode is written
                self._safe("missed close", self.missed.close)
            learning.record_day(self.day, self.books)   # always: the day's record must never be lost
        except Exception:
            last = n >= END_DAY_TRIES
            log(f"END OF DAY {self.day}: attempt {n} of {END_DAY_TRIES} failed; "
                + ("the day is NOT recorded. Run `py -3.13 run_apex.py learn` once the cause is fixed"
                   if last else f"it is retried in {END_DAY_RETRY_S:.0f} s") + "\n" + traceback.format_exc())
            if last:
                self.ev("SYSTEM", f"day {self.day} could not be closed and recorded after {n} attempts: see the engine log")
            return
        self._learned = self.day                     # the record is on disk: never repeated
        self._safe("agree count", lambda: threading.Thread(                  # 10 Dec: today's trades into the agreement count
            target=lambda d=self.day: __import__("apex.engine.agree", fromlist=["update"]).update(
                os.path.join(config.DATA_DIR, "paper"), os.path.join(config.LEARN_DIR, "agree.json"), upto=d),
            name="agree-count", daemon=True).start())
        if learning.already_learned(self.day):
            log(f"day {self.day} was already learned — recorded, decisions not repeated")
            return
        s = learning.learn(self.day)
        self.ev("LEARN", f"{self.day}: champion next session {s['champion']}, gates "
                         f"{', '.join(s['gates']) or 'none'}, status {s.get('status')}")
        if s.get("log") and s["log"][-1].get("day") == self.day:
            audio.play("learn")
        log(f"day {self.day} closed and learned")

    def ev(self, kind, text):
        e = {"t": self.now_dt.strftime("%H:%M:%S") if hasattr(self, "now_dt") else "", "k": kind, "x": text}
        self.events.appendleft(e)
        if self.day:                             # C-34: the event tape survives a restart
            _append_jsonl(os.path.join(config.PAPER_DIR, f"events_{self.day}.jsonl"),
                          dict(e, mkt_t=getattr(self, "now_s", None)))

    # ── main step ──────────────────────────────────────────────────────────
    def step(self):
        self._lap_t = time.perf_counter()
        now_ns = self.t.now_ns()
        self._shadow24_time = now_ns
        now_s = now_ns / 1e9
        self.now_s = now_s
        self.now_dt = datetime.fromtimestamp(now_s, config.IST)
        MKT["dt"] = self.now_dt
        day = self.now_dt.date().isoformat()
        if self.day is None:
            f = getattr(self, "_start_fail", None)
            if f and f[0] == day and time.monotonic() < f[1]:
                raise DayNotStarted(f[2])                # the last start failed: wait, do not trade, do not beat
            self.start_day(day)
        elif day != self.day:
            self.end_day()
            self.start_day(day)
        elif config.hm(self.now_dt) >= config.mins(config.MARKET_CLOSE) + 1:   # F&O close (15:45 from 7 Dec 2026)
            self.end_day()

        self._lap("day")
        snap = self.t.snapshot()
        dt = now_s - self.m.now if self.m.now else 0.1
        self.m.push(snap, now_s)
        if dt > 0:
            self.flow.update(self.m, dt)
        spot = self.px(self.spot_id)
        fut = self.px(self.fut_id)
        if not np.isfinite(fut):
            fut = spot
        self._spot_guard(now_s, spot, fut, snap)          # D-132: every step, before anything reads the index
        if getattr(self, "summit_clock", None) is not None and in_session(self.now_dt):
            recv = float(snap["recv_ns"][self.spot_id])*1e-9 if self.spot_id is not None else None
            self._safe("summit clock", lambda: self.summit_clock.observe(
                now_s, recv, None if self._spot_bad else float(spot)))
        self._lap("market")
        if now_s - self.last_greeks >= 0.25:
            self.last_greeks = now_s
            self.compute_greeks(spot, fut)
        self._lap("greeks")
        if now_s - self.last_1hz >= 1.0:
            one_start = self._phase_clock() if self.mode == "live" else None
            self.last_1hz = now_s
            self.iv_hist.append((now_s, self.atm_iv))
            if getattr(self, "weather", None) is not None:        # 7 Nov (stage 2): heavyweights and VIX, 1 Hz
                self._safe("weather feed", lambda: self._weather_feed(now_s, snap), None)
            if getattr(self, "gen2", None) is not None and in_session(self.now_dt):   # 9 Nov: 1 Hz, observer of the tape
                self._safe("gen2", lambda: self._gen2_feed(now_s, snap), None)
            if getattr(self, "avwap", None) is not None and in_session(self.now_dt):  # 5 Dec: the future's minute bars
                self._safe("avwap", lambda: self._avwap_feed(now_s, snap), None)
            if getattr(self, "gen3", None) is not None and in_session(self.now_dt):   # 10 Nov: 1 Hz, observer
                self._safe("gen3", lambda: self._gen3_feed(now_s, snap), None)
            fixes = config.live_fixes(self.day)
            pre_open = fixes and self._pre_open_px(float(spot))            # 24 Dec: before 09:15's own first price the feed still holds
            if np.isfinite(spot) and in_session(self.now_dt) and not pre_open and self._spot_age(snap) <= config.SPOT_STALE_S:
                if not (fixes and self._still_learning(now_s, float(spot), float(fut))):
                    self._release_spot(now_s)                     # 24 Dec: the opening seconds held back, now proven good
                    self._add_spot(now_s, float(spot))
                self._pb_view = self.impulse.view(now_s)
                while self.spot_hist and now_s - self.spot_hist[0][0] > config.SPOT_DC_S + 5:
                    self.spot_hist.popleft()
            elif fixes and self._spot_bad and not pre_open and self.spot_id is not None and np.isfinite(spot) and np.isfinite(fut) and in_session(self.now_dt):
                rn = int(snap["recv_ns"][self.spot_id])
                self._hold_spot(now_s, float(spot), float(fut), now_s - rn / 1e9 if rn > 0 else 9e9)
            if np.isfinite(fut) and in_session(self.now_dt):   # D-114/D-115: 35 min of 1-Hz in-session futures (mid)
                self.fut_hist.append((now_s, float(fut)))
                while self.fut_hist and now_s - self.fut_hist[0][0] > 2100:
                    self.fut_hist.popleft()
            if self._fwd_on:
                self._safe("forward history", lambda: self._feed_fwd(now_s, spot, snap))
            self._edge = self._safe("edge snapshot", lambda: edge_mod.snapshot(self, snap, spot, fut), {})   # D-136
            if getattr(self, "quant", None) is not None and in_session(self.now_dt):   # 5 Nov: display only
                self._safe("quant view", lambda: self.quant.step(self, snap))
            self._hist_cols = None                               # T02: the 1-Hz histories changed
            oi = snap["oi"]
            self.oi_hist.append((now_s, {it["id"]: float(oi[it["id"]])
                                         for it in self.items if it["kind"] in ("opt", "fut", "sfut")}))
            if one_start is not None:
                self._one_cpu = self._phase_clock(one_start)
        self._lap("one-hz")
        self.pressure.refresh(self.t, spot)
        self.update_gex(fut)
        self._lap("pressure-gex")
        fid = self.fut_id if self.fut_id is not None else self.spot_id
        rn = int(snap["recv_ns"][fid]) if fid is not None else 0
        fut_age = (now_ns - rn) / 1e9 if rn else None
        fpx0 = float(snap["ltp"][fid]) if fid is not None and snap["ltp"][fid] > 0 else (float(fut) if np.isfinite(fut) else None)
        if fpx0 and in_session(self.now_dt):
            fh = float(snap["high"][fid]) if (fid is not None and snap["high"][fid] > 0) else fpx0
            fl = float(snap["low"][fid]) if (fid is not None and snap["low"][fid] > 0) else fpx0
            self._day_hi = max(self._day_hi if self._day_hi is not None else fh, fh, fpx0)
            self._day_lo = min(self._day_lo if self._day_lo is not None else fl, fl, fpx0)
        step_gap = (now_s - self._last_step_s) if self._last_step_s else 0.0
        self._last_step_s = now_s
        self.step_gap = step_gap
        rmax = int(snap["recv_ns"].max()) if len(snap) else 0
        feed_age = (now_ns - rmax) / 1e9 if rmax else None          # D-097: newest quote on ANY row
        self.feed_age = feed_age
        self.guard.update(now_s, int(self.t.c("feed_state")), fut_age, in_session(self.now_dt), fpx0,
                          step_gap=step_gap, feed_age_s=feed_age)
        if self.guard.on != self._gap_on:
            self._gap_on = self.guard.on
            gv = self.guard.view(now_s)
            if self.guard.on:
                self.ev("GAP", f"data gap: {gv['why']} — entries paused until {RESUME_S:.0f} s of fresh data")
            elif self.guard.gaps:
                st, en, why = self.guard.gaps[-1]
                self.ev("GAP", f"data back after {en - st:.0f} s ({why}); entries resume")
                self.regime.after_gap()          # its 5-min windows must not span the jump
        self.domino.update(self.m, now_s, learn_scales=not self.guard.on)
        try:
            dm = self.domino
            fpx = float(fut) if np.isfinite(fut) else None     # D-110: the regime reads the futures MID too
            self.regime.update(now_s, fpx, float(snap["ttq"][fid]) if fid is not None else None,
                               snap["ltp"][dm.eq_ids].astype(float) if len(dm.eq_ids) else None,
                               dm.eq_w, live=not self.guard.on, in_session=in_session(self.now_dt))
        except Exception:                        # an observer: never stops the loop
            if now_s - getattr(self, "_reg_err", 0) > 60:
                self._reg_err = now_s
                log("regime: " + traceback.format_exc().strip().splitlines()[-1])
        ep_now = self.domino.episode
        if ep_now is not None and "gap" not in ep_now:
            # D-098: decided once, at birth. An episode BORN while the guard is on (inside a gap or its
            # 20-s resume window, when a 15-s change can still span the hole) is never tradeable. One
            # that began on clean data stays tradeable after a later gap has lifted: its onset was real.
            # The old rule tainted any episode a gap touched — 52.7 % of the 19 Oct window, and the
            # 09:55 and 10:30 triggers were lost to it.
            ep_now["gap"] = bool(self.guard.on)
        dom = self.domino.state
        ep = self.domino.episode
        if ep is not None and ep.get("iv0") is None and self.atm_iv:
            ep["iv0"] = self.atm_iv
        if ep is not None and ep.get("iv0_interp") is None and self.atm_iv_interp:
            ep["iv0_interp"] = self.atm_iv_interp     # O-1 observer only: the trigger reads iv0
        K_up, K_dn = self.coherence()
        d = dom.get("dir", 1)
        self._lap("guard-domino-regime")
        self._safe("straddle", lambda: self.straddle.update(self.m, snap, self.key, getattr(self, "atm", None),
                                                            self.w0, now_s))
        try:
            self.update_watch(snap, now_s, float(fut) if np.isfinite(fut) else None)
            if (self.guard.on or self.guard.settling(now_s) > 0) and self.watch.spike:
                self.tainted_spikes.add(int(self.watch.spike["id"]))
        except Exception:                        # the watch is an observer: never let it stop the loop
            if now_s - self._watch_err > 60:
                self._watch_err = now_s
                log("straddle watch: " + traceback.format_exc().strip().splitlines()[-1])
        self._safe("bank", lambda: self.bank.update(self.m, self.bn_id, now_s, self.domino.episode_view(now_s)))
        self._safe("lag", lambda: self.lag.update(ep))
        self._safe("force", lambda: self.force.update(self.m, self.flow, self.fut_id, spot, self.pressure,
                                                      K_up if d > 0 else K_dn, now_s))
        self._lap("observers")
        if not np.isfinite(fut):
            # 15 Nov (review): with neither a futures nor an index price the normal step cannot run: there is no
            # forward, no signal and no context for the older books. That was silent; it is said while it lasts.
            # 15 Nov (docs/63 section 2.4): a held OPTION may still be quoted, so the champion-family books that hold a
            # position still run the rules that need no forward (_risk_step). Older books wait for data, as before.
            if in_session(self.now_dt) and now_s - getattr(self, "_noprice_t", -1e9) >= NO_PRICE_SAY_S:
                self._noprice_t = now_s
                held = [n for n, b in self.books.items() if b.pos]
                msg = ("no futures and no index price: no entry and no forward-based exit. Champion-family positions "
                       "keep their premium stop, hold clock and forced flat on the option's own quote; an account leaves a "
                       "filler's trade at the option's own quote; other books wait") + (
                    f"; {len(held)} open position(s) ({', '.join(held[:6])}{' ...' if len(held) > 6 else ''})"
                    if held else "")
                self.ev("DATA", msg)
                log(msg)
            # The normal context below will not be rebuilt. Do not reuse its
            # previously fresh bid, peer readings or commentary during a gap.
            self.ctx = {"now_s": now_s, "now_dt": self.now_dt, "spot": None, "fut": None,
                        "blackout": self.guard.view(now_s), "risk_only": True}
            self._safe("risk step", lambda: self._risk_step(now_s, snap))
            return
        spot_rng = self._spot_range()
        spot_age = self._spot_age(snap)
        if spot_age is not None and spot_age > 86400 and not self._spot_bad:
            spot_age = None                                   # never received: unknown, not "a day old"
        self.ctx = ctx = {
            "now_s": now_s, "now_dt": self.now_dt, "fut": float(fut), "spot": float(spot) if (np.isfinite(spot) and not self._spot_bad) else None,
            "fut_mid": self._fut_mid(snap, fut), "entry_snap": snap,
            "domino": dom, "episode": self.domino.episode_view(now_s), "w0": self.w0,
            "options": self.option_rows(snap), "advisors": {}, "K_up": K_up, "K_dn": K_dn,
            "iv_rise_since_onset": (self.atm_iv - ep["iv0"]) * 100 if (ep and ep.get("iv0") and self.atm_iv) else None,
            "iv_rise_interp": ((self.atm_iv_interp - ep["iv0_interp"]) * 100     # O-1 observer, never a decision
                               if (ep and ep.get("iv0_interp") and self.atm_iv_interp) else None),
            "blackout": self.guard.view(now_s), "fut_age": fut_age, "tainted_spikes": self.tainted_spikes,
            "regime": self.regime.view(),
            "avwap": getattr(self, "avwap", None),
            "fut_r60": (float(r60) if fid is not None
                        and np.isfinite(r60 := self.m.change(self.m.ltp, 60)[fid]) else None),
            "spot_hi": spot_rng[0], "spot_lo": spot_rng[1],   # D-116: previous SPOT_DC_S range
            "spot_age": spot_age,                             # D-124: seconds since the Nifty index last arrived
            "pb": self._pb_view,                              # D-134: 45-min impulse window (pullback book)
            "day": (dict(self.day_state.view(), or_done=self.day_state.or_done(now_s), t0=self.day_state.t0)
                    if self.day_state is not None else {}),     # D-141: range mode, opening range, levels
            "day_obj": self.day_state,
            "edge": getattr(self, "_edge", {}) or {},         # D-136: data snapshot (evidence, never a decision)
            "trend30": self._fut_back(now_s, 1800, fut),      # D-114: futures move over the last 30 min
            "range5": self._fut_range(now_s, 300),            # D-115: 5-min high-low
            "range15": self._fut_range(now_s, 900, full=True),   # D-121: 15-min high-low (None until 15 min held)
            "fut_ltp": float(snap["ltp"][fid]) if fid is not None else None,   # the raw last print (D-110 keeps the mid in "fut")
            "kill": self._kill_on(),             # 5 Nov: stat at most twice a second (was every step)
            "step_gap": step_gap,                # 10 Nov: market seconds since the previous step (a stalled engine shows here)
        }
        st = getattr(self, "summit_tape", None)   # 15 Dec: the summit account's tape of the future, fed on every step
        if self.mode == "live":
            # Freeze one reading for the entire step, including every comparison.
            ctx["summit_prior"] = getattr(st, "prior", ())
        if st is not None:
            ctx["summit_tape"] = st
            self._safe("summit tape", lambda: self._summit_feed(st, now_s, snap, fut_age))
        sc_ = getattr(self, "summit_chain", None)
        if sc_ is not None:
            ctx["summit_chain"] = sc_
            self._safe("summit chain", lambda: sc_.add(now_s, ctx["options"]))
        if self._fwd_on:
            ctx["fwd_over"] = self._safe("forward view", lambda: self._fwd_view(now_s), None)
        ctx["by_id"] = {o["id"]: o for o in ctx["options"]}
        ctx["by_key"] = {o["key"]: o for o in ctx["options"]}
        if getattr(self, "summit_peers", None) is not None and in_session(self.now_dt):
            # A registry transition or broken peer must never skip the exit loop.
            # Missing peers use the existing insufficient-evidence path.
            ctx["summit_peers"] = self._safe("summit peers", lambda: self.summit_peers.update(self, snap, now_s), {})
            if getattr(self, "summit_entry", None) is not None:
                ctx["entry_fid"], ctx["entry_greeks"] = self.fut_id, self.greek
                ctx["entry_tape"] = self._safe("summit entry", lambda: self.summit_entry.update(ctx, snap, self.fut_id))
        self._lap("ctx")
        if getattr(self, "weather", None) is not None:       # 8 Nov (v3): the per-second feeds the photo needs
            self._safe("weather feed v3", lambda: self._weather_feed3(now_s, snap, ctx))
        ctx["_wx"], ctx["_books"] = getattr(self, "weather", None), self.books   # 9 Nov (photo v4): histories, the books
        ctx["gen3"] = getattr(self, "gen3", None)                                # 10 Nov (docs/38 s7)
        ctx["pred"] = getattr(self, "pred", None)                                # 10 Nov (docs/41): forecast shadows
        if ctx["pred"] is not None and in_session(self.now_dt) and int(now_s) != self._pred_sec:
            self._pred_sec = int(now_s)                                          # once per second, observer
            self._safe("pred", lambda: self._pred_feed(now_s, snap, ctx), None)
        ctx["gen2"] = getattr(self, "gen2", None)                                # 9 Nov (docs/37): second-generation signals
        # 10 Nov (photo v5): what the engine knows about itself, for the photograph only (no decision reads it)
        ctx["_eng"] = {"spot_id": self.spot_id, "atm": getattr(self, "atm", None), "perf": getattr(self, "perf", None),
                       "feed_age": getattr(self, "feed_age", None), "pool_cutoff": self._pool_cutoff()}
        if ctx["_wx"] is not None:
            self._safe("weather tick v5", lambda: weather5.tick(ctx["_wx"], now_s, ctx["_eng"]["atm"]))
        ctx["weather"] = (self._safe("weather base", lambda: self.weather.base(now_s), {})   # 7 Nov (stage 2)
                          if getattr(self, "weather", None) is not None else {})
        if self._ohist_on:
            self._safe("option history", lambda: self._feed_ohist(snap, ctx), None)
        self._safe("frozen tape", lambda: self._frozen_tape(snap), None)
        # C-07: from here on ctx exists, so nothing may stop run_books (the exits) from running
        ctx["book_state"] = self._safe("book_state", self.book_state, {})
        ctx["straddle_watch"] = self._safe("straddle watch view", lambda: self.watch.view(series=False), {})
        if getattr(self, "strike_lv", None) is not None and now_s - self._sl_last >= 1.0:
            self._sl_last = now_s
            self._safe("strike levels", lambda: self._strike_levels(ctx))
        ctx["strike_lv"] = getattr(self, "strike_lv", None)
        self._safe("straddle watch events", self._drain_watch_events)
        if ctx["episode"]:
            ctx["advisors"] = self._safe("advise", lambda: self.advise(ctx, ctx["episode"]["dir"]), {})
        self.advisors = ctx["advisors"]
        # 8 Nov (docs/27 item 61): every advisor's verdict for BOTH directions, once a second, for the photograph
        if now_s - self._adv_t >= 1.0 and ctx["options"]:
            self._adv_t = now_s
            self._adv_dir = {1: self._safe("advise up", lambda: self.advise(ctx, 1), {}),
                             -1: self._safe("advise dn", lambda: self.advise(ctx, -1), {})}
        ctx["advisors_dir"] = self._adv_dir
        ctx["fires"] = {"prev": self._fires_prev, "cur": {}}     # item 67: books firing this step and the last
        self._fires_prev = ctx["fires"]["cur"]
        self._safe("maybe_arm", lambda: self.maybe_arm(ctx))
        self._lap("pre-books")
        books_start = self._phase_clock() if self.mode == "live" else None
        self.run_books(ctx)
        if books_start is not None:
            self._books_cpu = self._phase_clock(books_start)
        self._trigger_stats = ctx.pop("_step_cache", {}).get("counts", (0, 0))
        self._lap("books")
        try:
            self.ledger.update(ctx, self.books[self.champion], getattr(self, "last_reason", ""), ctx["regime"])
        except Exception:
            if now_s - getattr(self, "_led_err", 0) > 60:
                self._led_err = now_s
                log("ledger: " + traceback.format_exc().strip().splitlines()[-1])
        if self.eplog:
            self._safe("episode log", lambda: self.eplog.update(ctx, self))
        if self.ideas is not None:                 # 29 Oct: after the books, observers only
            self._safe("ideas", lambda: self.ideas.step(self, ctx, snap))
        self._lap("post-books")

    def _risk_step(self, now_s, snap):
        """15 Nov (owner: "Yes, start"; docs/63 section 2.4, docs/64): the exits that need no underlying price.

        Called only from the step's "no futures and no index price" branch. The normal step cannot run there, but a
        held option may still be quoted. For every champion-family (council) book that holds a position or waits for a
        fill, its own adapter is stepped on a minimal context: the strategy's premium stop and hold clock run without
        a forward (c20_9x "l2"), the adapter forces flat at 15:00 / 15:20, and an exit already requested is filled by
        the usual rule (a clock exit at once; a price exit after at most EXIT_DEFER_MAX_S, tagged stale_exit in a
        blackout). The Conductor accounts then follow their owner book. Nothing can be BOUGHT: this runs only while
        the data guard is in blackout, and the adapter refuses every buy in a blackout. True if a book changed."""
        if not self.guard.on:
            return False                                 # never outside a blackout: no entry is possible in here
        held = [(n, b) for n, b in self.books.items()
                if b.p.get("council") and (b.pos or b.ctl.get("pending_entry"))]
        accts = [n for n, b in self.books.items() if b.p.get("conductor") and (b.pos or b.ctl.get("owner"))]
        if not held and not accts:
            return False
        opts = self.option_rows(snap)
        ctx = {"now_s": now_s, "now_dt": self.now_dt, "fut": None, "fut_mid": None, "spot": None, "w0": self.w0,
               "options": opts, "by_key": {o["key"]: o for o in opts}, "by_id": {o["id"]: o for o in opts},
               "blackout": self.guard.view(now_s), "kill": self._kill_on(), "fut_age": None, "episode": None,
               "advisors": {}, "risk_only": True, "entry_snap": snap}
        self.ctx = ctx
        changed = False
        for name, b in held:
            try:
                changed = self._council(name, b, ctx) or changed
            except Exception:
                self._fault(f"risk council {name}")
        if self.conductor is not None and accts:
            try:
                changed = self._conductor_step(ctx) or changed
            except Exception:
                self._fault("risk conductor")
            for sn, sc in (getattr(self, "shadow_conductors", None) or {}).items():
                try:
                    changed = (sc.step(self.books[sn], self.books, ctx) is not None) or changed
                except Exception:
                    self._fault(f"risk conductor {sn}")
        if "_lead_push" in ctx:
            self._publish_lead_cycle(ctx)
        if changed:
            paper.save_books_async(self.books, self.day)
        return changed

    def _strike_levels(self, ctx):
        """27 Oct: feed every fresh option print to the per-strike levels; tape the breaks of near-ATM strikes and of
        any contract a book holds. Evidence only."""
        if not in_session(self.now_dt):
            return
        now_s, hm, sp = ctx["now_s"], config.hm(self.now_dt), ctx.get("spot")
        held = {}
        for name, b in (self.books or {}).items():
            if b.pos:
                held.setdefault(b.pos["key"], []).append(b)
        for o in ctx["options"]:
            if not o.get("ltp") or o.get("age", 9e9) > 5.0:
                continue
            for e in self.strike_lv.add(now_s, o["key"], float(o["ltp"]), hm):
                rec = dict(e, time=self.now_dt.strftime("%H:%M:%S"), strike=o.get("strike"), rr=o.get("rr"))
                if (sp and abs(float(o["strike"]) - sp) <= 150) or o["key"] in held:
                    _append_jsonl(os.path.join(config.PAPER_DIR, f"strikes_{self.day}.jsonl"), rec)
                for b in held.get(o["key"], []):
                    br = b.pos.setdefault("sr_breaks", [])
                    if len(br) < 12:
                        br.append([rec["time"], e["dir"], e["label"], e["level"]])

    def _drain_watch_events(self):
        for kind, text in self.watch.drain_events():
            self.ev(kind, text)                  # 2 Nov: tape only — a spike is not a trade, so no sound

    def book_state(self):
        """Opposing-side classes for every hero contract (used by the book exit and the book advisor).
        C-12: we only BUY, and a bought contract profits when its own price rises, so the opposing
        side is always the asks: Flow.side(i, +1) for CE and PE alike."""
        out = {}
        for i, rr, _ in self.heroes():
            cq, co, imb = self.flow.side(i, +1)
            out[i] = {"opp_q": cq, "opp_o": co, "imb": imb, "lead": float(self.flow.lead[i]), "side_fix": 1}
        return out

    def maybe_arm(self, ctx):
        """The 'look up' chime: every corner of the Triangle past 80 %, once per episode."""
        ep, dom = ctx.get("episode"), ctx.get("domino") or {}
        champ = self.books.get(self.champion)
        if not ep or not champ or champ.pos or ep["id"] == getattr(self, "armed_ep", None):
            return
        if champ.p.get("spot_dc") or champ.p.get("fade_switch"):
            return                                   # D-124: the Triangle is the domino books' setup, not this champion's
        hmn = config.hm(ctx["now_dt"])
        if hmn < config.mins(config.SUPPRESS_UNTIL) or hmn >= config.mins(config.last_entry(ctx["now_dt"])):
            return                                  # the trigger itself can't fire here either
        d = ep["dir"]
        push = (dom.get("z", 0.0) * d) / champ.p["m_star"]
        crowd = (dom.get("S_up", 0.0) if d > 0 else dom.get("S_dn", 0.0)) / champ.p["s_star"]
        late = self.lateness(ctx)
        if push >= 0.8 and crowd >= 0.8 and late is not None and late < 0.8:
            self.armed_ep = ep["id"]             # 2 Nov: tape only — arming is not a trade, so no sound
            self.ev("ARMED", f"Triangle closing: push {push:.0%}, together {crowd:.0%}, "
                             f"{(1 - late):.0%} room left — {'CE' if d > 0 else 'PE'} side")

    def px(self, i):
        if i is None:
            return np.nan
        return float(self.m.ltp[i, self.m.k])

    # ── Greeks ─────────────────────────────────────────────────────────────
    def _greek_plan(self):
        """Per-registry cache of the option rows by expiry (ids, strikes, rights) — the same lists
        compute_greeks built on every call. Rebuilt when the registry version changes."""
        key = (self.reg_version, self.w0, self.w1, id(self.opts))
        plan = getattr(self, "_gplan", None)
        if plan is not None and plan["key"] == key:
            return plan
        plan = {"key": key, "exps": []}
        for exp in (self.w0, self.w1):
            rows = [it for it in self.opts if it["expiry"] == exp]
            if not rows:
                continue
            ids = np.array([it["id"] for it in rows])
            K = np.array([it["strike"] for it in rows])
            is_call = np.array([it["right"] == "call" for it in rows])
            strikes = sorted(set(K))
            # one CE and one PE row per strike (the registry keys are unique): the per-strike nanmean of a
            # single value is that value, so the mean step reduces to a gather (fallback below if not unique)
            unique = len({(float(k), bool(c)) for k, c in zip(K, is_call)}) == len(K)
            pos = {(float(k), bool(c)): j for j, (k, c) in enumerate(zip(K, is_call))}
            ce_j = np.array([pos.get((float(k), True), -1) for k in strikes])
            pe_j = np.array([pos.get((float(k), False), -1) for k in strikes])
            strike_array = np.asarray(strikes, float)
            plan["exps"].append({"exp": exp, "ids": ids, "K": K, "is_call": is_call, "strikes": strikes,
                                 "strike_array": strike_array, "paired": (ce_j >= 0).all() and (pe_j >= 0).all(),
                                 "finite_strikes": K.dtype.kind in "iu" or (K.dtype == float and np.isfinite(K).all()),
                                 "unique": unique, "ce_j": ce_j, "pe_j": pe_j, "ids_int": [int(i) for i in ids]})
        if plan["exps"]:
            plan["K"] = np.concatenate([ex["K"] for ex in plan["exps"]]).astype(float)
            plan["is_call"] = np.concatenate([ex["is_call"] for ex in plan["exps"]])
        self._gplan = plan
        return plan

    def compute_greeks(self, spot, fut):
        self.atm_iv = getattr(self, "atm_iv", None)
        ref = forward_ref(spot, self.px(self.fut_id), self._spot_bad)   # 15 Nov: never an index print the guard rejected
        if not np.isfinite(ref):
            return
        snap = self.m.snap
        now_ns = self.t.now_ns()
        parts = []
        plan = self._greek_plan()
        for ex in plan["exps"]:
            exp, ids, K, is_call, strikes = ex["exp"], ex["ids"], ex["K"], ex["is_call"], ex["strikes"]
            bid, ask, ltp = snap["bid"][ids], snap["ask"][ids], snap["ltp"][ids]
            mid = np.where((bid > 0) & (ask > 0) & (ask >= bid), (bid + ask) / 2, ltp)
            # D-102: a leg whose quote has not updated for IV_LEG_MAX_AGE_S is left out of the forward
            # and IV. On 19 Oct the frozen call legs pushed the parity forward +29 pts (up to +112,
            # inside the 150-pt sanity bound) and ATM IV +6 vol pts (up to +18) for 95 minutes.
            rn = snap["recv_ns"][ids].astype(np.int64, copy=False)
            fresh = (rn > 0) & ((now_ns - rn) / 1e9 <= config.IV_LEG_MAX_AGE_S)
            mid = np.where((mid > 0) & fresh, mid, np.nan)
            if ex["unique"] and ex["paired"]:
                ce, pe = mid[ex["ce_j"]], mid[ex["pe_j"]]
            elif ex["unique"]:
                ce = np.where(ex["ce_j"] >= 0, mid[ex["ce_j"]], np.nan)
                pe = np.where(ex["pe_j"] >= 0, mid[ex["pe_j"]], np.nan)
            else:
                ce = [np.nanmean(mid[(K == k) & is_call]) if ((K == k) & is_call).any() else np.nan for k in strikes]
                pe = [np.nanmean(mid[(K == k) & ~is_call]) if ((K == k) & ~is_call).any() else np.nan for k in strikes]
            F = greeks.synthetic_forward(ex["strike_array"], ce, pe, ref)
            T = greeks.years_to_expiry(exp, self.now_dt)
            parts.append((ex, mid, F, T))
        if not parts:
            return
        # one IV solve and one Greeks pass for both expiries (per-row F and T; elementwise, so identical)
        mid_all = parts[0][1] if len(parts) == 1 else np.concatenate([p[1] for p in parts])
        K_all, call_all = plan["K"], plan["is_call"]
        F_all, T_all = np.empty(len(mid_all)), np.empty(len(mid_all))
        j0 = 0
        for _, mid, F, T in parts:
            F_all[j0:j0 + len(mid)] = F
            T_all[j0:j0 + len(mid)] = T
            j0 += len(mid)
        iv_all = greeks.implied_vol(mid_all, F_all, K_all, T_all, call_all)
        g = greeks.greeks(F_all, K_all, T_all, iv_all, call_all)
        ivl, dl, tl, vl, gl = (iv_all * 100).tolist(), g["delta"].tolist(), g["theta_min"].tolist(), g["vega"].tolist(), g["gamma"].tolist()
        isf, rnd = math.isfinite, round
        greek = self.greek
        j0 = 0
        for ex, mid, F, T in parts:
            n = len(mid)
            for j, i in enumerate(ex["ids_int"], j0):
                iv_v = rnd(ivl[j], 2) if isf(ivl[j]) else None
                dl_v = rnd(dl[j], 3) if isf(dl[j]) else None
                tl_v = rnd(tl[j], 4) if isf(tl[j]) else None
                vl_v = rnd(vl[j], 2) if isf(vl[j]) else None
                gl_v = rnd(gl[j], 5) if isf(gl[j]) else None
                cur = greek.get(i)
                if cur is None or cur["iv"] != iv_v or cur["delta"] != dl_v or cur["theta_min"] != tl_v or cur["vega"] != vl_v or cur["gamma"] != gl_v:
                    greek[i] = {"iv": iv_v, "delta": dl_v, "theta_min": tl_v, "vega": vl_v, "gamma": gl_v}
            if ex["exp"] == self.w0:
                K, strikes = ex["K"], ex["strikes"]
                iv = iv_all[j0:j0 + n]
                # argmin keeps the first (lower) strike on a tie. Preserve the
                # original scalar comparison for nonstandard registry values.
                if ex["finite_strikes"]:
                    atm = strikes[np.abs(ex["strike_array"] - F).argmin()]
                else:
                    atm = min(strikes, key=lambda k: abs(k - F))
                sel = (K == atm)
                v = iv[sel]
                v = v[np.isfinite(v)]
                self.atm_iv = float(v.mean()) if v.size else self.atm_iv
                self.fwd = F
                self._fwd_t = self.now_s
                self._fwd_guess = bool(F == ref)    # 25 Dec: no option pair priced it, so this is the index (or future) itself
                self.atm = atm
                # O-1 observer: IV at F, linear in strike between the bracketing strikes (CE/PE mean)
                cj, pj = (ex["ce_j"], ex["pe_j"]) if ex["unique"] else (None, None)
                self.atm_iv_interp = self._safe(
                    "atm iv interp", lambda: _interp_atm_iv(strikes, K, iv, F, cj, pj), None) or self.atm_iv_interp
            j0 += n

    def data_health(self, snap):
        """D-103 (council m28): what the eye cannot see on the board. The 19 Oct freeze showed call
        prices updating 0 % of the time while every age on the page read < 2 s. Exchange-stamp based:
          ce_live / pe_live : share of this week's options whose last trade is < 60 s old (in session)
          frozen            : hero contracts whose exchange stamp is > 300 s old (name + minutes)
          lag_s             : receive time minus exchange time on the Nifty index (feed delivery lag)."""
        now = self.now_s
        out = {"ce_live": None, "pe_live": None, "frozen": [], "lag_s": None,
               "feed_sync": int(self.t.c("feed_sync"))}       # 7 Nov (review 4.1): 1 / -1 / 0, see table.CTRL_DTYPE
        if self.mode == "live":
            for name in ("rec_state", "rec_dropped", "rec_backlog", "packet_errors"):
                out[name] = int(self.t.c(name))
            out["on_battery"] = host_perf.on_battery()       # 24 Dec: percent left, None on mains
        # Each named field of the structured snapshot creates a NumPy view.
        # Fetch the print column on first use, and keep it only for this scan.
        prints = None
        if self.spot_id is not None:
            prints = snap["ltt"]
            lt, rn = float(prints[self.spot_id]), int(snap["recv_ns"][self.spot_id])
            if lt > 1e9 and rn > 0:
                out["lag_s"] = round(rn / 1e9 - lt, 1)
        if not in_session(self.now_dt):
            return out
        live = {"CE": [0, 0], "PE": [0, 0]}
        for it in self.opts:
            if it["expiry"] != self.w0 or it.get("rr") not in live:
                continue
            if prints is None:
                prints = snap["ltt"]
            lt = float(prints[it["id"]])
            c = live[it["rr"]]
            c[1] += 1
            if lt > 1e9 and now - lt < 60:
                c[0] += 1
        out["ce_live"] = round(live["CE"][0] / live["CE"][1], 2) if live["CE"][1] else None
        out["pe_live"] = round(live["PE"][0] / live["PE"][1], 2) if live["PE"][1] else None
        for i, rr, k in self.heroes():
            if prints is None:
                prints = snap["ltt"]
            lt = float(prints[i])
            if lt > 1e9 and now - lt > config.HERO_FROZEN_S:
                out["frozen"].append(f"{int(k)} {rr} {int((now - lt) // 60)} min")
        return out

    def _health_published(self, snap):
        """Throttle full option-chain ltt scan for dashboard publishing to ~1 Hz while keeping data_health pure."""
        key = (int(self.now_s or 0.0), getattr(self, "w0", None), int(self.t.c("feed_sync")), getattr(self, "reg_version", -1))
        c = getattr(self, "_health_cache", None)
        if c is not None and c[0] == key:
            return c[1]
        res = self.data_health(snap)
        self._health_cache = (key, res)
        return res

    def _weather_feed(self, now_s, snap):
        """Stage 2: the heavyweights' last prices and VIX (with its own arrival stamp) into the photograph's histories."""
        dm = self.domino
        if dm is not None and len(dm.eq_ids):
            if self.weather.hw_g is None:
                from .universe import STOCKS
                groups = [(STOCKS.get(s) or (0, 0, 0, "", "other"))[4] for s in dm.eq_sym]
            else:
                groups = None
            self.weather.feed_hw(now_s, snap["ltp"][dm.eq_ids].astype(float), dm.eq_w, groups)
        if dm is not None and dm.bn_fut is not None:
            self.weather.feed_bn(now_s, float(snap["ltp"][dm.bn_fut]))
        self.weather.feed_vix(float(self.t.c("vix")), int(self.t.c("vix_ns")))

    def _gen2_feed(self, now_s, snap):
        """9 Nov (docs/37): one second of the Nifty future's quote, its standing 5-level depth and the heavyweights'
        prices into the second-generation signal engine. Reads the snapshot only; a blackout restarts its windows."""
        fid = self.fut_id
        if fid is None:
            return
        dm = self.domino
        hw = (snap["ltp"][dm.eq_ids].astype(float), dm.eq_w, self.weather.hw_g) if (dm is not None and len(dm.eq_ids))             else (None, None, None)
        # 10 Nov (docs/38 O5): every input carries its own age. A live feed can hold a stale future, an old depth
        # snapshot or stale stocks; the global blackout cannot certify each of them
        now_ns = now_s * 1e9
        rn = int(snap["recv_ns"][fid])
        q_age = (now_ns - rn) / 1e9 if rn > 0 else None
        dn = int(snap["depth_ns"][fid])
        d_age = (now_ns - dn) / 1e9 if dn > 0 else None
        bq, aq = float(np.nansum(snap["bq"][fid])), float(np.nansum(snap["aq"][fid]))
        lvl = 5
        if bq <= 0 or aq <= 0 or d_age is None or d_age > self.GEN2_DEPTH_FRESH_S:
            bq, aq, lvl = float(snap["bqty"][fid]), float(snap["aqty"][fid]), 1    # no (fresh) depth packet: the best
        hw_age = None                                                               # level's size, tagged as such
        if hw[0] is not None:
            hr = snap["recv_ns"][dm.eq_ids].astype(float)
            hw_age = np.where(hr > 0, (now_ns - hr) / 1e9, np.inf).tolist()
        self.gen2.update(now_s, float(snap["bid"][fid]), float(snap["ask"][fid]), float(snap["ltp"][fid]),
                         float(snap["ttq"][fid]), bq, aq, hw[0], hw[1], hw[2], ok=not self._gap_on,
                         q_age=q_age, depth_lvl=lvl, hw_age=hw_age)

    def _panel_warning(self, flag, panel, error):
        if not getattr(self, flag, False):
            setattr(self, flag, True)
            try:
                log(f"{panel} panel: {error!r} (the panel has no reading; trading is not affected)")
            except Exception:
                pass  # A closed console must not disable another panel.

    def _avwap_feed(self, now_s, snap):
        """5 Dec: one second of the future's mid price and its cumulative volume into today's one-minute bars
        (apex/engine/avwap.py): the five-day AVWAP line on the trade card and the shadow account conductor_av."""
        fid = self.fut_id
        if fid is None or self._gap_on:
            return
        b, a = float(snap["bid"][fid]), float(snap["ask"][fid])
        px = (b + a) / 2.0 if (b > 0 and a > 0 and a >= b) else float(snap["ltp"][fid])
        probe = self._ph is not None and self.mode == "live"
        if probe:
            start = time.perf_counter()
        self.avwap.update(now_s, px, float(snap["ttq"][fid]))
        if probe:
            mark = time.perf_counter()
            self._ph_add("avwap:bars", mark - start)
        ip = getattr(self, "indpanel", None)
        if ip is not None:                               # 6 Dec: the same second into the indicator panel's bars
            ip.second(now_s, px, float(snap["ttq"][fid]), float(snap["bqty"][fid]), float(snap["aqty"][fid]))
            L = None
            if self.w0:
                from .engine import council
                L = council._DAYS.get((self.day, self.w0))      # the council's shared day, if a council book runs
            fa = float(snap["avg"][fid])
            ip.tick(now_s, L, fa if fa > 0 else None)
            if probe:
                panels = time.perf_counter()
                self._ph_add("avwap:indicator", panels - mark)
            # Hand off the three minute jobs together, before leaving this
            # call. Otherwise a newly woken writer can monopolise the GIL
            # during a following file lookup (e.g. the shadow record).
            batch = [] if getattr(self, "_minute_workers", None) is not None else None
            self._minute_batch = batch
            try:
                try:
                    self._revisit_feed(now_s, L, ip.live)
                except Exception as e:                       # a display reading must never stop the engine's second
                    self._panel_warning("_rv_warned", "premium-held-up", e)
                try:
                    self._moneymap_feed(now_s, L, ip.live)
                except Exception as e:                       # a display reading must never stop the engine's second
                    self._panel_warning("_mm_warned", "money-map", e)
                try:
                    self._sidewatch_feed(now_s, L, ip.live)
                except Exception as e:                       # a display reading must never stop the engine's second
                    self._panel_warning("_sw_warned", "side-watch", e)
                try:
                    self._memory_feed(now_s, L, ip.live)
                except Exception as e:                       # a display reading must never stop the engine's second
                    self._panel_warning("_mb_warned", "memory-break", e)
                try:
                    self._tradecard_feed(now_s, ip.live)
                except Exception as e:                       # a display reading must never stop the engine's second
                    self._panel_warning("_tc_warned", "trade card", e)
                if ip.live and now_s - getattr(self, "_shadow_t", 0.0) >= self.SHADOW_EVERY_S:
                    self._shadow_t = now_s
                    self._shadow_write()
                if ip.live and now_s - getattr(self, "_agree_t", 0.0) >= self.AGREE_EVERY_S:
                    self._agree_t = now_s
                    self._safe("agree view", lambda: self._agree_write(now_s))
            finally:
                self._minute_batch = None
                for job in batch or ():
                    try:
                        self._safe("display handoff " + job[0], lambda: self._send_minute(*job))
                    except Exception:
                        pass  # Even a broken fault logger must not skip the next job.
            if probe:
                self._ph_add("avwap:panels", time.perf_counter() - panels)

    def _start_minute_workers(self):
        if self.mode != "live" or getattr(self, "_minute_workers", None):
            return
        self._minute_workers = {}
        for name in ("premium-hold", "money-map", "side-watch"):
            try:
                self._minute_workers[name] = _MinuteWorker(name)
            except Exception:
                # Retry on demand and retain the replacement for shutdown.
                try:
                    log(f"Could not start {name} at startup. Will retry on demand.")
                except Exception:
                    pass

    def _stop_minute_workers(self, timeout=1.0):
        workers = getattr(self, "_minute_workers", None) or {}
        self._minute_workers = None  # Refuse new jobs until an explicit restart.
        for worker in workers.values():
            worker.close()
        # A second stop can wait for a previously blocked file to drain.
        pending = getattr(self, "_minute_draining", []) + list(workers.items())
        end = time.monotonic() + timeout
        self._minute_draining = [(name, worker) for name, worker in pending
                                 if not worker.join(max(0., end - time.monotonic()))]
        return [name for name, worker in self._minute_draining]

    def _send_minute(self, name, work, prefix, minute):
        # Only the engine sets a panel busy. No queuing beyond its existing
        # admission check. Failed startup or handoff must allow the next tick
        # to retry the same minute. All data preparation precedes this claim.
        batch = getattr(self, "_minute_batch", None)
        if batch is not None:
            batch.append((name, work, prefix, minute))
            return
        key, busy = prefix + "_m", prefix + "_busy"
        previous = getattr(self, key)
        setattr(self, key, minute)
        setattr(self, busy, True)
        if self.mode != "live":
            work()
            return
        try:
            if not hasattr(self, "_minute_workers"):  # Direct calls outside run().
                threading.Thread(target=work, name=name, daemon=True).start()
                return
            workers = self._minute_workers
            if workers is None:
                raise RuntimeError("minute workers stopped")
            worker = workers.get(name)
            if worker is None or not worker._thread.is_alive():
                worker = workers[name] = _MinuteWorker(name)
            worker.submit(work)
        except Exception:
            setattr(self, busy, False)
            setattr(self, key, previous)
            raise

    def _revisit_feed(self, now_s, L, write):
        """7 Dec (owner: the 25750 CE that cost more on the index's return to 25741 and then ran): once a minute, every
        option near the money against what it cost the last time the index stood here (apex/engine/revisit.py). The
        dashboard's top panel reads apex/static/live/premium_hold.json (premium_hold_<port>.json off the live port)."""
        # The worker publishes alerts before releasing busy. Drain them only
        # after that handoff, so a new list cannot arrive between read and clear.
        if L is None or not self.w0 or getattr(self, "_rv_busy", False):
            return
        rv = getattr(self, "revisit", None)
        if rv is None or rv.day != self.day or rv.expiry != self.w0:
            from .engine import revisit as rvm, indpanel as ipm
            rec = {}
            try:
                with open(os.path.join(config.LEARN_DIR, "premium_hold.json"), encoding="utf-8") as f:
                    rec = json.load(f)
            except (OSError, ValueError):
                pass
            from .engine import revprob
            rv = self.revisit = rvm.Live(self.day, self.w0, rec, revprob.Model.load(os.path.join(config.LEARN_DIR, "premium_prob.json")))
            self._rv_m = -1
            self._rv_path = os.path.join(ipm.LIVE_DIR, ipm.live_name("premium_hold"))
        for line in getattr(self, "_rv_lines", ()):               # events the worker thread found: said on the engine's thread
            self.ev("PREMIUM", line)
        if getattr(self, "_rv_lines", None):                      # 7 Dec, owner: a very loud, different sound for a growth event
            audio.play("premium")
        self._rv_lines = []
        m = int(now_s - L.t_open) // 60 - 1                   # the minute that has just closed
        if m <= self._rv_m or m < 0:
            return
        path = self._rv_path

        def work():                                           # off the engine's thread: about 30 ms of pricing a minute
            try:
                before = len(rv.events)
                rv.minute(m, L)                               # reads rows the engine has already written, writes nothing
                out = ["%d %s costs %.1f at index %.0f; it cost %.1f here at %s%s. %+.1f more than decay allows" % (
                    e["strike"], e["side"], e["p_start"], e["level"], e["p_then"], rv.hhmm(e["m_then"]),
                    " and the index has sat here since" if e.get("mode") == "sat" else "", e["extra_start"])
                    for e in rv.events[before:]]
                if write:
                    from .engine import indpanel as ipm
                    ipm.write_panel(path, rv.view(m))
                self._rv_lines = getattr(self, "_rv_lines", []) + out
            except Exception as e:
                rv.err = repr(e)
            finally:
                self._rv_busy = False
        self._send_minute("premium-hold", work, "_rv", m)

    def _moneymap_feed(self, now_s, L, write):
        """13 Dec (owner: "Yes, build it", report 131): once a minute, the rupees of open interest standing at each
        strike, the writers' cost and running gain or loss, max pain (apex/engine/moneymap.py). The engine's thread only
        checks the minute and copies the quotes of one second; the arithmetic and the two small files are a thread's.
        Display only: apex/static/live/money_map.json (money_map_<port>.json off the live port). The average-cost book
        is kept through the expiry week in data/learning/money_map.json, written only by a live engine."""
        # A prior session can still be saving this expiry's average-cost book.
        if L is None or not self.w0 or getattr(self, "_mm_busy", False):
            return
        from .engine import moneymap as mmm, indpanel as ipm
        mm = getattr(self, "moneymap", None)
        if mm is None or mm.day != self.day or mm.expiry != self.w0:
            book, since = mmm.load_book(mmm.book_path(config.LEARN_DIR), self.w0)
            mm = self.moneymap = mmm.Live(self.day, self.w0, book, since)
            self._mm_m = -1
            self._mm_path = os.path.join(ipm.LIVE_DIR, ipm.live_name("money_map"))
        m = int(now_s - L.t_open) // 60 - 1                   # the minute that has just closed
        if m <= self._mm_m or m < 0:
            return
        chain = self.pressure.oi
        if not chain or self.pressure.expiry != self.w0:      # no chain yet, or the chain of another expiry
            return
        F = float(L.fwd[L.i]) if L.i >= 0 else float("nan")
        if not F == F:
            return
        quotes, oi_feed = mmm.snapshot_of(L)
        age = self.pressure.chain_age
        path, keep = self._mm_path, write and self.mode == "live"

        def work():
            try:
                v = mm.minute(m, F, chain, quotes, float(age) if age is not None else None, oi_feed)
                if write:
                    ipm.write_panel(path, v)
                if keep:
                    ipm.write_panel(mmm.book_path(config.LEARN_DIR), mm.saved())
            except Exception as e:
                if getattr(mm, "err", None) is None:
                    log(f"money-map panel: {e!r} (the map on the screen is not being renewed)")
                mm.err = repr(e)
            finally:
                self._mm_busy = False
        self._send_minute("money-map", work, "_mm", m)

    def _sidewatch_feed(self, now_s, L, write):
        """16 Dec (owner: "displayed somewhere in my UI so that I have an idea to stay away from certain kinds of
        trades"): once a minute, the in-the-money put and call against the AVWAP anchored at the previous session's
        first candle (apex/engine/sidewatch.py). Display only: apex/static/live/side_watch.json; no book reads it.
        The engine's thread only checks the minute; the arithmetic (about a millisecond) and the file are a thread's."""
        # The prior worker and startup status share the same temporary path.
        if L is None or not self.w0 or not write or getattr(self, "_sw_busy", False):
            return
        sw = getattr(self, "sidewatch", None)
        if sw is None or sw.day != self.day or sw.expiry != self.w0:
            from .engine import sidewatch as swm, indpanel as ipm
            sw = self.sidewatch = swm.Live(self.day, self.w0)
            self._sw_m = -1
            self._sw_path = os.path.join(ipm.LIVE_DIR, ipm.live_name("side_watch"))
            back = False                                      # 17 Dec: once a day (and once after a restart), two small
            try:                                              # files on the engine's thread, about a millisecond
                with open(self._sw_path, encoding="utf-8") as f:
                    back = sw.restore(json.load(f))           # today's states, when this is a restart
            except (OSError, ValueError):
                pass
            if sw.why:
                log(f"side-watch panel: no reading today: {sw.why}")
            elif back:
                log(f"side-watch panel: today's states read back after the restart ({sw.done + 1} candles judged before it)")
            if not back:                                      # yesterday's reading must not stay on the screen as today's
                ipm.write_json(self._sw_path, {"day": self.day, "expiry": self.w0, "asof": sw.asof, "ok": False, "made": time.time(),
                                               "why": sw.why or "waiting for the first minute of the session"})
        m = int(now_s - L.t_open) // 60 - 1                   # the minute that has just closed
        if m <= self._sw_m or m < 0 or L.i < 0:
            return
        i, path = int(L.i), self._sw_path

        def work():
            try:
                from .engine import indpanel as ipm
                v = dict(sw.minute(L, i), made=time.time())
                ipm.write_panel(path, v)
            except Exception as e:
                if sw.err is None:
                    log(f"side-watch panel: {e!r} (the reading on the screen is not being renewed)")
                sw.err = repr(e)
            finally:
                self._sw_busy = False
        self._send_minute("side-watch", work, "_sw", m)

    def _memory_feed(self, now_s, L, write):
        """30 Dec (owner: "I do not find it any where in the UI"): once a minute, what the two memory-break paper books
        watch and why they did or did not trade (apex/engine/mempanel.py). Display only. The view is read here, between
        two steps of the books; a worker writes the files."""
        if L is None or not self.w0 or not write or getattr(self, "_mb_busy", False):
            return
        if getattr(self, "_mb_day", None) != self.day:
            self._mb_day, self._mb_m = self.day, -1
        m = int(now_s - L.t_open) // 60 - 1
        if m <= self._mb_m or m < 0 or L.i < 0:
            return
        from .engine import indpanel as ipm, mempanel
        v = dict(mempanel.view(self.day, self.w0, L, int(L.i), self.books, getattr(self, "_council_ad", None)), made=time.time())
        path, live = os.path.join(ipm.LIVE_DIR, ipm.live_name("memory_break")), self.mode == "live"

        def work():
            try:
                ipm.write_panel(path, mempanel.record(v) if live else v)
            except Exception as e:
                self._panel_warning("_mb_warned", "memory-break", e)
            finally:
                self._mb_busy = False
        self._send_minute("memory-break", work, "_mb", m)

    TRADECARD_EVERY_S = 5.0

    def _send_tradecard(self, write, held):
        """Use the same short-lived writer for a held card and its flat replacement.

        Both use the same temporary path. The engine can hand off one transition
        while a write is blocked. Never hold the handoff lock over a file call.
        """
        def emit(job):
            try:
                return job()
            except Exception as e:
                try:
                    error = repr(e)
                except Exception:
                    error = type(e).__name__
                if getattr(self, "_tc_err", None) != error:
                    self._tc_err = error
                    try:
                        log(f"trade card panel: {error} (the card on the screen is not being renewed)")
                    except Exception:
                        pass  # a closed log pipe must not strand the pending card
                return False

        if self.mode != "live":
            if held:
                self._tc_held = True
                emit(write)
            elif write():
                self._tc_held = False
            return
        lock = getattr(self, "_tc_lock", None)
        if lock is None:  # only the engine submits work
            lock = self._tc_lock = threading.Lock()
        with lock:
            self._tc_held = held
            if getattr(self, "_tc_busy", False):
                self._tc_next = write
                return
            self._tc_busy = True
            self._tc_next = None

        def drain():
            job = write
            while job is not None:
                ok = emit(job)
                with lock:
                    job, self._tc_next = self._tc_next, None
                    if job is None:
                        if not ok:
                            self._tc_held = None  # retry either failed state on the next eligible 1 Hz feed
                        self._tc_busy = False
        try:
            self._tc_writer = threading.Thread(target=drain, name="trade-card", daemon=True)
            self._tc_writer.start()
        except Exception:
            self._tc_busy, self._tc_held, self._tc_writer = False, None, None
            raise

    def _tradecard_feed(self, now_s, write):
        """13 Dec (owner: "ask those 5 agents to beautifully design the live trade panel", report 131 section 15): the
        card of the held trade, apex/engine/tradecard. Every 5 seconds while a trade is held, and once when it ends.
        The engine's thread copies a handful of numbers; the five desks' sentences and the file are a thread's (about
        2 ms). Display only: apex/static/live/trade_card.json; nothing here is read by a book or the account."""
        if not write:
            return
        mm = getattr(self, "moneymap", None)
        view = mm.v if mm is not None and mm.day == self.day else None
        if view and view.get("ok") and view.get("m") != getattr(self, "_tc_m", None):   # every minute, trade or not:
            from .engine import tradecard as tcm                                         # the desks look 30 minutes back
            tk = getattr(self, "_tc_tracker", None)
            if tk is None or tk.day != self.day:
                tk = self._tc_tracker = tcm.Tracker(self.day)
            tk.note(view)
            self._tc_m = view.get("m")
        champ = self.books.get(getattr(self, "champion", ""), None)
        p = getattr(champ, "pos", None) if champ is not None else None
        if getattr(self, "_tc_next", None) is not None:
            return  # a transition already waits behind the active write
        if not p:
            if getattr(self, "_tc_held", None) is not False:          # once, when the trade ends (or at the start)
                from .engine import tradecard as tcm, indpanel as ipm          # tried again each second until it lands
                path = os.path.join(ipm.LIVE_DIR, ipm.live_name("trade_card"))
                Engine._send_tradecard(self, lambda: ipm.write_json(path, dict(tcm.FLAT)), False)
            return
        # 13 Dec (owner: "the win chance is not being displayed immediately when a live trade is taken"): a trade this
        # feed has not written a card for is written on the step it is first seen, whatever the 5-second clock says.
        # Before, a trade that followed another inside one second (no flat step between) waited out the old clock
        # with the previous trade's card still on the screen.
        tkey = f"{p.get('key')}|{p.get('t_in')}"
        new = tkey != getattr(self, "_tc_key", None) or not getattr(self, "_tc_held", False)
        if not new and (getattr(self, "_tc_busy", False) or now_s - getattr(self, "_tc_t", 0.0) < self.TRADECARD_EVERY_S):
            return
        from .engine import tradecard as tcm, indpanel as ipm, winchance
        tk = getattr(self, "_tc_tracker", None)
        if tk is None or tk.day != self.day:
            tk = self._tc_tracker = tcm.Tracker(self.day)
        src = p.get("src") or getattr(champ, "name", None)
        ctx = getattr(self, "ctx", None) or {}
        quote = (ctx.get("by_key") or {}).get(p.get("key")) or {}
        net_chance = Engine._summit_odds(self, p, quote, now_s)
        if net_chance is not None:
            gain = net_chance.get("gain_pct")
        elif self.mode == "replay" and not ctx:
            # Standalone legacy card reconstruction has only recorded trade prints.
            gain = 100.0*((p.get("last") or p["entry"])/p["entry"]-1) if p.get("entry") else None
        else:
            bid = quote.get("bid")
            gain = (100.0 * (bid / p["entry"] - 1.0) if p.get("entry") and bid and
                    0 < bid <= (quote.get("ask") or 0) and quote.get("age") is not None
                    and 0 <= quote["age"] <= 5 and not (ctx.get("blackout") or {}).get("on") else None)
        held_s = max(0.0, now_s - p["t_in"])                      # never negative: a negative age gave no number at all
        trade = {"side": p.get("rr"), "strike": p.get("strike"), "entry": p.get("entry"), "book": src,
                 "key": tkey, "t_in": p.get("t_in"), "time_in": p.get("time_in"), "name": p.get("key")}
        t_open = (self.now_dt.replace(hour=9, minute=15, second=0, microsecond=0)).timestamp() - (self.now_dt.timestamp() - now_s)
        entry_m = int((p["t_in"] - t_open) // 60) - 1
        path = os.path.join(ipm.LIVE_DIR, ipm.live_name("trade_card"))
        self._tc_t, self._tc_key = now_s, tkey
        try:                                              # 13 Dec (owner: "the standing of that day's 3 top leader
            from .engine.tradecard import leaders as tcl  # books wrt the trade taken"): read on the engine's thread,
            if getattr(self, "_tc_lead_day", None) != self.day:          # the books' trade lists are live objects
                self._tc_lead_day, self._tc_lead_cache = self.day, {}
            lead = tcl.top_books(tcl.from_engine(self, now_s, self._tc_lead_cache), {"side": p.get("rr"), "book": src})
        except Exception as e:
            lead, self._tc_err = None, repr(e)

        def work():
            ch = net_chance or (winchance.chance(winchance.load(), src, gain, held_s) if gain is not None else None)
            card = tcm.build(view, tk, trade, ch, gain, held_s, entry_m, leaders=lead)
            card["made"] = now_s
            return ipm.write_json(path, ipm._clean(card))
        Engine._send_tradecard(self, work, True)

    SHADOW_EVERY_S = 5.0
    AGREE_EVERY_S = 2.0

    def _agree_write(self, now_s):
        """10 Dec (owner: which books agree with the account's trade, which disagree, which are silent, and how the
        counted win chance moves with them): apex/engine/agree.py reads the books (under a millisecond) and the view is
        written by a thread to apex/static/live/agree.json only when it has changed. Display only."""
        from .engine import agree as agm, indpanel as ipm
        lv = getattr(self, "_agree", None)
        if lv is None or lv.day != self.day:
            tbl = (agm.load(os.path.join(config.LEARN_DIR, "agree.json")) or {}).get("table")
            lv = self._agree = agm.Live(self.day, tbl, conductor_mod.account_books(self.day))
        v = lv.step(self.books, self.champion, now_s, self.now_dt.strftime("%H:%M:%S"))
        if v is None:
            return
        v["made"] = now_s
        path = os.path.join(ipm.LIVE_DIR, ipm.live_name("agree"))
        threading.Thread(target=lambda: ipm.write_json(path, ipm._clean(v)), name="agree", daemon=True).start()

    def _shadow_write(self):
        """6 Dec (owner: "show me all kinds of trades taken by other shadow books separately along with their
        probability to win"): every book but the account, what it holds and did today, with its counted record on
        earlier live days. Built here (a few ms every 5 s), encoded and written by a thread, read by the dashboard
        from apex/static/live/shadow_books.json (shadow_books_<port>.json on any port but the default)."""
        from .engine import indpanel as ipm, track, learning as learning_mod
        # Reset on a new session, account change or replacement book map.
        # The map itself can be large and must not be pinned by this cache.
        cache_key = (self.day, self.champion, id(self.books))
        if getattr(self, "_shadow_cache_key", None) != cache_key:
            self._shadow_cache = {}
            self._shadow_cache_key = cache_key
        v = ipm.shadow_view(self.books, self.champion, track.load(), accounts=learning_mod.SHADOW_ACCOUNTS, cache=self._shadow_cache)
        v["t"] = self.now_dt.strftime("%H:%M:%S")
        v["day"] = self.day
        path = os.path.join(ipm.LIVE_DIR, ipm.live_name("shadow_books"))
        if self.mode != "live":
            threading.Thread(target=lambda: ipm.write_shadow(path, v), name="shadow-books", daemon=True).start()
            return
        writer = getattr(self, "_shadow_writer", None)
        if writer is None:
            writer = self._shadow_writer = _ShadowWriter(ipm.write_shadow)
        writer.submit(path, v)

    def _gen3_feed(self, now_s, snap):
        """10 Nov (docs/38 section 7): one second of the Nifty future's quote and, per heavyweight, its cash price and
        its own future's two-sided quote, each with its own age. A stock with no future is NaN and counts as missing."""
        fid, dm = self.fut_id, self.domino
        if fid is None or dm is None or not len(dm.eq_ids):
            return
        cache = getattr(self, "_g3_ids", None)
        if cache is None or cache[0] is not dm.eq_sym or cache[1] != len(self.key):
            cache = self._g3_ids = (dm.eq_sym, len(self.key),
                                    np.array([self.key.get(f"{s}|FUT", -1) for s in dm.eq_sym], int))
        fids = cache[2]
        has = fids >= 0
        fi = np.where(has, fids, 0)
        now_ns = now_s * 1e9
        rn = int(snap["recv_ns"][fid])
        q_age = (now_ns - rn) / 1e9 if rn > 0 else None
        age = lambda ids: np.where(snap["recv_ns"][ids] > 0, (now_ns - snap["recv_ns"][ids].astype(float)) / 1e9, np.inf)
        sb = np.where(has, snap["bid"][fi].astype(float), np.nan)
        sa = np.where(has, snap["ask"][fi].astype(float), np.nan)
        self.gen3.update(now_s, float(snap["bid"][fid]), float(snap["ask"][fid]), q_age,
                         snap["ltp"][dm.eq_ids].astype(float), age(dm.eq_ids), sb, sa, np.where(has, age(fi), np.inf),
                         dm.eq_w, ok=not self._gap_on)

    def _pred_start(self, day):
        """11 Nov (docs/46 finding 4): the forecaster with the artefact the registry allows for this session."""
        from .engine.pred import Pred
        from .predict import registry
        art, why = registry.for_session(day, config.PREDICT_MODE, config.PREDICT_MODEL)
        p = Pred(None, config.PAPER_DIR, day, artefact=art, ranges_path=config.PREDICT_RANGES)
        if art is None:
            p.fc.why = why
        p.artefact_why = why
        log(f"FORECAST artefact for {day}: {why}" + ("" if p.fc.ok else f" · NOT usable: {p.fc.why}"))
        return p

    PRED_HELD_CAP = 24          # held or pending contracts scored each second besides the near four and the executable two

    def _pred_feed(self, now_s, snap, ctx):
        """10 Nov (docs/41): one second into the prediction service: the Nifty future's quote, last price, volume and
        depth, each heavyweight's cash price and own future, and the near week's option quotes on a fixed strike grid
        (so a registry that grows does not restart the histories). Every input carries its own age."""
        from .predict import features as PF
        fid, dm = self.fut_id, self.domino
        if fid is None or dm is None or not len(dm.eq_ids) or not self.w0:
            return
        cache = getattr(self, "_g3_ids", None)
        if cache is None or cache[0] is not dm.eq_sym or cache[1] != len(self.key):
            cache = self._g3_ids = (dm.eq_sym, len(self.key),
                                    np.array([self.key.get(f"{s}|FUT", -1) for s in dm.eq_sym], int))
        fids = cache[2]
        has = fids >= 0
        fi = np.where(has, fids, 0)
        now_ns = now_s * 1e9
        rn = int(snap["recv_ns"][fid])
        q_age = (now_ns - rn) / 1e9 if rn > 0 else 9e9
        age = lambda ids: np.where(snap["recv_ns"][ids] > 0, (now_ns - snap["recv_ns"][ids].astype(float)) / 1e9, np.inf)
        fb, fa = float(snap["bid"][fid]), float(snap["ask"][fid])
        grid = self._pred_grid
        if grid is None or grid[0] != self.w0:
            if not (fb > 0 and fa >= fb):
                return
            c = round(0.5 * (fb + fa) / config.STRIKE_STEP) * config.STRIKE_STEP
            K = np.array([c + j * config.STRIKE_STEP for j in range(-30, 31)], float)
            grid = self._pred_grid = (self.w0, K, {float(k): j for j, k in enumerate(K)})
        K, kix = grid[1], grid[2]
        ob = np.full((len(K), 2), np.nan)
        oa = np.full((len(K), 2), np.nan)
        og = np.full((len(K), 2), 9e9)
        for o in ctx["options"]:
            if o["week"] != 0:
                continue
            j = kix.get(float(o["strike"]))
            if j is None or o["bid"] is None or o["ask"] is None:
                continue
            r = 0 if o["rr"] == "CE" else 1
            ob[j, r], oa[j, r], og[j, r] = o["bid"], o["ask"], o["age"]
        dn = int(snap["depth_ns"][fid])
        d_age = (now_ns - dn) / 1e9 if dn > 0 else 9e9
        bq, aq = float(np.nansum(snap["bq"][fid])), float(np.nansum(snap["aq"][fid]))
        dte = PF.dte_days(self.day, self.w0)
        tod = (self.now_dt.hour * 3600 + self.now_dt.minute * 60 + self.now_dt.second) - (9 * 3600 + 15 * 60)
        p = self.pred
        extra = []                                  # 11 Nov (docs/42 A, C): score what the engine would buy and what is held
        for d in (1, -1):
            o, _ = paper.choose_contract(ctx, d)
            if o is not None and o.get("week") == 0:
                extra.append((float(o["strike"]), 0 if o["rr"] == "CE" else 1, "exe"))
        held = {}                                   # contract -> priority: the account first, then the books that
        for nm, b in self.books.items():            # act on a forecast, then every other book (docs/42 review, 11 Nov)
            # Held-contract samples train p05_adaptive, a voter in Summit's fixed crowd.
            # An auxiliary account must never change the reference forecasts or votes.
            if nm in config.SUMMIT_AUXILIARY or nm in config.PAIR_SHADOWS or nm in config.DEC31_SHADOWS:     # 23 Dec review: nor the pair's shadows
                continue
            if config.SUMMIT_LIVE_PARALLEL and nm == "conductor" and "trial_summit" in getattr(self, "shadow_conductors", {}) and "trial_summit" in self.books:
                # The same reference holding supplies the adaptive voter as in the paired replay.
                b = self.books["trial_summit"]
            ps = b.pos or (b.ctl.get("pending_entry") and {"key": b.ctl["pending_entry"]["key"]})
            if not ps:
                continue
            if ps.get("strike") is None:            # a pending entry: the contract is in its key
                kp = str(ps.get("key", "")).split("|")
                if len(kp) != 5 or kp[2] != self.w0:
                    continue
                c = (float(kp[3]), 0 if kp[4] == "CE" else 1)
            elif ps.get("expiry") == self.w0:
                c = (float(ps["strike"]), 0 if ps.get("rr") == "CE" else 1)
            else:
                continue
            pr = 0 if nm in (self.champion, "conductor") else \
                1 if (b.p.get("gen") in config.PRED_BOOKS or b.p.get("fc_exit") or b.p.get("fc_hold")) else 2
            held[c] = min(pr, held.get(c, 9))
        order = sorted(held, key=lambda c: (held[c], c))
        extra += [(s, r, "held") for s, r in order[:self.PRED_HELD_CAP]]
        if len(order) > self.PRED_HELD_CAP:         # never silent: how many held contracts went unscored, and whose
            p.stats["held_over_cap_s"] = p.stats.get("held_over_cap_s", 0) + 1
            p.stats["held_over_cap_max"] = max(p.stats.get("held_over_cap_max", 0), len(order) - self.PRED_HELD_CAP)
            for c in order[self.PRED_HELD_CAP:]:
                p.miss_cap = getattr(p, "miss_cap", set()) | {c}
        else:
            p.miss_cap = set()
        p.update(now_s, fb, fa, q_age, snap["ltp"][dm.eq_ids].astype(float), age(dm.eq_ids),
                 np.where(has, snap["bid"][fi].astype(float), np.nan), np.where(has, snap["ask"][fi].astype(float), np.nan),
                 np.where(has, age(fi), np.inf), dm.eq_w, K, ob, oa, og, dte, dte == 0, tod, ok=not self._gap_on,
                 f_ltp=float(snap["ltp"][fid]), f_vol=float(snap["ttq"][fid]), bq=bq, aq=aq, d_age=d_age, extra=extra, expiry=self.w0)
        for c in getattr(p, "miss_cap", ()):
            if c not in p.cur:
                p.miss[c] = "more held contracts than the forecaster's capacity this second"
        if int(now_s) % 10 == 0:
            p.flush()                                         # a few appended lines, no fsync: off the trade path

    def _pred_note(self, name, b, pos, ctx):
        """10 Nov (docs/41, P01 forecast_select as a record, not a gate): what the forecast said about a champion
        family entry at its fill. Written to the forecast ledger and, as a few numbers, on the position. Nothing
        reads it for a decision."""
        p = self.pred
        if p is None or pos.get("expiry") != self.w0:
            return
        rr = 0 if pos.get("rr") == "CE" else 1
        ok, e, why = p.admit(pos.get("strike"), rr)
        c = p.cur.get((float(pos.get("strike") or 0), rr))
        if c is None:
            pos["fc"] = {"edge": None, "why": p.why_none(pos.get("strike") or 0, rr)}
            return
        hm = max(c["f"]["pT"])
        pos["fc"] = {"edge": round(float(e), 4), "admit": bool(ok), "pT": round(c["f"]["pT"][hm], 4),
                     "pA": round(c["f"]["pA"][hm], 4), "model": p.fc.hash}
        if p.led is not None:
            from .engine import pred as _pm
            pos["fc"]["id"] = p.led.issue(ctx["now_s"], pos.get("key"), c["x"], p.rec(c["x"], c["f"]),
                                          "admit" if ok else "reject", why, "p01_select", p.fc.hash,
                                          (p.fc.art or {}).get("training_cutoff"),
                                          extra={"book": name, "entry": pos.get("entry")})

    GEN2_DEPTH_FRESH_S = 5.0     # a five-level depth snapshot older than this is not used (best level instead, tagged)

    def _pool_cutoff(self):
        """The newest `from` date among the pool rows in force today (photo item 128), computed once."""
        c = getattr(self, "_pool_cut", False)
        if c is False:
            try:
                ms = getattr(self.conductor, "members", None) or []
                # 16 Dec (review): not the rows an account builds for itself today (the summit filler), dated today
                c = max((m.get("from") for m in ms if m.get("from") and not m.get("shadow")), default=None)
            except Exception:                      # noqa: BLE001
                c = None
            self._pool_cut = c
        return c

    def _weather_feed3(self, now_s, snap, ctx):
        """8 Nov (photo v3, docs/27 all items): the per-second series the base needs (forward, basis, VWAP side, skew
        and term, PCR, ATM IV, Fin Nifty, the hero band's volume by side, the ATM premiums, futures and heavyweight
        volume) and the per-second views the photo reads (the market object, flow, OI history, force, gamma map,
        pressure, quant, the heavyweights' futures rows, feed health). Views are references to objects the engine
        already keeps; nothing here is computed twice."""
        w = self.weather
        m, fid = self.m, self.fut_id
        ctx["_m"], ctx["_flow"], ctx["fut_id"] = m, self.flow, fid
        ctx["oi_hist"] = self.oi_hist
        ctx["fwd"] = getattr(self, "fwd", None)
        ctx["force"] = self.force.view()
        ctx["gex"] = self.gex.v
        ctx["bank"] = self.bank.view() if getattr(self, "bank", None) is not None else {}
        ctx["quant"] = self.quant.view() if getattr(self, "quant", None) is not None else {}
        heroes = self.heroes()
        ctx["hero_ids"] = [(i, rr) for i, rr, _ in heroes]
        dm = self.domino
        if dm is not None and len(dm.eq_ids):
            cache = getattr(self, "_eq_fut", None)
            if cache is None or cache[0] is not dm.eq_sym or cache[1] != len(self.key):
                fids = np.array([self.key.get(f"{s}|FUT", -1) for s in dm.eq_sym], int)
                cache = self._eq_fut = (dm.eq_sym, len(self.key), (fids, np.asarray(dm.eq_w, float), np.asarray(dm.eq_ids, int)))
            ctx["eq_fut"] = cache[2]
        if now_s - self._wf3_t < 1.0:
            ctx["chain_view"] = getattr(self, "_chain_view", None)
            ctx["feed"] = getattr(self, "_feed_health", None)
            return
        self._wf3_t = now_s
        spot = ctx.get("spot")
        self._chain_view = ctx["chain_view"] = self.pressure.chain_view(spot, 10) if spot else None
        vals = {"fwd": ctx["fwd"], "ext": (ctx.get("regime") or {}).get("ext"), "pcr": self.pressure.pcr,
                "atm_iv": self.atm_iv * 100 if getattr(self, "atm_iv", None) else None}
        fm = ctx.get("fut_mid")
        if fm and spot:
            vals["basis"] = float(fm) - float(spot)
        from .engine.weather import _atm_iv
        ce0, pe0 = _atm_iv(ctx["options"], spot, 0)
        ce1, pe1 = _atm_iv(ctx["options"], spot, 1)
        if ce0 is not None and pe0 is not None:
            vals["skew"] = pe0 - ce0
            if ce1 is not None and pe1 is not None:
                vals["term"] = (ce0 + pe0) / 2 - (ce1 + pe1) / 2
        fn = self.key.get("FINNIFTY|FUT")
        if fn is None:
            fn = self.key.get("FINNIFTY|SPOT")
        if fn is not None and snap["ltp"][fn] > 0:
            vals["fn"] = float(snap["ltp"][fn])
        if heroes:
            ttq = snap["ttq"]
            vals["ce_ttq"] = float(sum(ttq[i] for i, rr, _ in heroes if rr == "CE" and ttq[i] >= 0))
            vals["pe_ttq"] = float(sum(ttq[i] for i, rr, _ in heroes if rr == "PE" and ttq[i] >= 0))
            atm = getattr(self, "atm", None)
            for i, rr, k in heroes:
                if atm is not None and k == atm and snap["ltp"][i] > 0:
                    vals["atm_ce" if rr == "CE" else "atm_pe"] = float(snap["ltp"][i])
        if fid is not None and snap["ttq"][fid] >= 0:
            vals["fut_ttq"] = float(snap["ttq"][fid])
        if dm is not None and len(dm.eq_ids):
            q = snap["ttq"][dm.eq_ids]
            vals["hw_ttq"] = float(np.sum(q[q >= 0]))
        w.feed_misc(now_s, vals)
        # feed health (item 68)
        stale = wide = 0
        hero_set = {i for i, _, _ in heroes}
        for o in ctx["options"]:
            if o["id"] in hero_set:
                if (o.get("age") or 0) > config.EXIT_QUOTE_STALE_S:
                    stale += 1
                b_, a_ = o.get("bid"), o.get("ask")
                if b_ and a_ and a_ >= b_ > 0 and 100 * (a_ - b_) / ((a_ + b_) / 2) > 2.0:
                    wide += 1
        da = None
        try:
            age = m.depth_age(now_s)
            if age is not None and fid is not None and np.isfinite(age[fid]):
                da = round(float(age[fid]), 1)
        except Exception:
            da = None
        self._feed_health = ctx["feed"] = {
            "reconnects": int(self.t.c("reconnects")), "feed_state": int(self.t.c("feed_state")),
            "chain_age": (round(float(self.pressure.chain_age), 0) if self.pressure.chain_age is not None else None),
            "depth_age_fut": da, "n_hero_stale": stale, "n_hero_wide": wide,
            "gap_s_today": (ctx.get("blackout") or {}).get("gap_s_today")}

    def _frozen_tape(self, snap):
        """D-103 on the event tape. 7 Nov (review 4.1): run once per MARKET second from step(), not from publish()
        (wall-clock 4 Hz live, market time in a replay), so the DATA lines are the same in live and in a replay."""
        now = self.now_s
        if now - getattr(self, "_frozen_t", -1e18) < 1.0:
            return
        self._frozen_t = now
        names = set()
        if in_session(self.now_dt):
            for i, rr, k in self.heroes():
                lt = float(snap["ltt"][i])
                if lt > 1e9 and now - lt > config.HERO_FROZEN_S:
                    names.add(f"{int(k)} {rr}")
        new = names - getattr(self, "_frozen_prev", set())
        if new:
            self.ev("DATA", "no trade for %d s on hero contract(s): %s" % (config.HERO_FROZEN_S, ", ".join(sorted(new))))
        self._frozen_prev = names

    def _spot_guard(self, now_s, spot, fut, snap):
        """D-132 (council 6 M10): the vendor index freezes ~15:15 and then prints garbage (+501 pts on 19 and 21 Oct) while its
        receive time stays fresh. Two plain sanity tests, in session only, on EVERY step (a wild print must not reach an
        exit or a range for even one second); the 30-min reference spread is refreshed once a second. Sets self._spot_bad
        to a reason ("" = trusted); _spot_age then reads 9e9, so every existing safety net applies: no spot entry, spot not
        added to the range history, and an open position falls back to the futures-mid stop at spot_trail points."""
        bad = ""
        try:
            if np.isfinite(spot) and np.isfinite(fut) and in_session(self.now_dt):
                sec = int(now_s)
                bh = self._basis_hist
                if sec != getattr(self, "_basis_sec", None):          # once a second: age the window, refresh the reference
                    self._basis_sec = sec
                    _expire_basis(bh, now_s)
                    self._basis_ref = (_basis_reference(bh, upper=True) if len(bh) >= 60 else config.SPOT_BASIS_REF)
                    # 3 Dec: the fixed starting spread (20) deadlocked the guard. The new month's future sat ~100 pts over
                    # the index, so every print was "80 off", no valid second was ever stored, and the index stayed
                    # untrusted 09:15:55-15:20 (16 index books blind all session). Until 60 valid seconds are held, the
                    # reference is the median of the last minutes' spread AS SEEN, provided that spread has been steady
                    # (a wild print is not steady; a frozen print is caught by the unchanged-spot test below).
                    br = getattr(self, "_basis_raw", None)
                    if br is None:
                        br = self._basis_raw = deque()
                    br.append((now_s, float(fut) - float(spot)))
                    while br and now_s - br[0][0] > config.SPOT_BASIS_SEED_S:
                        br.popleft()
                    if len(bh) < 60 and len(br) >= 60:
                        rb = sorted(x for _, x in br)
                        if rb[(9 * len(rb)) // 10] - rb[len(rb) // 10] <= config.SPOT_BASIS_SEED_SPREAD:
                            self._basis_ref = rb[len(rb) // 2]
                    self._basis_due = True
                ref = getattr(self, "_basis_ref", config.SPOT_BASIS_REF)
                basis = float(fut) - float(spot)
                c = self._sp_chg
                if c is None or float(spot) != c[1]:
                    self._sp_chg = c = (now_s, float(spot), float(fut))
                if abs(basis - ref) > config.SPOT_BASIS_MAX:
                    bad = f"spot {float(spot):.1f} is {basis - ref:+.0f} pts off its usual spread to the future"
                elif now_s - c[0] >= config.SPOT_FLAT_S and abs(float(fut) - c[2]) >= config.SPOT_FLAT_FUT_PTS:
                    bad = f"spot unchanged for {now_s - c[0]:.0f} s while the future moved {float(fut) - c[2]:+.0f}"
                elif getattr(self, "_basis_due", False):
                    self._basis_due = False
                    bh.append((now_s, basis))
        except Exception:
            bad = ""
        if bad and not self._spot_bad:
            self.ev("DATA", "NIFTY index not trusted: " + bad)
        elif self._spot_bad and not bad:
            self.ev("DATA", "NIFTY index trusted again")
        self._spot_bad = bad

    # -- 24 Dec: the opening minute. Until 60 good seconds are held the guard does not know the day's spread to the
    # future, and with a new month's future (~100 pts over the index, not 20) it refuses good prices. They were lost
    # for good, so the 09:15 range started late. Now they wait here and go in, in order, once the spread is learned.
    def _add_spot(self, t, px):
        """One trusted index second into every history that is built from it."""
        if self.spot_hist and t - self.spot_hist[-1][0] > 60:
            self.spot_hist.clear()                        # D-124: a > 60-s hole restarts the range (no stitching)
        self.spot_hist.append((t, px))                    # D-116: in-session 1-Hz Nifty spot (D-124: fresh only)
        self.impulse.add(t, px)                           # D-134: the 45-min impulse window (trusted spot only)
        if self.day_state is not None:                    # D-141: the day state, from the same trusted spot
            self.day_state.add(t, px, config.hm(datetime.fromtimestamp(t, config.IST)))
        if getattr(self, "weather", None) is not None:    # 7 Nov (stage 2): the same trusted spot
            self.weather.feed_spot(t, px)

    def _pre_open_px(self, px):
        """True while the index still shows the last price from before the open: on 25 Nov and 18 Dec it went into the
        opening range as the day's first price. Ends with the first different price, or a minute into the session."""
        if not in_session(self.now_dt):
            self._pre_px = px if px == px else getattr(self, "_pre_px", None)
            return False
        if getattr(self, "_pre_px", None) is None or px != px:
            return False
        s = (config.hm(self.now_dt) - config.mins(config.MARKET_OPEN)) * 60 + self.now_dt.second
        if px == self._pre_px and 0 <= s < 60:
            return True
        self._pre_px = None
        return False

    def _hold_spot(self, t, px, fut, age):
        """Keep a refused second, only while the spread is still being learned and only when the print itself is fresh."""
        if len(self._basis_hist) < 60 and age <= config.SPOT_STALE_S and "usual spread" in (self._spot_bad or ""):
            held = self.__dict__.setdefault("_spot_held", deque(maxlen=int(config.SPOT_BASIS_SEED_S)))
            held.append((t, px, fut - px))

    def _still_learning(self, t, px, fut):
        """A trusted second between refused ones, before the day's spread is known, waits behind them: added now, it would
        put the held ones out of order and they would be lost. At most SPOT_BASIS_SEED_S."""
        held = getattr(self, "_spot_held", None)
        if not held or len(self._basis_hist) >= 60 or self._basis_ref != config.SPOT_BASIS_REF \
                or t - held[0][0] >= config.SPOT_BASIS_SEED_S - 1 or fut != fut:
            return False
        held.append((t, px, fut - px))
        return True

    def _release_spot(self, t):
        """Add the held seconds whose spread fits the one now learned; a wild print does not fit and is dropped."""
        held = getattr(self, "_spot_held", None)
        if not held:
            return
        ref, last = self._basis_ref, self.spot_hist[-1][0] if self.spot_hist else None
        for t0, px, basis in held:
            if t - t0 <= config.SPOT_BASIS_SEED_S and (last is None or t0 > last) and abs(basis - ref) <= config.SPOT_BASIS_MAX:
                self._add_spot(t0, px)
        held.clear()

    def _spot_age(self, snap):
        """D-124: seconds since the Nifty index row was last written by the feed (None without a spot row).
        D-132: 9e9 while the print itself is not trusted (see _spot_guard)."""
        if self.spot_id is None:
            return None
        if self._spot_bad:
            return 9e9
        rn = int(snap["recv_ns"][self.spot_id])
        return (self.now_s - rn / 1e9) if rn > 0 else 9e9

    _hist_cols = None

    def _range_bounds(self, slot, history, start, stop):
        """Range over [start, stop) in a 1-Hz history of immutable (time, price) pairs.
        The engine clears these entries after each 1-Hz update and restore. Recheck
        both indices on every step because a boundary can move between samples.
        """
        cache = self._hist_cols
        if cache is None:
            cache = self._hist_cols = {}
        entry = cache.get(slot)
        window = (len(history), history[0], history[-1], start, stop)
        if entry and entry[0] is history and entry[1] == window:
            return entry[2]
        prices = list(map(_HIST_PRICE, islice(history, start, stop)))
        bounds = max(prices), min(prices)
        cache[slot] = (history, window, bounds)
        return bounds

    # ── 29 Oct midday: the put-call-parity forward as a second "spot" (shadow books with spot_src="fwd") ──
    def _reset_fwd(self):
        self.fspot_hist = deque()                 # (t, spot-unit forward) at 1 Hz, in session
        self.impulse_f = ImpulseWindow(config.PB_WINDOW_S)
        self._pb_view_f = {"ok": False}
        self._basis_f = _BasisWindow()                   # (t, forward - spot) while spot is trusted, 30 min
        self._basis_med = None
        self._fwd_wait = []                              # 24 Dec: the first seconds, until the gap to the index is known

    def _fwd_fresh(self, now_s):
        F = getattr(self, "fwd", None)
        return (F is not None and np.isfinite(F) and self._fwd_t is not None and now_s - self._fwd_t <= 2.0)

    def _feed_fwd(self, now_s, spot, snap):
        if not in_session(self.now_dt) or not self._fwd_fresh(now_s) or getattr(self, "_fwd_guess", False):
            return                                       # 24 Dec: the index handed back as "forward" is not one
        F = float(self.fwd)
        sa = self._spot_age(snap)
        if np.isfinite(spot) and not self._spot_bad and sa is not None and sa <= config.SPOT_STALE_S:
            self._basis_f.append((now_s, F - float(spot)))
            _expire_basis(self._basis_f, now_s)
            if len(self._basis_f) >= 30:
                self._basis_med = _basis_reference(self._basis_f, upper=False)
        if self._basis_med is None:
            self._fwd_wait.append((now_s, F))
            del self._fwd_wait[:-300]
            return
        if self._fwd_wait:                               # 24 Dec: they were lost, and the first move started from the wrong place
            wait, self._fwd_wait = self._fwd_wait, []
            for t, f in wait:
                if now_s - t <= 300 and (not self.fspot_hist or t > self.fspot_hist[-1][0]):
                    self.fspot_hist.append((t, f - self._basis_med))
                    self.impulse_f.add(t, f - self._basis_med)
        fa = F - self._basis_med
        h = self.fspot_hist
        if h and now_s - h[-1][0] > 60:
            h.clear()                                 # as D-124: a > 60-s hole restarts the range
        h.append((now_s, fa))
        while h and now_s - h[0][0] > config.SPOT_DC_S + 5:
            h.popleft()
        self.impulse_f.add(now_s, fa)
        self._pb_view_f = self.impulse_f.view(now_s)

    def _fwd_view(self, now_s):
        """The ctx keys a spot book reads, rebuilt on the forward. None until the forward and its gap are known."""
        if self._basis_med is None or not self._fwd_fresh(now_s):
            return {"spot": None, "spot_hi": None, "spot_lo": None, "spot_age": None, "pb": {"ok": False}}
        h = self.fspot_hist
        hi = lo = None
        if h and h[-1][0] - h[0][0] >= config.SPOT_DC_S - 5:
            lower, upper = now_s - config.SPOT_DC_S, now_s - 0.5
            xs = [px for t, px in h if lower <= t < upper]
            if len(xs) >= 0.8 * config.SPOT_DC_S:
                hi, lo = max(xs), min(xs)
        return {"spot": float(self.fwd) - self._basis_med, "spot_hi": hi, "spot_lo": lo,
                "spot_age": now_s - self._fwd_t, "pb": self._pb_view_f}

    def _spot_range(self):
        """D-116: (high, low) of Nifty spot over the previous SPOT_DC_S seconds, excluding the current second,
        in session only; (None, None) until the window is ~full (first signal possible ~09:27)."""
        h = self.spot_hist
        if not h or h[-1][0] - h[0][0] < config.SPOT_DC_S - 5:
            return None, None
        now_s = self.now_s
        start = bisect.bisect_left(h, now_s - config.SPOT_DC_S, key=_HIST_TIME)
        stop = bisect.bisect_left(h, now_s - 0.5, key=_HIST_TIME)
        # D-124 (review): the window must be COVERED, not just spanned — after an index stall or a restart hole a
        # handful of samples spread over 12 min is not a 12-minute range
        if stop - start < 0.8 * config.SPOT_DC_S:
            return None, None
        return self._range_bounds("spot", h, start, stop)

    def _fut_back(self, now_s, secs, fut):
        """Futures move over the last `secs` seconds from the 1-Hz history, or None while short."""
        if not self.fut_hist or not np.isfinite(fut):
            return None
        t0 = now_s - secs
        h = self.fut_hist
        j = bisect.bisect_left(h, t0, key=_HIST_TIME)      # first sample with t >= t0
        old = h[j][1] if j < len(h) else None
        if old is None or now_s - self.fut_hist[0][0] < secs * 0.9:
            return None
        return float(fut) - old

    def _fut_range(self, now_s, secs, full=False):
        if full and (not self.fut_hist or now_s - self.fut_hist[0][0] < secs * 0.9):
            return None
        h = self.fut_hist
        start = bisect.bisect_left(h, now_s - secs, key=_HIST_TIME)
        if len(h) - start < 10:
            return None
        hi, lo = self._range_bounds("fut_full" if full else "fut", h, start, len(h))
        return hi - lo

    def _fut_mid(self, snap, fut):
        """D-109 (owner, 19 Oct 13:14): the Nifty-future bid/ask midpoint, used by every exit instead of
        the last print (spread 4-10 pts against a 12-pt stop: 29 of 34 morning exits fired on a print
        the mid had not crossed). Falls back to the last price when the quote is one-sided or wide."""
        fid = self.fut_id
        if fid is None:
            return None
        b, a = float(snap["bid"][fid]), float(snap["ask"][fid])
        if b > 0 and a >= b and (a - b) <= config.FUT_MID_MAX_SPREAD:
            return (a + b) / 2.0
        return float(fut) if np.isfinite(fut) else None

    def _session_open_epoch(self):
        """Epoch seconds of today's pre-open start (09:00 IST): a last-trade stamp before it is from
        an earlier session."""
        d = self.now_dt
        return d.replace(hour=9, minute=0, second=0, microsecond=0).timestamp()

    def option_rows(self, snap):
        """One dict per option. "ltt" (exchange last-trade time, epoch s, or None) is the O-7 observer
        input that paper.py uses for trade age; nothing here decides on it.
        (T02: the per-row values are gathered once as Python floats; the session-open epoch and the
        clock are computed once per call instead of once per row. Same dicts, same values.)"""
        now_ns = self.t.now_ns()
        self._shadow24_quote_time = now_ns
        opts = self.opts
        if not opts:
            return []
        plan = getattr(self, "_oplan", None)
        order = [it["id"] for it in opts]
        if plan is None or plan[0] != order:
            plan = self._oplan = (order, np.array(order), {})
        _, ids, quotes = plan
        ltp_l = snap["ltp"][ids].tolist()
        rn_l = snap["recv_ns"][ids].tolist()
        ltt_l = snap["ltt"][ids].tolist()
        bid_l = snap["bid"][ids].tolist()
        ask_l = snap["ask"][ids].tolist()
        open_epoch = self._session_open_epoch()
        greek = self.greek
        isf, rnd = math.isfinite, round
        empty = {}
        out = []
        for it, rn, ltp, ltt, b, a in zip(opts, rn_l, ltp_l, ltt_l, bid_l, ask_l, strict=True):
            i = it["id"]
            g = greek.get(i, empty)
            age = (now_ns - rn) / 1e9 if rn else 9e9
            ltt = ltt if (isf(ltt) and ltt > 0) else None
            if ltt is not None and ltt < open_epoch:
                # D-102: a previous session's last trade cannot be used as a fresh price.
                age = 9e9
            # Only cache the rounded numbers. Rebuild each row from the current
            # metadata, Greeks, print and receipt, even when both quotes stand.
            c = quotes.get(i)
            if c and b == c[0] and a == c[1] and b and a:
                bid, ask = c[2], c[3]
            else:
                # Use Python rounding, including when a signed zero changes sign.
                bid = rnd(b, 2) if isf(b) else None
                ask = rnd(a, 2) if isf(a) else None
                quotes[i] = (b, a, bid, ask)
            d = {"id": i, "key": it["key"], "strike": it["strike"], "rr": it.get("rr"),
                 "week": it.get("week", 0), "expiry": it["expiry"],
                 "ltp": ltp if ltp > 0 else None,
                 "bid": bid, "ask": ask,
                 "delta": g.get("delta"), "iv": g.get("iv"),
                 "gamma": g.get("gamma"), "theta_min": g.get("theta_min"),
                 "age": age, "ltt": ltt}
            out.append(d)
        return out

    # ── coherence across the ten hero contracts ────────────────────────────
    def heroes(self):
        atm = getattr(self, "atm", None)
        if atm is None:
            return []
        hs = []
        for k in range(-config.HERO_BAND, config.HERO_BAND + 1):
            for rr in ("CE", "PE"):
                i = self.key.get(f"NIFTY|OPT|{self.w0}|{int(atm + k * config.STRIKE_STEP)}|{rr}")
                if i is not None:
                    hs.append((i, rr, atm + k * config.STRIKE_STEP))
        return hs

    def coherence(self):
        hs = self.heroes()
        if not hs:
            return 0.0, 0.0
        chg5 = self.m.change(self.m.ltp, 5)              # T02: once per step, not once per hero and side
        # Boolean means are exact small integer counts divided by the same
        # denominator. Keep every score and its order, avoid two NumPy reductions.
        up = dn = 0
        for i, rr, _ in hs:
            if self.flow.run_score(i, 1 if rr == "CE" else -1, self.m, chg5) >= 0.3:
                up += 1
        for i, rr, _ in hs:
            if self.flow.run_score(i, -1 if rr == "CE" else 1, self.m, chg5) >= 0.3:
                dn += 1
        return up / len(hs), dn / len(hs)

    # ── advisors: would-have verdicts (D-033) ──────────────────────────────
    def advise(self, ctx, d):
        """Every advisor runs through _safe (C-07): a fault yields a non-veto marked "faulted"."""
        a = {}
        F = lambda name: {"veto": False, "why": "advisor faulted", "faulted": True}   # noqa: E731

        def iv_late():
            iv5 = self.iv_change(300)
            return {"veto": bool(iv5 is not None and self.atm_iv and iv5 >= 0.08 * self.atm_iv * 100),
                    "why": f"ATM IV {iv5:+.2f} pts in 5 min" if iv5 is not None else "IV history warming"}
        a["iv_late"] = self._safe("advisor iv_late", iv_late, F("iv_late"))
        opt, _ = self._safe("advisor contract", lambda: paper.choose_contract(ctx, d), (None, "faulted"))

        def room():
            dest = self.pressure.destination(ctx["spot"] or ctx["fut"], d)
            need = None
            if opt and opt.get("delta"):
                th = abs((self.greek.get(opt["id"], {}) or {}).get("theta_min") or 0.0)
                need = (12.0 + th * 5) / max(abs(opt["delta"]), 0.05)
            return {"veto": bool(dest and need and dest["room"] < 1.3 * need),
                    "why": (f"next wall {dest['level']:.0f} is {dest['room']:.0f} pts away, need ~{need:.0f}"
                            if dest and need else "no wall data")}
        a["room"] = self._safe("advisor room", room, F("room"))

        def coherence():
            K = ctx["K_up"] if d > 0 else ctx["K_dn"]
            return {"veto": K < 0.5, "why": f"{K:.0%} of hero contracts confirm"}
        a["coherence"] = self._safe("advisor coherence", coherence, F("coherence"))

        def force():
            fv = self.force.view()
            return {"veto": bool(fv.get("dir") == d and fv["verdict"] == "HOLD-STRONG"),
                    "why": f"futures level {fv.get('name', '—')}: {fv['verdict']}"}
        a["force"] = self._safe("advisor force", force, F("force"))

        def episode():
            if not ctx.get("episode"):                   # 8 Nov: asked for both directions every second (photo item 61)
                return {"veto": False, "why": "no episode"}
            et = ctx["episode"]["type"]
            return {"veto": et in ("FUTURES-LED", "SINGLE-NAME"), "why": f"episode {et}"}
        a["episode"] = self._safe("advisor episode", episode, F("episode"))

        # book: on the contract we would buy, are the opposing orders refilling or is the book against us?
        def book():
            if not opt:
                return {"veto": False, "why": "no contract in band"}
            bk = ctx["book_state"].get(opt["id"]) or {}
            refill = bk.get("opp_q") == REFILL or bk.get("opp_o") == REFILL
            against = bk.get("imb", 0.0) < -0.3
            return {"veto": bool(refill or against),
                    "why": (f"{opt['strike']:.0f} {opt['rr']}: sellers qty {CLS[bk.get('opp_q', 0)]}, "
                            f"orders {CLS[bk.get('opp_o', 0)]}, order imbalance {bk.get('imb', 0.0):+.2f}, "
                            f"book leads price {bk.get('lead', 0.0):+.2f}")}
        a["book"] = self._safe("advisor book", book, F("book"))

        def premium():
            sv = self.straddle.view()
            return {"veto": self.straddle.veto(),
                    "why": (f"ATM straddle {sv['px']:.1f} vs VWAP {sv['vwap']:.1f}: {sv['state']}"
                            if sv["vwap"] else "straddle VWAP warming")}
        a["premium"] = self._safe("advisor premium", premium, F("premium"))

        def quiet():
            sv = self.straddle.view()
            sig = (self.domino.state or {}).get("sigma15") or 0.0
            return {"veto": bool(sig and sig < 2.5 and self.straddle.veto()),
                    "why": f"σ15 {sig:.1f} pts, premium {sv['state'].lower()}"}
        a["quiet"] = self._safe("advisor quiet", quiet, F("quiet"))
        a["bank"] = self._safe("advisor bank", lambda: {"veto": self.bank.veto(d),
                                                         "why": f"Bank Nifty futures z {self.bank.z:+.1f}"}, F("bank"))

        def event():
            evt = event_today(self.day)
            return {"veto": bool(evt), "why": evt or "no event today"}
        a["event"] = self._safe("advisor event", event, F("event"))

        def gamma_leg():
            gv, gw = self.watch.advise(d)
            return {"veto": bool(gv), "why": gw}
        a["gamma_leg"] = self._safe("advisor gamma_leg", gamma_leg, F("gamma_leg"))

        def gex_room():
            # C-14: the gamma map is built at the w0 forward, so measure the walls from it, not the monthly future
            xv, xw = self.gex.advise(d, getattr(self, "fwd", None) or ctx["fut"])
            return {"veto": bool(xv), "why": xw}
        a["gex_room"] = self._safe("advisor gex_room", gex_room, F("gex_room"))

        def regime():
            rv, rw = self.regime.advise(d)
            return {"veto": bool(rv), "why": rw}
        a["regime"] = self._safe("advisor regime", regime, F("regime"))
        return a

    # ── dealer gamma map (D-062): an observer, never allowed to stop the loop ──
    def update_gex(self, fut):
        try:
            atm_iv = getattr(self, "atm_iv", None)
            if not self.pressure.oi or not self.pressure.expiry or not atm_iv or not getattr(self, "opts", None):
                return
            F = getattr(self, "fwd", None) or (float(fut) if np.isfinite(fut) else None)
            iv_k = {}
            if self.gex.needs(self.pressure.version, F):     # T02: the map is keyed on (chain, F/10); the
                for it in self.opts:                         # IV dict is only read when it is recomputed
                    if it["expiry"] != self.w0:
                        continue
                    v = (self.greek.get(it["id"]) or {}).get("iv")
                    if v:
                        iv_k.setdefault(float(it["strike"]), []).append(v / 100.0)
                iv_k = {k: _strike_iv_mean(v) for k, v in iv_k.items()}
            self.gex.update(self.pressure.version, self.pressure.oi, self.pressure.expiry,
                            self.now_dt, F, iv_k, atm_iv)
        except Exception:
            if time.time() - getattr(self, "_gex_err", 0) > 60:
                self._gex_err = time.time()
                log("gex map: " + traceback.format_exc().strip().splitlines()[-1])

    # ── the fixed-strike straddle watch ────────────────────────────────────
    def _leg_quotes(self, snap, k):
        """(quote, greeks, ids) for strike k's CE and PE, or (None, None, None) if either is missing."""
        quote, g, ids = {}, {}, []
        for rr in ("CE", "PE"):
            i = self.key.get(f"NIFTY|OPT|{self.w0}|{int(k)}|{rr}")
            if i is None:
                return None, None, None
            quote[rr] = (float(snap["ltp"][i]), float(snap["bid"][i]), float(snap["ask"][i]))
            g[rr] = self.greek.get(i, {})
            ids.append(i)
        return quote, g, ids

    def update_watch(self, snap, now_s, fut):
        atm = getattr(self, "atm", None)
        if atm is None or not self.w0:
            return
        w = self.watch
        roll = w.wants_roll()
        if roll is not None:
            quote, _, _ = self._leg_quotes(snap, roll)
            if quote:
                w.roll(now_s, self.now_dt, roll, quote)
            else:
                w._roll_to = None
        K = w.K if w.K is not None else atm
        quote, g, ids = self._leg_quotes(snap, K)
        if quote is None:
            return
        vol = 0.0
        if self.m.prev_snap is not None:
            for i in ids:
                dv = float(snap["ttq"][i]) - float(self.m.prev_snap["ttq"][i])
                if dv == dv and dv > 0:
                    vol += dv
        w.update(now_s, self.now_dt, atm, quote, g, fut, vol)

    def fut_book(self):
        i = self.fut_id
        if i is None:
            return None
        f = self.flow
        return {"ttq": fnum(self.m.ttq[i, self.m.k], 0), "imb_q": fnum(f.imb_q[i], 2), "imb_o": fnum(f.imb_o[i], 2), "imb_t": fnum(f.imb_t[i], 2),
                "imb_t_chg": fnum(f.imb_t_chg[i], 2), "lead": fnum(f.lead[i], 2),
                "bid_cls": CLS[int(f.cls_b[i])], "ask_cls": CLS[int(f.cls_s[i])],
                "bid_ord_cls": CLS[int(f.cls_bo[i])], "ask_ord_cls": CLS[int(f.cls_so[i])],
                "sbo": fnum(self.m.sbo[i, self.m.k], 0), "sso": fnum(self.m.sso[i, self.m.k], 0)}

    def lateness(self, ctx):
        """Fraction of the not-late allowance already used (0 fresh .. 1 late) for the champion."""
        ep = self.domino.episode if self.domino else None
        champ = self.books.get(getattr(self, "champion", ""), None)
        if not ep or not champ or not ctx.get("fut"):
            return None
        sig = (self.domino.state or {}).get("sigma15") or 1.0
        used = abs(ctx["fut"] - ep["fut0"]) / max(champ.p["L_star"] * sig, 1e-6)
        ivr = ctx.get("iv_rise_since_onset")
        if ivr is not None:
            used = max(used, ivr / config.IV_RISE_CAP)
        return round(float(min(max(used, 0.0), 2.0)), 3)

    def iv_change(self, secs):
        if not self.iv_hist or not self.atm_iv:
            return None
        target = self.now_s - secs
        for t, v in reversed(self.iv_hist):               # T02: the LAST entry at or before target with a value
            if t <= target and v:
                return (self.atm_iv - v) * 100
        return None

    def _is_priority_book(self, name):
        return (name in (self.champion, "RAW", conductor_mod.BOOK, "conductor_rg")
                or (config.SUMMIT_LIVE_PARALLEL and name in config.live_books(self.day)))

    # ── books ──────────────────────────────────────────────────────────────
    def run_books(self, ctx):
        changed = False
        pri_changed = False
        ctx["_entry_clock"] = paper.entry_clock(ctx["now_dt"], ctx.get("w0"))
        # The book loop uses one immutable market snapshot. Share only its
        # derived inputs. A different forward-as-spot view needs its own cache.
        ctx["_step_cache"] = {"counts": [0, 0]}
        fctx = None
        pc, ph = time.perf_counter, self._ph
        previous_book = None  # A pause before the first iteration belongs to no book.
        tb = pc()
        for name, b in self.books.items():
            if ph is not None:                         # 10 Nov: each book's own time (the previous book ends here)
                tn = pc()
                if tn - tb > 0.002 and previous_book is not None:
                    ph["book:" + previous_book] = ph.get("book:" + previous_book, 0.0) + tn - tb
                tb = tn
                previous_book = name
            if b.p.get("conductor"):                   # 8 Nov: the Conductor runs after every pool book (below)
                continue
            bctx = ctx
            if b.p.get("spot_src") == "fwd":           # 29 Oct midday: this shadow reads the forward as its spot
                if fctx is None:
                    fo = ctx.get("fwd_over") or {"spot": None, "spot_hi": None, "spot_lo": None, "spot_age": None,
                                                 "pb": {"ok": False}}
                    fctx = dict(ctx, **fo)
                    fctx["_step_cache"] = {"counts": ctx["_step_cache"]["counts"]}
                bctx = fctx
            if b.p.get("council"):                     # 30 Oct (D-145): council strategy books (apex/engine/council)
                try:
                    c_ch = self._council(name, b, bctx)
                    if c_ch:
                        changed = True
                        if self._is_priority_book(name):
                            pri_changed = True
                except Exception:
                    self._fault(f"council {name}")
                if self.missed is not None:          # 7 Nov: observer only (docs/29)
                    ad = (getattr(self, "_council_ad", None) or {}).get(name)
                    if ad is not None:
                        self._safe("missed council", lambda: self.missed.step_council(self, name, ad, b, bctx))
                continue
            try:                                       # C-07: one book's fault must not skip the others' exits
                t = paper.check_exit(b, bctx)
            except Exception:
                self._fault(f"exit {name}")
                continue                               # no entry decision on a book whose exit check faulted
            if t:
                changed = True
                if self._is_priority_book(name):
                    pri_changed = True
                if name in (self.champion, "RAW"):
                    tag = "EXIT" if name == self.champion else "RAW-EXIT"
                    self.ev(tag, f"{t['rr']} {t['strike']:.0f} {t['lots']} lots · {t['entry']:.2f} → {t['exit']:.2f} "
                                 f"= {t['pnl_pts']:+.2f} pts / ₹{t['pnl_rs']:+,.0f} · {t['reason']} · capital ₹{b.capital:,.0f}")
                if name == self.champion:              # 6 Dec: the event is on the tape BEFORE the push, so the screen's
                    audio.play("win" if t["pnl_pts"] > 0 else "loss")      # line and its sound come with the trade
                    self._safe("publish exit", self.publish)
            try:
                e_ch = self._entry(name, b, bctx)
                if e_ch:
                    changed = True
                    if self._is_priority_book(name):
                        pri_changed = True
            except Exception:
                self._fault(f"entry {name}")
            if self.missed is not None:              # 7 Nov: observer only (docs/29)
                self._safe("missed paper", lambda: self.missed.step_paper(self, name, b, bctx))
        if ph is not None and previous_book is not None:
            elapsed = pc() - tb
            if elapsed > 0.002:
                ph["book:" + previous_book] = ph.get("book:" + previous_book, 0.0) + elapsed
        if self.conductor is not None:
            tc = pc()
            pending_pressure = self._live_pressure_state()
            try:
                if self._conductor_step(ctx):
                    changed = True
                    pri_changed = True
            except Exception:
                self._fault("conductor")
            for sn, sc in (getattr(self, "shadow_conductors", None) or {}).items():   # 13 Nov: shadows, own accounts
                try:
                    if sc.step(self.books[sn], self.books, ctx) is not None:
                        changed = True
                        if self._is_priority_book(sn):
                            pri_changed = True
                except Exception:
                    self._fault(f"conductor {sn}")
            if pending_pressure != self._live_pressure_state():
                # A pressure check can expire within five seconds. Waiting for
                # the ordinary 20-second best-price save could lose it on restart.
                pri_changed = True
            self._ph_add("conductor", pc() - tc)
            if getattr(self, "voice", None) is not None:             # 13 Nov: observer, never a decision
                self._safe("voice", lambda: self.voice.view(self, ctx))
        if not self._photo_checked:
            self._safe("photo check", lambda: self._photo_check(ctx))
        if self.missed is not None:
            self._safe("missed advance", lambda: self.missed.advance(self, ctx))
        sig = self._exit_signature()
        now_s = ctx["now_s"]
        if pri_changed:
            ts = pc()
            paper.save_books_async(self.books, self.day)     # 9 Nov: the disk write no longer holds the step
            self._ph_add("save books (trade)", pc() - ts)
            self._exit_sig, self._exit_sig_t = sig, now_s
            self._shadow_dirty, self._shadow_save_t = False, now_s
        elif changed or getattr(self, "_shadow_dirty", False):
            if changed:
                self._shadow_dirty = True
            if config.REPLAY_FAST or self._shadow_save_t is None or now_s - self._shadow_save_t >= SHADOW_SAVE_MIN_S:
                ts = pc()
                paper.save_books_async(self.books, self.day)
                self._ph_add("save books (shadow)", pc() - ts)
                self._exit_sig, self._exit_sig_t = sig, now_s
                self._shadow_dirty, self._shadow_save_t = False, now_s
        elif sig != self._exit_sig and (self._exit_sig_t is None or now_s - self._exit_sig_t >= EXIT_SAVE_MIN_S) \
                and not config.REPLAY_FAST:
            # C-11: an armed trail, a new best or a committed exit must survive a restart. 13 Nov: at most one such
            # save every EXIT_SAVE_MIN_S (was 1 s): the books file is 14-17 MB by the afternoon and 12 Nov rewrote it
            # about 4,700 times (Defender scanning each copy). Entries and exits still save at once.
            # T02: not in a --fast replay (never restarted; the books are saved on every trade and at the stop)
            if self._safe("save exit state", lambda: paper.save_books_async(self.books, self.day) or True, False):
                self._exit_sig, self._exit_sig_t = sig, now_s
                self._shadow_dirty, self._shadow_save_t = False, now_s
        self._safe("decision tape", lambda: self._tape_decision(ctx))
        if getattr(self, "commentary", None) is not None:
            self._safe("commentary", lambda: self.commentary.update(ctx, self))   # observer: never a decision
        if "_lead_push" in ctx:
            self._publish_lead_cycle(ctx)

    def _conductor_step(self, ctx):
        """8 Nov: the Conductor's account after every pool book has run this step. True if its books changed."""
        cb = self.books.get(conductor_mod.BOOK)
        if cb is None:
            return False
        res = self.conductor.step(cb, self.books, ctx)
        champ = cb.name == self.champion
        if champ:
            self.last_reason = self.conductor.reason
        if res is None:
            return False
        kind, x = res
        if kind == "entry":
            self.ev("ENTRY" if champ else "COND-ENTRY",
                    f"BUY {x['lots']} lots NIFTY {x['strike']:.0f} {x['rr']} ({x['expiry']}) @ {x['entry']:.2f} · "
                    f"{x.get('why')} · via {x.get('src')}" + (f" [{x['rule']}]" if x.get("rule") else "")
                    + account_entry_note(x))           # docs/184: "@" above is the rule price; this is what it paid
            if champ:                                  # 6 Dec: event first, then the sound and the push
                audio.play("entry")
                ctx["_lead_push"] = "entry"
        elif kind == "exit":
            # docs/184 (183 C-02): the rule's figures, then the account's own result with how each leg was priced
            self.ev("EXIT" if champ else "COND-EXIT", conductor_exit_text(x, cb.capital))
            if champ:
                if not exit_is_flat(x):                # docs/186 A8: no "loss" sound for a net of exactly 0
                    audio.play("win" if (x["net_rs"] if x.get("true_fill") else x["pnl_pts"]) > 0 else "loss")
                ctx["_lead_push"] = "exit"
        return True                                    # an owner set / released must survive a restart too

    def _publish_lead_cycle(self, ctx):
        """Audio stays immediate. Push one coherent view after all accounts and observers."""
        kind = ctx.pop("_lead_push", None)
        if kind and self._safe("publish " + kind, lambda: self.publish() or True, False):
            self.last_publish = time.monotonic()

    def _summit_feed(self, st, now_s, snap, fut_age):
        """one price into the summit tape: the FUTURE's own bid/ask midpoint (its last price when the quote is
        one-sided), and only while its quote is at most 5 s old, as the study's tape was built. Never the index and
        never a stale price: the day's open on this tape decides rules all day. In the live engine the tape and the
        day's range are saved every two minutes (a restart reads them back; tomorrow's quiet-start rule reads the range)."""
        fid = self.fut_id
        if fid is not None and fut_age is not None and 0.0 <= fut_age <= summit_mod.FUT_MAX_AGE_S:
            b, a, last = float(snap["bid"][fid]), float(snap["ask"][fid]), float(snap["ltp"][fid])
            st.add(now_s, 0.5 * (a + b) if (b > 0 and a >= b) else last)
        if self.mode == "live" and now_s - self._summit_saved >= 20.0:   # 17 Dec: was 120 s; what a kill loses is a hole in the tape
            self._summit_saved = now_s
            # 16 Dec (review): the write (a file swap that can wait on a scanner's lock) runs on its own thread, on a
            # copy of the tape, so the step never waits for the disk. One save at a time: a slow one is skipped over.
            th = getattr(self, "_summit_saver", None)
            if th is None or not th.is_alive():
                cp, where = st.snapshot(), summit_mod.folder()
                def save_snapshot():
                    if cp.k >= 0 and not cp.save(where):
                        log("SUMMIT history checkpoint failed, retry at next checkpoint")
                    # Only the old tape object changes if the day rolls while saving.
                    # Reuse the checkpoint's successful read instead of a signal-time read.
                    if not getattr(st, "prior", None) and getattr(cp, "saved_prior", None):
                        st.prior = cp.saved_prior
                self._summit_saver = threading.Thread(target=save_snapshot, name="apex-summit-save", daemon=True)
                self._summit_saver.start()

    def _conductor_view(self):
        c = getattr(self, "conductor", None)
        if c is None:
            return None
        cb = self.books.get(conductor_mod.BOOK)
        alignment = None
        # A failed step can leave the preceding position intact. Never label it current.
        faults = getattr(self, "_account_faults", {})
        tick = getattr(self, "now_s", None)
        lead_error = tick is not None and faults.get(conductor_mod.BOOK) == tick
        if cb and cb.pos and self.champion == conductor_mod.BOOK and not lead_error:
            alignment = self._safe("conductor alignment", lambda: alignment_mod.view(c, self.books, self.day, True))
            failed = getattr(self, "_peer_faults", None)
            if alignment and failed and tick is not None:
                for row in alignment["rows"]:
                    if failed.get(row["instance"]) == tick:
                        row.update(state="unavailable", rr=None, strike=None, pending=False, stale=True)
        parallel = []
        # 23 Dec (docs/187): from config.PAIR_FROM the live account is the pair and the panel lists it with its four
        # shadows (config.panel_books); every row carries its own plain `label`, so the page needs no name table.
        if config.SUMMIT_LIVE_PARALLEL and ("entry" in getattr(c, "features", ())
                                            or isinstance(c, conductor_mod.PairConductor)):
            from .engine.summit_net import balance, dashboard_summary
            from .engine import truefill
            paired = config.pair_on(self.day)
            for name in config.panel_books(self.day):
                # the row's own name for the page; an earlier day publishes none and the page keeps its own table
                label = {"label": config.PAIR_LABELS.get(name, name)} if paired else {}
                try:
                    b = self.books.get(name)
                    active = b is not None and (name == conductor_mod.BOOK or name in self.shadow_conductors)
                    fault_at = faults.get(name)
                    failed_now = tick is not None and fault_at == tick
                    if failed_now or (active and (b.name != name or b.day != self.day)):
                        parallel.append(dict(book=name, **label, active=False, accounting=None, holding=None,
                                             fault_at=fault_at, unavailable="Account step failed" if failed_now
                                             else "Account identity mismatch"))
                        continue
                    net_cash = balance(b.trades) if active and b.trades else None
                    latest = (b.pos or b.trades[-1]) if active and (b.pos or b.trades) else {}
                    funded = latest.get("funded") or {}
                    accounting, priced, depth_net = dashboard_summary(b) if active else (None, 0, None)
                    if accounting is not None:
                        # Keep the cache private even when a downstream reader annotates its copy.
                        accounting = accounting.copy()
                        if accounting["pending"] is not None:
                            accounting["pending"] = accounting["pending"].copy()
                    policy = c if name == conductor_mod.BOOK else self.shadow_conductors.get(name)
                    parallel.append(dict(book=name, **label, active=active, fault_at=fault_at,
                                         **({"policy": getattr(policy, "policy", None)} if paired else {}),
                                         activity=dict(getattr(policy, "_ui_activity", None) or {}),
                                         trades=len(b.trades) if active else None,
                                         funded_net=round(net_cash-config.START_CAPITAL, 2) if net_cash is not None else None,
                                         funded_missing=funded.get("missing"), funded_qty=funded.get("qty"),
                                         accounting=accounting,
                                         fills=truefill.legs(b.trades) if active else None,
                                         true_fills=truefill.active(self.day),
                                         depth_priced=priced, depth_net=depth_net,
                                         holding=bool(active and b.pos), pending=bool(active and b.ctl.get("owner")),
                                         # docs/181 section 2: "gross" is the change in capital. From the true-fill
                                         # day that is AFTER charges, so the row now says which, and repeats the
                                         # figure under an honest name. "gross" stays for older page builds.
                                         # docs/184 (183 C-02): "net_order_book" only while every leg was through the
                                         # order book, else "net_estimated"; plus the account's own wins and bridge.
                                         **account_basis(b, truefill.active(self.day), active),
                                         capital_change=round(b.capital-config.START_CAPITAL, 2) if active else None,
                                         gross=round(b.capital-config.START_CAPITAL, 2) if active else None))
                except Exception:
                    # A damaged comparison ledger must not suppress a valid
                    # holding or prevent the other three accounts publishing.
                    self._fault("dashboard account " + name)
                    parallel.append(dict(book=name, **label, active=False, accounting=None, holding=None,
                                         fault_at=getattr(self, "now_s", None),
                                         unavailable="Account data invalid"))
        if parallel:
            ctx = getattr(self, "ctx", None) or {}
            peers = ctx.get("summit_peers") or {}
            from .engine.summit_entry import MIN_PATHS, HORIZON, finite as valid_input
            coverage = peers.get("coverage")
            peer_names = [label for key, label in (("bank","Bank Nifty"), ("fin","Fin Nifty"), ("basket","heavyweights"))
                          if valid_input(peers.get(key)) and
                          (key != "basket" or (valid_input(coverage) and coverage >= .70))]
            tape = ctx.get("entry_tape")
            times = getattr(tape, "times", None)
            span = max(0, int(ctx["now_s"])-times[0]) if times else 0
            turn = self.books.get("summit_turn")
            health = dict(peers=peer_names, tape=tape is not None, activity=getattr(c, "_ui_activity", None),
                          turn_busy=bool(turn and turn.pos),
                          turn_held_s=max(0, int(ctx["now_s"] - turn.pos["t_in"]))
                          if turn and turn.pos and turn.pos.get("t_in") and ctx.get("now_s") else None,
                          history_s=span, required_s=HORIZON*MIN_PATHS+60,
                          paused=bool((ctx.get("blackout") or {}).get("on")))
        else:
            health = None
        return {"inputs": health, "features": sorted(getattr(c, "features", ())),
                "policy": getattr(c, "policy", "conductor"), "fault": getattr(c, "summit_fault", None),
                "members": [{"book": m["book"], "rule": m.get("rule"), "standing": m.get("standing"),
                             "ret_per_trade": m.get("ret_per_trade"), "ret_basis": m.get("ret_basis")} for m in c.members],
                "reason": c.reason, "asof": c.asof, "parallel": parallel, "alignment": alignment,
                "refused_n": len(getattr(c, "refused", ())), "refused": list(getattr(c, "refused", ())[-8:]),   # 16 Dec
                "owner": ((cb.ctl.get("owner") or {}).get("book") if cb else None),
                "src": ((cb.pos or {}).get("src") if cb else None)}

    def _photo_check(self, ctx):
        """8 Nov (owner): the first photograph of the day is counted — fields and docs/27 items — and logged."""
        for name, b in self.books.items():
            if not b.pos and not b.ctl.get("pending_entry"):
                continue
            w = (b.ctl.get("pending_entry") or {}).get("weather_trig") or (b.pos or {}).get("weather_trig")
            if w:
                probs, warns = weather_mod.check_photo(w)
                n = len([k for k in w if k not in weather_mod.SKIP_FIELDS])
                msg = f"first photograph ({name}): {n} fields, version {w.get('v')}"
                if probs:
                    log("WEATHER " + msg + " — INCOMPLETE: " + "; ".join(probs))
                    self.ev("SYSTEM", "WEATHER photograph incomplete: " + "; ".join(probs))
                else:
                    log("WEATHER " + msg + (" · not yet filled: " + ", ".join(warns) if warns else " · every item present"))
                self._photo_checked = True
                return

    def _feed_ohist(self, snap, ctx):
        """1 Hz (t, iv, tbq) per option row for paper.flow_veto; 16 min kept."""
        now = ctx["now_s"]
        if now - self._ohist_t >= 1.0:
            self._ohist_t = now
            tbq = snap["tbq"]
            for o in ctx["options"]:
                i = o["id"]
                q = float(tbq[i]) if tbq is not None else float("nan")
                h = self._ohist.get(i)
                if h is None:
                    h = self._ohist[i] = deque(maxlen=1000)
                b_, a_ = o.get("bid"), o.get("ask")
                mid = (b_ + a_) / 2.0 if (b_ and a_ and a_ >= b_ > 0) else o.get("ltp")
                tq = float(snap["ttq"][i])
                h.append((now, o.get("iv"), q if q == q and q > 0 else None, mid,
                          o.get("delta"), o.get("gamma"), o.get("theta_min"), tq if tq == tq and tq >= 0 else None))
            if ctx.get("spot"):
                sh = self._ohist.get("spot")
                if sh is None:
                    sh = self._ohist["spot"] = deque(maxlen=1000)
                sh.append((now, float(ctx["spot"])))
            if ctx.get("fut"):
                fh = self._ohist.get("fwd")
                if fh is None:
                    fh = self._ohist["fwd"] = deque(maxlen=1000)
                fh.append((now, float(ctx["fut"])))
        ctx["ohist"] = self._ohist

    def _entry_choice(self, b, ctx, gates):
        """The entry decision of one paper book, without filling: (fire, opt, why, msg). Shared by the real entry
        path and the missed-signal recorder's flat twins (7 Nov), so both run exactly the same rules."""
        fire, why = paper.evaluate_entry(b, ctx, gates)
        if not fire:
            return False, None, why, why
        d = paper.entry_dir(b, ctx)
        opt, msg = paper.choose_contract(ctx, d, b)
        if opt and b.p.get("cheap_strike"):
            opt, cnote = paper.cheap_strike(b, ctx, opt)   # 29 Oct night (R4-01): expiry-day lag-cheapest strike
            if cnote:
                why = f"{why} · {cnote}"
        if opt and b.p.get("gt_min"):
            if b.name == "edge_clock":
                clock = self.summit_clock
                ctx = dict(ctx, edge=dict(ctx.get("edge") or {}, v_min30=clock.value()))
            msg = paper.buyer_edge_gate(b, ctx, opt)   # 27 Oct: is gamma worth its theta rent right now?
            if msg:
                opt = None
                for k in paper._SETUP_KEYS_ALL:
                    b.ctl.pop(k, None)              # the setup is skipped, not queued
        if opt and b.p.get("reentry"):
            opt, rmsg = paper.reentry_check(b, ctx, d, opt)   # 27 Oct: after a trailing exit: cheaper / stronger
            if not opt:
                msg = rmsg
                for k in paper._SETUP_KEYS_ALL:
                    b.ctl.pop(k, None)
        if opt and (b.p.get("iv_fall_rel15") is not None or b.p.get("skip_bid_pile")
                    or b.p.get("entry_hi5_veto_pct") or b.p.get("req_move_veto")):
            vmsg = paper.flow_veto(b, ctx, opt)     # 28 Oct night (round 2): IV fall / late bid pile
            if vmsg:
                opt, msg = None, vmsg
                for k in paper._SETUP_KEYS_ALL:
                    b.ctl.pop(k, None)
        if opt and b.p.get("rules"):                # 7 Nov (stage 5): a restricted book's frozen rules (docs/31)
            from .engine import rules as rules_mod
            rmsg = rules_mod.check(b, ctx, opt, why)
            if rmsg:
                opt, msg = None, rmsg
                for k in paper._SETUP_KEYS_ALL:
                    b.ctl.pop(k, None)              # the setup is skipped, not queued, like every entry veto
        return True, opt, why, msg

    def _entry(self, name, b, ctx):
        """The entry decision for one book (unchanged logic). True if a position was opened."""
        if name == "RAW":
            gates = []
        elif name.startswith(learning.GATED_PREFIX):          # the champion + one candidate gate
            gates = self.gates + [name[len(learning.GATED_PREFIX):]]
        else:
            gates = self.gates
        if b.ctl.get("pending_entry"):                            # D-126: a trigger waiting for its first print
            pos, why = paper.try_fill_entry(b, ctx)
            if name == self.champion:
                self.last_reason = why
            if not pos:
                return False
        else:
            fire, opt, why, msg = self._entry_choice(b, ctx, gates)
            if name == self.champion:
                self.last_reason = why
            if not fire:
                return False
            if not opt:
                if name == self.champion:
                    self.last_reason = msg
                return False
            if config.FILL_NEXT_PRINT:
                paper.request_entry(b, ctx, opt, why)
                if name == self.champion:
                    self.last_reason = f"entry pending: waiting for a print on {opt['strike']:.0f} {opt['rr']}"
                return False
            pos = paper.open_trade(b, ctx, opt, why)
            if not pos:
                if name == self.champion:
                    self.last_reason = b.blocked or "entry rejected"      # D-124: never show "Entering" for a rejected entry
                return False
        if name in (self.champion, "RAW"):
            tag = "ENTRY" if name == self.champion else "RAW-ENTRY"
            self.ev(tag, f"BUY {pos['lots']} lots NIFTY {pos['strike']:.0f} {pos['rr']} "
                         f"({pos['expiry']}) @ {pos['entry']:.2f} · {why}")
        if name == self.champion:
            audio.play("entry")
            self._safe("publish entry", self.publish)
        return True

    def _council(self, name, b, ctx):
        """One second of a council book: the strategy class decides, paper.open_trade / close_trade fill."""
        ad = getattr(self, "_council_ad", None)
        if ad is None:
            ad = self._council_ad = {}
        a = ad.get(name)
        if a is None or a.day != self.day:
            from .engine import council
            a = ad[name] = council.Adapter(b.p["council"], self.day, self.w0)
        n0, had = len(b.trades), b.pos
        traded = a.step(self, b, ctx)
        if b.pos and b.pos is not had and getattr(self, "pred", None) is not None:   # 10 Nov (docs/41): record only
            self._safe("pred note", lambda: self._pred_note(name, b, b.pos, ctx))
        if not traded or name not in (self.champion, "RAW"):
            return traded
        champ = name == self.champion
        if len(b.trades) > n0:                         # closed a position
            t = b.trades[-1]
            self.ev("EXIT" if champ else "RAW-EXIT",
                    f"{t['rr']} {t['strike']:.0f} {t['lots']} lots · {t['entry']:.2f} → {t['exit']:.2f} "
                    f"= {t['pnl_pts']:+.2f} pts / ₹{t['pnl_rs']:+,.0f} · {t['reason']} · capital ₹{b.capital:,.0f}")
            if champ:
                audio.play("win" if t["pnl_pts"] > 0 else "loss")
                self._safe("publish exit", self.publish)
        if b.pos and b.pos is not had:                 # opened a position
            pos = b.pos
            self.ev("ENTRY" if champ else "RAW-ENTRY",
                    f"BUY {pos['lots']} lots NIFTY {pos['strike']:.0f} {pos['rr']} "
                    f"({pos['expiry']}) @ {pos['entry']:.2f} · {pos.get('why', 'COUNCIL')}")
            if champ:
                self.last_reason = pos.get("why") or "council entry"
                audio.play("entry")
                self._safe("publish entry", self.publish)
        return traded

    def _live_pressure_state(self):
        if not config.SUMMIT_LIVE_PARALLEL:
            return ()
        return tuple((name, (self.books[name].pos or {}).get("pressure_at"))
                     for name in config.live_books(self.day) if name in self.books)

    def _exit_signature(self):
        """What a restart must not forget about each open position (C-11)."""
        out = []
        for name, b in (self.books or {}).items():
            p = b.pos
            if p:
                out.append((name, p.get("key"), p.get("best"), bool(p.get("trail")), p.get("best_spot"),
                            (p.get("pending") or {}).get("reason"), bool(p.get("stale_exit")),
                            p.get("peak_bid"), p.get("earned_floor_pct")))
        out.sort()  # only open books can contribute, names remain unique
        return tuple(out)

    DEC_MAX_LINES = 3000                         # hard cap per day: a flip-flopping reason cannot fill the disk

    _lp = None
    _pub_tick = None
    SLOW_TICK_MS = 1000.0                        # a tick this long is reported at once, with where the time went
    SLOW_P50_MS = 150.0                          # a minute whose median tick is over this is an event on the dashboard
    _slow_log_t = -1e18
    _slow_ev_t = -1e18
    _stall_seen = 0

    @staticmethod
    def _top_phases(ph, n=6, prefix=None, skip=None):
        """[(name, seconds)] the n largest phases (optionally only those starting with prefix / not with skip)."""
        it = [(k, v) for k, v in ph.items()
              if (prefix is None or k.startswith(prefix)) and (skip is None or not k.startswith(skip))]
        return sorted(it, key=lambda kv: -kv[1])[:n]

    def _tail_sample(self, lp, ms, ph):
        """Attribute a missed 100 ms budget on the same step, not by minute maxima.

        CPU is the main thread only and can be coarse on Windows. The difference
        from elapsed time includes waiting on I/O, scheduling and other threads.
        """
        exclusive = {k: v for k, v in ph.items()
                     if k.startswith("step:") or k in ("publish", "warm save")}
        exclusive["unattributed"] = max(0.0, ms / 1000 - sum(exclusive.values()))
        top = max(exclusive, key=exclusive.get)
        tail = lp.setdefault("tail", {"over100": 0, "over300_by_phase": {}, "worst": []})
        tail["over100"] += 1
        if ms <= 300.0:
            return
        counts = tail["over300_by_phase"]
        counts[top] = counts.get(top, 0) + 1
        worst = tail["worst"]
        if len(worst) >= 5 and worst[-1]["ms"] >= ms:
            return
        cpu = getattr(self, "_thread_ms", None)
        n, reused = getattr(self, "_trigger_stats", (0, 0))
        row = {"mkt": self.now_dt.strftime("%H:%M:%S.%f")[:-3], "ms": round(ms, 2),
               "thread_cpu_ms": round(cpu, 2) if cpu is not None else None,
               "photos": n, "reused": reused,
               "feed_updates_during_tick": getattr(self, "_feed_updates", None),
               "torn_rows": getattr(self.t, "last_torn", None),
               "phases_ms": {k: round(v * 1000, 2) for k, v in self._top_phases(exclusive, 4)},
               "details_ms": {k: round(v * 1000, 2) for k, v in self._top_phases(ph, 5, skip="step:")}}
        worst.append(row)
        worst.sort(key=lambda x: -x["ms"])
        del worst[5:]

    def _loop_stat(self, ms):
        """The engine's own account of its time. Every tick: its phases (step laps, _safe calls, books, save, publish)
        are added to the minute. A tick over SLOW_TICK_MS is logged at once with its largest phases. Each minute: one
        log line (always in a live session; elsewhere only when a tick passed 300 ms), one line in
        data/logs/perf_<day>.jsonl (live always; a replay with APEX_PROFILE=1, per market minute), and self.perf for the
        dashboard. 3 Nov: the first version logged p50 / p95 / max only; on 9 Nov that could not say what was slow."""
        ph, self._ph = (self._ph or {}), {}
        live = self.mode == "live"
        prof = live or os.environ.get("APEX_PROFILE", "") == "1"
        lp = self._lp
        key = time.perf_counter() // 60.0 if live else int((getattr(self, "now_s", 0.0) or 0.0) // 60)
        if lp is None or key != lp["key"]:
            if lp and lp["xs"]:
                self._safe("perf minute", lambda: self._perf_minute(lp, live, prof))
            self._lp = lp = {"key": key, "xs": [], "ph": {}, "mx": {}, "slow": 0,
                             "mkt": self.now_dt.strftime("%H:%M") if hasattr(self, "now_dt") else ""}
            if live:
                lp["first_dt"] = getattr(self, "now_dt", None)
        lp["xs"].append(ms)
        if live:
            try:
                lp["last_dt"] = self.now_dt
                if "phase_calls" not in lp:
                    lp["phase_calls"] = _PhaseCalls()
                lp["phase_calls"].add(ph, self.now_dt, ms, self._one_cpu, self._books_cpu)
            except Exception:
                pass  # Never lose the existing tick statistics to an optional probe.
            self._one_cpu = self._books_cpu = None
        if live and self._pub_tick is not None:
            # Immediate pushes can run inside a step. Keep them out of exclusive
            # phase totals and assign all calls to the minute of the completed tick.
            tick, self._pub_tick = self._pub_tick, None
            try:
                if "publication" in lp:
                    lp["publication"].merge(tick)
                else:
                    lp["publication"] = tick
            except Exception:
                pass
        acc, mx = lp["ph"], lp["mx"]
        for k, v in ph.items():
            acc[k] = acc.get(k, 0.0) + v
            if v > mx.get(k, 0.0):
                mx[k] = v
        if live and ms > 100.0:
            try:
                self._tail_sample(lp, ms, ph)
            except Exception:
                self._fault("slow tick diagnostics")
        if ms > self.SLOW_TICK_MS:
            lp["slow"] += 1
            now = time.monotonic()
            if now - self._slow_log_t >= 5.0:               # at most one such line every 5 s
                self._slow_log_t = now
                laps = ", ".join(f"{k[5:]} {v * 1000:.0f}" for k, v in self._top_phases(ph, 4, prefix="step:"))
                det = ", ".join(f"{k} {v * 1000:.0f}" for k, v in self._top_phases(ph, 5, skip="step:"))
                # 23 Dec: near the step's length = the engine's own work; far under it = the machine was busy elsewhere
                cpu = getattr(self, "_thread_ms", None) if self.mode == "live" else None
                log(f"SLOW TICK {ms:.0f} ms · step parts (ms): {laps or 'none'} · inside (ms): {det or 'none'} · "
                    f"save {self._save_note()}"
                    + (f" · engine's own processor time {cpu:.0f} ms" if cpu is not None else ""))

    def _save_note(self):
        st = self._safe("save status", paper.save_status, None) or {}
        if not st:
            return "status unknown"
        s = f"lag {st.get('lag', 0)}"
        if st.get("last_ms") is not None:
            s += f", last write {st['last_ms']:.0f} ms"
        if st.get("errors"):
            s += f", errors {st['errors']} (last: {st.get('last_error')})"
        if st.get("stale_fixed"):
            s += f", stale cache entries repaired {st['stale_fixed']}"
        return s

    def _perf_minute(self, lp, live, prof):
        xs = sorted(lp["xs"])
        n = len(xs)
        p50, p95, mxv = xs[n // 2], xs[int(n * 0.95)], xs[-1]
        over300 = sum(1 for x in xs if x > 300.0)
        tot = sum(xs) / 1000.0 or 1e-9
        laps = self._top_phases(lp["ph"], 4, prefix="step:")
        det = self._top_phases(lp["ph"], 6, skip="step:")
        st = self._safe("save status", paper.save_status, None) or {}
        self.perf = {"mkt": lp["mkt"], "n": n, "p50": round(p50, 1), "p95": round(p95, 1), "max": round(mxv, 1),
                     "over300": over300, "over1000": lp["slow"],
                     "laps": [[k[5:], round(100.0 * v / tot, 1)] for k, v in laps],
                     "top": [[k, round(1000.0 * v / n, 2), round(1000.0 * lp["mx"].get(k, 0.0), 1)] for k, v in det],
                     "save": st, "stalls": getattr(self.guard, "stalls", None)}
        if live or mxv > 300.0:
            log(f"tick time last minute: p50 {p50:.0f} ms, p95 {p95:.0f} ms, max {mxv:.0f} ms over {n} ticks "
                f"(over 300 ms: {over300}, over 1 s: {lp['slow']}) · "
                + "share of time: " + ", ".join(f"{k[5:]} {100.0 * v / tot:.0f} %" for k, v in laps)
                + " · mean ms per tick: " + ", ".join(f"{k} {1000.0 * v / n:.1f}" for k, v in det[:4])
                + f" · save {self._save_note()}")
        if live and p50 > self.SLOW_P50_MS and time.monotonic() - self._slow_ev_t >= 300.0:
            self._slow_ev_t = time.monotonic()
            self.ev("SYSTEM", f"engine slow: median step {p50:.0f} ms in the last minute ({n} steps); "
                              + "most time in " + ", ".join(f"{k[5:]} {100.0 * v / tot:.0f} %" for k, v in laps[:2]))
        if live and (st.get("lag", 0) > 1 or st.get("fails_row", 0) > 0) and st.get("pending_s", 0) > 5.0:
            self.ev("SYSTEM", f"books save is behind: {st.get('lag')} save(s) not on disk for {st.get('pending_s'):.0f} s"
                              + (f" · last error {st.get('last_error')}" if st.get("last_error") else ""))
        if prof and self.day:
            rec = {"wall": datetime.now(config.IST).strftime("%Y-%m-%d %H:%M:%S"), "mkt": lp["mkt"], "n": n,
                   "p50": round(p50, 2), "p95": round(p95, 2), "max": round(mxv, 2), "over300": over300,
                   "over1000": lp["slow"], "sum_ms": round(tot * 1000.0, 1),
                   "ph": {k: [round(1000.0 * v / n, 3), round(1000.0 * lp["mx"].get(k, 0.0), 2)]
                          for k, v in self._top_phases(lp["ph"], 40)},
                   "save": st}
            if live:
                try:
                    rec["phase_calls"] = (lp.get("phase_calls") or _PhaseCalls()).report()
                except Exception:
                    pass
                rec["tail"] = lp.get("tail", {"over100": 0, "over300_by_phase": {}, "worst": []})
                rec["avwap_journal_errors"] = getattr(getattr(self, "avwap", None), "journal_errors", 0)
                try:
                    # The old HH:MM label loses up to 59 seconds of bucket offset.
                    # Join the supervisor by perf_counter minute, even across wall clock changes.
                    rec["monotonic_minute"] = int(lp["key"])
                    for field in ("first", "last"):
                        dt = lp.get(field + "_dt")
                        if isinstance(dt, datetime):
                            rec[field + "_ist"] = dt.isoformat(timespec="milliseconds")
                except Exception:
                    pass
                try:
                    rec["book_commits"] = paper.completed_writes()
                except Exception:
                    pass  # Keep ordinary minute statistics if the optional writer probe fails.
                try:
                    rec["publication"] = (lp.get("publication") or _PublicationStats()).report()
                except Exception:
                    pass  # Preserve the ordinary minute record even if the optional probe fails.
            _append_jsonl(os.path.join(config.LOG_DIR, f"perf_{self.day}.jsonl"), rec)

    def _tape_decision(self, ctx):
        """C-34: the champion's reason path, one line whenever its reason class changes."""
        champ = self.books.get(self.champion)
        why = self.last_reason
        fired = bool(champ and champ.pos and champ.pos.get("t_in") == ctx["now_s"])
        cls = reason_cls(why, fired)
        if cls == self._dec_cls or self._dec_n >= self.DEC_MAX_LINES:
            return
        self._dec_cls = cls
        self._dec_n += 1
        dom = ctx.get("domino") or {}
        ep = ctx.get("episode") or {}
        dr = ep.get("dir") or dom.get("dir") or 1
        rec = {"t": ctx["now_s"], "time": ctx["now_dt"].strftime("%H:%M:%S"), "cls": cls, "reason": why,
               "z": fnum((dom.get("z") or 0.0) * dr, 2),
               "S": fnum(dom.get("S_up") if dr > 0 else dom.get("S_dn"), 3),
               "moved": fnum(abs(ctx["fut"] - ep["fut0"]), 1) if ep.get("fut0") else None,
               "ep": ep.get("id"), "iv_rise": fnum(ctx.get("iv_rise_since_onset"), 2),
               "iv_rise_interp": fnum(ctx.get("iv_rise_interp"), 2),
               "edge": edge_mod.signed(ctx.get("edge"), dr)}       # D-136
        if self._dec_n == self.DEC_MAX_LINES:
            rec["capped"] = True
        _append_jsonl(os.path.join(config.PAPER_DIR, f"decisions_{self.day}.jsonl"), rec)

    # ── publish ────────────────────────────────────────────────────────────
    def _summit_odds(self, position, quote, now):
        if not config.SUMMIT_LIVE_PARALLEL or self.champion != conductor_mod.BOOK:
            return None
        from .engine.summit_odds import chance
        return chance(self.day, position, quote, now, blackout=bool(self.ctx.get("risk_only")
                      or (self.ctx.get("blackout") or {}).get("on")))

    def _display_hints(self, state, champ):
        book = state.get("book")
        if book is not None and champ is not None:
            from .engine.summit_net import balance
            book["capital_exact"] = float(champ.capital) if math.isfinite(champ.capital) else None
            book["funded_cash"] = (self._safe("funded display balance", lambda: balance(champ.trades))
                                   if self.champion == conductor_mod.BOOK else None)
        if self.mode != "live":
            return
        now = self.now_s
        atm, ts = state.get("atm"), getattr(self, "_fwd_t", None)
        atm_hint = 0
        if atm and ts and 0 <= now-ts <= 3 and 0 < atm < 500000 and atm % config.STRIKE_STEP == 0:
            atm_hint = int(ts) * 1_000_000 + int(atm)
        p = state.get("pos") or {}
        held_hint = 0
        strike, rr = p.get("strike"), p.get("rr")
        if (strike and 0 < strike < 500000 and not strike % config.STRIKE_STEP and rr in ("CE", "PE")
                and not p.get("unresolved") and p.get("key") == f"NIFTY|OPT|{self.w0}|{int(strike)}|{rr}"):
            held_hint = int(now) * 1_000_000 + 2*int(strike) + int(rr == "PE")
        self.t.set("display_atm", atm_hint)
        self.t.set("display_held", held_hint)

    def _publish_counters(self):
        try:
            cpu = time.thread_time_ns()   # main thread only, coarse on Windows
        except Exception:
            cpu = None
        try:
            msgs = int(self.t.c("msgs"))
        except Exception:
            msgs = None
        return cpu, msgs

    def publish(self):
        snap = self.m.snap
        if snap is None or not self.items:
            return
        probe = self.mode == "live"
        if probe:
            cpu0, msgs0 = self._publish_counters()
            t0 = _publish_clock()
        ctx = self.ctx or {}
        heroes = []
        oi5 = self.oi_hist[0][1] if self.oi_hist else {}
        chg5 = self.m.change(self.m.ltp, 5)
        oi = None
        for i, rr, k in self.heroes():
            if oi is None:
                oi = snap["oi"]
            g = self.greek.get(i, {})
            heroes.append({
                "id": i, "rr": rr, "strike": k, "ttq": _display_quantity(self.m.ttq[i, self.m.k]),
                "iv": g.get("iv"), "delta": g.get("delta"), "theta": g.get("theta_min"), "vega": g.get("vega"), "gamma": g.get("gamma"),
                "sb": _display_quantity(self.m.sb[i, self.m.k]), "ss": _display_quantity(self.m.ss[i, self.m.k]),
                "sbo": _display_quantity(self.m.sbo[i, self.m.k]), "sso": _display_quantity(self.m.sso[i, self.m.k]),
                "cls_b": CLS[int(self.flow.cls_b[i])], "cls_s": CLS[int(self.flow.cls_s[i])],
                "cls_bo": CLS[int(self.flow.cls_bo[i])], "cls_so": CLS[int(self.flow.cls_so[i])],
                "imb_q": fnum(self.flow.imb_q[i], 2), "imb_o": fnum(self.flow.imb_o[i], 2),
                "imb_t": fnum(self.flow.imb_t[i], 2), "lead": fnum(self.flow.lead[i], 2),
                "avg_b": _display_quantity(self.flow.avg_b[i]), "avg_s": _display_quantity(self.flow.avg_s[i]),
                "agg_b": _display_quantity(self.flow.agg_b[i]), "agg_s": _display_quantity(self.flow.agg_s[i]),
                "vol_s": _display_quantity(self.flow.vol_s[i]),
                "oi_chg": _display_quantity(float(oi[i]) - oi5.get(i, np.nan)),
                "run_up": fnum(self.flow.run_score(i, 1 if rr == "CE" else -1, self.m, chg5), 2),
            })
        dom = self.domino.state if self.domino else {}
        tiles = list(dom.get("tiles", []))
        eq = []
        # Reuse field views within this snapshot only. A registry without
        # equities or stock futures need not supply the corresponding fields.
        prices = closes = None
        for it in self.items:
            if it["kind"] != "eq":
                continue
            i = it["id"]
            if prices is None:
                prices = snap["ltp"]
            ltp = float(prices[i])
            if closes is None:
                closes = snap["close"]
            prev = float(closes[i])
            fid = self.key.get(f"{it['sym']}|FUT")
            row = {"sym": it["sym"], "group": it.get("group"), "wn": it.get("wn"), "wb": it.get("wb"), "wf": it.get("wf"),
                   "id": i, "fid": fid, "wtag": it.get("wtag"),
                   "chg": fnum((ltp / prev - 1) * 100, 2) if prev > 0 and ltp > 0 else None,
                   "cls_b": CLS[int(self.flow.cls_b[i])], "cls_s": CLS[int(self.flow.cls_s[i])],
                   "agg": _display_quantity(self.flow.agg_b[i] - self.flow.agg_s[i])}
            if fid is not None and oi is None:
                oi = snap["oi"]
            row["fut_oi_chg"] = _display_quantity(float(oi[fid]) - oi5.get(fid, np.nan)) if fid is not None else None
            eq.append(row)
        champ = self.books.get(self.champion)
        cb = self.books.get(conductor_mod.BOOK)
        pos_pending = None
        if champ and not champ.pos:
            pe = champ.ctl.get("pending_entry")
            if pe:
                pos_pending = {"key": pe.get("key"), "time": pe.get("time"), "why": pe.get("why"), "book": self.champion}
            elif cb and cb.ctl.get("owner"):
                own = cb.ctl["owner"]
                pos_pending = {"key": own.get("key"), "time": own.get("time"), "why": own.get("why"), "book": own.get("book")}
        pos = None
        if champ and champ.pos:
            p = dict(champ.pos)  # publication must never change exit state or the row id
            o = (ctx.get("by_key", {}).get(p["key"]) if ctx else None)
            if o and o["id"] != p["id"]:
                p["id"] = o["id"]                   # follow the contract if its row moved
            usable = (o and o.get("ltp") and o.get("age") is not None and 0 <= o["age"] <= config.EXIT_QUOTE_STALE_S
                      # screen only: while the guard lets stops act on these prices, the page shows them too (25 Dec)
                      and (not (ctx.get("blackout") or {}).get("on") or (ctx.get("blackout") or {}).get("exits_ok")))
            last = (o.get("ltp") if usable else None) or p.get("last") or p["entry"]
            peak_pts = p.get("peak_pts", 0.)
            best_prem = p.get("best_prem") or p["entry"]
            p["mark_stale"] = not bool(usable)
            pos = dict(p, last=last, pnl_pts=round(last - p["entry"], 2),
                       pnl_rs=round((last - p["entry"]) * p["qty"], 0),
                       peak_pts=peak_pts, best_prem=best_prem,
                       g=self.greek.get(p["id"], {}))
            pos.pop("advisors", None)
            for _k in ("weather_trig", "edge_trig", "weather_hold"):   # 10 Dec: entry photographs, ~15 KB a publish, read by
                pos.pop(_k, None)                                      # nothing on the page (they stay on the saved trade)
            # display-only extras for the dashboard (nothing below feeds a decision)
            fut_now, stop = ctx.get("fut"), p.get("stop_fut")
            zero_dte = p.get("expiry") == self.now_dt.date().isoformat()
            # 13 Dec: the account's trade runs on the rules of the book that gave it (pos["src"]), so the screen reads
            # that book's parameters, not the Conductor's own (which showed a lock and a flatten time no trade had)
            sp = getattr(self.books.get(p.get("src")), "p", None) or champ.p or {}
            if p.get("exit_plan") in ("premium", "structure"):
                sp = config.VARIANTS[summit_mod.PULL if p["exit_plan"] == "premium" else summit_mod.FILL]
            if sp.get("spot_trail"):                        # D-124: the spot book's stop is on spot
                fut_now, stop = ctx.get("spot"), p.get("stop_spot")
            council = bool(sp.get("council"))
            premium_only = bool(sp.get("prem_tgt") and not p.get("fill"))
            if premium_only:
                pos.update(stop_spot=None, target_spot=None, premium_stop_pct=sp.get("prem_stop"),
                           premium_target_pct=sp["prem_tgt"])
                stop = None
            if council:                                     # 3 Nov: a council book never runs the spot trail or the
                fut_now, stop = ctx.get("fut"), None        # profit lock; its real rules are in pos["rules"]
            pos.update(d_star=None if council or premium_only else (sp.get("spot_trail") or sp.get("d_star")),
                       fut_now=fnum(fut_now, 2),
                       on_spot=bool(sp.get("spot_trail")) and not council and not premium_only,
                       hard_stop_pct=None if council or premium_only else (sp.get("prem_hard_stop") or None),   # 23 Dec: shown beside the Nifty stop
                       lock_pct=None if council else sp.get("lock_pct"),
                       lock_trail_pct=None if council else sp.get("lock_trail_pct"),
                       spot_now=fnum(ctx.get("spot"), 2),
                       stop_pts=fnum((fut_now - stop) * p["dir"], 2) if fut_now is not None and stop is not None else None,
                       hold_s=fnum(self.now_s - p["t_in"], 0),
                       ret_pct=fnum(100.0 * (last - p["entry"]) / p["entry"], 2) if p["entry"] else None,
                       time_exit=(p.get("rules") or {}).get("flat_at") or
                                 "%02d:%02d" % min(tuple(config.ZERO_DTE_FLATTEN if zero_dte else config.flatten_at(self.now_dt)),
                                                   tuple(sp.get("pb_flatten") or (23, 59))))
            if council and not p.get("rules"):
                pos.pop("time_exit", None)              # docs/186 C5: no guessed 15:00 before the Council's rules exist
            if p.get("exit_plan") in ("premium", "structure") or (p.get("exit_plan") == "source" and not council):
                # docs/186 C2 (display only): the hold limit paper.check_exit applies under this exit plan.
                # 23 Dec: also when the source book's own exits run (the pair: Pullback leaves after 30 minutes)
                _mh = 0 if (sp.get("fade_switch") or sp.get("gen")) else (sp.get("max_hold_s") or 0)
                _mh0 = (sp.get("dte0_max_hold_s") or 0) if zero_dte else 0
                _lim = [v for v in (_mh, _mh0) if _finite_number(v) and v > 0]
                if _lim:
                    pos["max_hold_s"] = min(_lim)
            if pos.get("conviction"):
                try:
                    from .engine.trade_conviction import get_live_holding_status
                    pos["live_status"] = get_live_holding_status(pos, last)
                except Exception:
                    pass
            try:                                        # 12 Dec (docs/130): the held trade's counted chance of ending in profit
                from .engine import winchance
                reading = self._summit_odds(p, o, self.now_s)
                if reading is None:
                    bid_now = (o or {}).get("bid")
                    if (bid_now and 0 < bid_now <= (o.get("ask") or 0) and o.get("age") is not None
                            and 0 <= o["age"] <= 5 and not (ctx.get("blackout") or {}).get("on")):
                        reading = winchance.chance(winchance.load(), p.get("src") or getattr(champ, "name", None),
                                                   100.0 * (bid_now / p["entry"] - 1.0), self.now_s - p["t_in"])
                pos["win_chance"] = reading
            except Exception:
                pass
        if probe:
            t1 = _publish_clock()
        state = {
            "mode": self.mode, "now": self.now_dt.strftime("%Y-%m-%d %H:%M:%S"),
            "phase": config.session_phase(self.now_dt),
            "fo_close": "%02d:%02d" % config.MARKET_CLOSE,
            "expiry_close": ("%02d:%02d" % config.EXPIRY_CLOSE) if str(self.w0)[:10] == self.now_dt.date().isoformat() else None,
            "cas_test": bool(getattr(config, "CAS_TEST", False)),
            "entry_window": "%02d:%02d-%02d:%02d" % (config.SUPPRESS_UNTIL + config.last_entry(self.now_dt)),
            "feed": FEED_STATES.get(int(self.t.c("feed_state")), "?"),
            "health": self._safe("health", lambda: self._health_published(snap), None),
            "slice_limit": config.freeze_qty(self.day),
            "hot_p50": fnum(self.t.c("hot_p50_us"), 1), "hot_p99": fnum(self.t.c("hot_p99_us"), 1),
            "msgs_s": fnum(self.t.c("msgs_per_s"), 0), "rest_today": int(self.t.c("rest_today")),
            "reconnects": int(self.t.c("reconnects")), "loop_ms": fnum(self.loop_ms, 1),
            "perf": self.perf,                   # 10 Nov: the last minute's step times and where they went
            "vix": fnum(self.t.c("vix"), 2), "atm": getattr(self, "atm", None), "fwd": fnum(getattr(self, "fwd", None), 1),
            "atm_iv": fnum(self.atm_iv * 100 if getattr(self, "atm_iv", None) else None, 2),
            "iv5": fnum(self.iv_change(300), 2), "w0": self.w0, "w1": self.w1,
            "heroes": heroes, "K_up": fnum(ctx.get("K_up"), 2), "K_dn": fnum(ctx.get("K_dn"), 2),
            "domino": {k: v for k, v in dom.items() if k != "tiles"}, "tiles": tiles, "eq": eq,
            "episode": self.domino.episode_view(self.now_s) if self.domino else None,
            "iv_rise": fnum(ctx.get("iv_rise_since_onset"), 2),
            "atm_iv_interp": fnum(self.atm_iv_interp * 100 if self.atm_iv_interp else None, 2),   # O-1 observer
            "iv_rise_interp": fnum(ctx.get("iv_rise_interp"), 2),                                  # O-1 observer
            "engine_ok_s": self.engine_ok_s,     # C-08: market time of the last step that completed
            "reason": self.last_reason, "advisors": self.advisors,
            "pressure": self.pressure.view(ctx.get("spot") or ctx.get("fut")),
            "chain": self.pressure.chain_view(ctx.get("spot") or ctx.get("fut")),
            "fut": fnum(ctx.get("fut"), 2), "fut_ltp": fnum(ctx.get("fut_ltp"), 2), "spot": fnum(ctx.get("spot"), 2),
            "fut_prev": fnum(snap["close"][self.fut_id], 2) if self.fut_id is not None and snap["close"][self.fut_id] > 0 else None,
            # today's range of the futures (from the feed's session high/low fields; the engine also keeps
            # its own running extremes in case a feed omits them)
            "fut_hi": self._day_hi, "fut_lo": self._day_lo,
            "late": self.lateness(ctx),
            "straddle": self.straddle.view(), "bank": self.bank.view(), "lag": self.lag.view(),

            "gex": self.gex.v,
            "event": event_today(self.day),
            "fut_book": self.fut_book(),
            "episodes_logged": self.eplog.count if self.eplog else 0,
            "force": self.force.view(),
            "params": self.books[self.champion].p if champ else None,
            "spot_range": {"hi": fnum(ctx.get("spot_hi"), 2), "lo": fnum(ctx.get("spot_lo"), 2),   # D-124: what the
                           "age": fnum(ctx.get("spot_age"), 1),                                      # spot books see
                           "swing_last": (champ.ctl.get("swing_last") if champ else None)},
            "champion": self.champion, "gates": self.gates,
            "conductor": self._conductor_view(),   # 8 Nov: the pool and the account's state, for the dashboard
            "voice": (self.voice.v if getattr(self, "voice", None) is not None and not ctx.get("risk_only") else None),
            "forecast": (self._safe("forecast panel", self.pred.panel, None)   # 11 Nov: display only
                         if getattr(self, "pred", None) is not None else None),
            "learning": {k: self.lstate.get(k) for k in ("status", "scoreboard", "champion_since", "retired", "candidates")},
            "controls": list(config.CONTROLS),
            "blackout": self.guard.view(self.now_s),
            "regime": self.regime.view() if getattr(self, "regime", None) else None,
            "quant": self.quant.view() if getattr(self, "quant", None) else None,   # 5 Nov: display only
            "ledger": self.ledger.view() if getattr(self, "ledger", None) else None,
            "commentary": self.commentary.view() if getattr(self, "commentary", None) else None,   # council 5
            "spot_prev": fnum(snap["close"][self.spot_id], 2) if self.spot_id is not None and snap["close"][self.spot_id] > 0 else None,
            "vix_prev": fnum(snap["close"][vi], 2) if (vi := getattr(self, "key", {}).get("INDIAVIX|SPOT")) is not None and snap["close"][vi] > 0 else None,
            "flatten_at": "%02d:%02d" % config.flatten_at(self.now_dt), "lock_pct": config.LOCK_PCT, "lock_trail_pct": config.LOCK_TRAIL_PCT,
            "book": champ.stats() if champ else None, "pos": pos, "pos_pending": pos_pending,
            "trades": [{k: t.get(k) for k in ("time_in", "time_out", "t_in", "trigger_t", "key", "adjustment", "rr", "strike", "lots", "entry", "exit",
                                              "pnl_pts", "pnl_rs", "reason", "capital_after", "ep_type",
                                              "spot_in", "best_spot", "qty", "hold_s", "ret_pct", "entry_bid", "entry_ask", "src",
                                              "lock_armed", "fill_delay_s", "fill_slip", "conviction",
                                              # 23 Dec (docs/181 sections 2 and 8): the account's own money and the
                                              # basis of each leg, so the page can show both price bases side by side
                                              "t_out", "exit_trigger_t", "pressure_delay", "true_fill", "fill_entry", "fill_exit",
                                              "fill_in", "fill_out", "buy_fee", "fees_rs", "net_rs", "unpriced",
                                              "fill_in_why", "fill_out_why",
                                              # docs/184 (183 C-02): the age of the quote a weaker purchase used,
                                              # as the CSV has it; None (unknown) on an order-book purchase
                                              "fill_in_age",
                                              # doc 195: the best points of the rule's price, so the page can say after a
                                              # reload how much of its best a sold trade gave back. Display only.
                                              # Existing ClosedTrade samples for the paper ledger. No tick work.
                                              "peak_pts", "worst_pts", "peak_t")}
                       for t in (champ.trades[-25:] if champ else [])][::-1],
            "events": list(self.events)[:60],
        }
        # Only enrich the public copies. A missing quote must never abort publication.
        self._safe("dashboard quotes", lambda: attach_quotes(
            state, snap, self.now_s, self.fut_id, ctx.get("fut_age"), getattr(self.pressure, "expiry", None),
            getattr(self, "_fwd_t", None), self._session_open_epoch(), getattr(self.pressure, "chain_ns", None)))
        self._safe("dashboard hints", lambda: self._display_hints(state, champ))
        if probe:
            t2 = _publish_clock()
        raw = self._slow_parts()     # 11 Nov: big, slow parts encoded once a second
        if probe:
            t3 = _publish_clock()
        self.blob.write_state(state, raw=raw)
        if probe:
            try:
                t4 = _publish_clock()
                cpu, msgs = self._publish_counters()
                cpu = cpu - cpu0 if cpu is not None and cpu0 is not None else None
                updates = msgs - msgs0 if msgs is not None and msgs0 is not None else None
                phases = t1 - t0, t2 - t1, t3 - t2, t4 - t3
                if self._pub_tick is None:
                    self._pub_tick = _PublicationStats()
                if getattr(self.blob, "last_state_oversize", False):
                    self._pub_tick.oversize += 1
                else:
                    self._pub_tick.add(t4 - t0, self.now_dt, cpu, updates, phases)
            except Exception:
                pass  # Timing is optional. A completed publication must still count for scheduling.

    PUBLISH_SLOW_S = 1.0          # the straddle series, the ideas board and the book table: re-encoded at most this often

    def _slow_parts(self):
        """11 Nov (owner: "lightning fast"): three parts of the state are big (31, 11 and 12 KB of the 80 KB) and change
        slowly: the straddle chart's series (a point every few seconds), the ideas board and the per-book table. They
        were rebuilt and re-encoded at every publish. Now at most once a second, as JSON text that
        write_state splices in. Same keys and same shapes for the dashboard: straddle_watch.series is put back
        inside straddle_watch."""
        from .table import dumps_part
        now = time.monotonic()
        c = getattr(self, "_slow", None)
        if c is None or now - c["t"] >= self.PUBLISH_SLOW_S:
            ideas = self._safe("ideas view", self.ideas.view, None) if getattr(self, "ideas", None) else None
            series, cells = _watch_series_part(list(self.watch.series), c)
            ideas = dumps_part(ideas)
            variants, entries = _variant_part(self.books, c)
            c = self._slow = dict(t=now, series=series, cells=cells, ideas=ideas,
                                  variants=variants, variant_rows=entries)
        sw = dumps_part(self.watch.view(series=False))
        sw = sw[:-1] + ("," if len(sw) > 2 else "") + '"series":' + c["series"] + "}"
        return {"straddle_watch": sw, "ideas": c["ideas"], "variants": c["variants"]}

    def run(self):
        try:
            self._start_minute_workers()
            self._run_loop()
        finally:
            if hasattr(self, "_minute_workers"):
                late = self._stop_minute_workers()
                if late:
                    try:
                        log(f"stop: minute panels still busy {late}")
                    except Exception:
                        pass  # Preserve the original loop failure.

    def _run_loop(self):
        from .feed_core import source_hash
        comparison = getattr(self, "_shadow24", None)
        log(f"starting in {self.mode} mode · code {source_hash()}")
        src = audio.init(log)
        log(f"audio: {src}" if src else "audio: off")
        while not int(self.t.c("stop")):
            self.load_registry()
            if self.items:
                break
            time.sleep(0.2)
        last_vt = 0
        settled = self.mode != "live"
        while not int(self.t.c("stop")):
            lock = self.mode == "replay" and int(self.t.c("lockstep"))
            if lock:
                # D-105: one step per published boundary of virtual time — deterministic at any speed
                while not int(self.t.c("stop")) and int(self.t.c("feed_state")) != 7:
                    vt = int(self.t.c("now_ns"))
                    if vt > last_vt:
                        break
                    time.sleep(0.0002)
                last_vt = int(self.t.c("now_ns"))
            t0 = time.perf_counter()
            if self.mode == "live":
                cpu0 = time.thread_time()
                msgs0 = int(self.t.c("msgs"))
                self._trigger_stats = (0, 0)
            ok = self.tick()
            if lock:
                self.t.set("eng_vt_ns", last_vt)
            if not ok:
                if lock:
                    continue
                time.sleep(0.5)
            # The trade, save, heartbeat and dashboard cycle has completed.
            # The hand-off runs before the pass is timed, so its cost is inside
            # loop_ms, the SLOW TICK lines and the page. Never wait for the comparison.
            if comparison is not None and not comparison.paused:
                try:
                    comparison.after_step(self, ok, t0)
                except Exception as exc:
                    try:
                        comparison.fail(2)             # tell the worker, so its page stops saying "Tracking"
                    except Exception:
                        pass
                    comparison = None
                    log(f"SHADOW 24 handoff disabled: {type(exc).__name__}")
            self.loop_ms = (time.perf_counter() - t0) * 1000
            if self.mode == "live" and self.loop_ms > 300.0:
                self._thread_ms = (time.thread_time() - cpu0) * 1000
                self._feed_updates = int(self.t.c("msgs")) - msgs0
            self._loop_stat(self.loop_ms)
            if ok and not settled:                   # after the first completed step: it builds the day and every book
                settled = True
                self._safe("settle memory", _settle_memory)
            if int(self.t.c("feed_state")) == 7 and self.mode != "live":   # replay finished
                break
            if lock:
                continue
            speed = max(float(self.t.c("speed")), 1.0)
            time.sleep(max(0.1 / speed - (time.perf_counter() - t0), 0.005))
        self.stop_path()

    def day_is_over(self):
        """True when nothing more can trade today, so a stop may close and learn the day. 10 Nov: on 9 Nov the session
        was stopped at 15:32, before the 15:40 close, so the day was neither closed nor learned. After the flatten
        time (15:40 from 7 Dec) with every book flat there is nothing left to wait for: a restart the same day reloads the same
        books and end_day() never learns a day twice."""
        if self.mode != "live":
            return True
        hm = config.hm(self.now_dt)
        if hm >= config.mins(config.MARKET_CLOSE):
            return True
        return hm >= config.mins(config.flatten_at(self.now_dt)) and not any(b.pos for b in self.books.values())

    def stop_path(self):
        """The clean stop: books to disk first (verified), then the logs, then the day if it is over. Every stage says
        so in the log, and the supervisor waits for "stopped" (run_apex.ENGINE_STOP_S)."""
        t0 = time.perf_counter()
        if self.books:
            log("stop requested: saving the books")
            self.t.set("engine_hb_ns", time.time_ns())           # still alive, for the supervisor
            ok = self._safe("stop: save books", lambda: paper.save_books(self.books, self.day, full=True) or True, False)
            st = self._safe("save status", paper.save_status, None) or {}
            log(f"stop: books {'saved' if ok else 'NOT SAVED'} in {(time.perf_counter() - t0) * 1000:.0f} ms"
                + (f" · {st.get('stale_fixed')} stale cached trade(s) repaired" if st.get("stale_fixed") else "")
                + (f" · last error {st.get('last_error')}" if not ok and st.get("last_error") else ""))
            if self.mode == "live" and config.SUMMIT_LIVE_PARALLEL:
                self._safe("stop: final checkpoints", self._finish_checkpoints)
            card = getattr(self, "_tc_writer", None)
            if card is not None:
                self._safe("stop: trade card", lambda: card.join(timeout=1))
                if card.is_alive():
                    log("stop: trade card writer still busy")
            if self.eplog:
                self._safe("stop: episode log", self.eplog.close)
            self._safe("stop: straddle watch", self.watch.close)
            if getattr(self, "ideas", None) is not None:
                self._safe("stop: ideas", self.ideas.close)
            if getattr(self, "ledger", None) is not None:
                self._safe("stop: ledger", self.ledger.close)
            if self.day_is_over():
                log(f"stop: closing and learning day {self.day}")
                self.t.set("engine_hb_ns", time.time_ns())
                try:                                 # the stop path must always reach "stopped"
                    self.end_day(force=True)
                except Exception:
                    log("end_day at stop: " + traceback.format_exc())
            else:
                log(f"stop: day {self.day} left open (the session is not over; a restart continues it)")
        journal = getattr(getattr(self, "avwap", None), "close_journal", None)
        if journal is not None:
            self._safe("stop: AVWAP journal", journal)
        self._safe("stop: account logs", lambda: self._account_logs(False))
        self._safe("stop: publish", self.publish)
        writer = getattr(self, "_shadow_writer", None)
        if writer is not None:
            self._safe("stop: shadow display", writer.close)
        log(f"stopped ({time.perf_counter() - t0:.1f} s after the stop request)")

    def tick_nopublish(self):
        """T02: one step without the wall-clock publish (apex/replay_fast.py publishes on market time)."""
        if self._ph is None:
            self._ph = {}
        try:
            self.load_registry()
            self.step()
        except DayNotStarted as e:                   # 15 Nov: said once a minute, never as a healthy heartbeat
            if time.monotonic() - getattr(self, "_dns_said", -1e9) >= 60.0:
                self._dns_said = time.monotonic()
                log(f"ENGINE NOT RUNNING: the day could not be started ({e}). Nothing trades; "
                    f"the start is retried every {START_RETRY_S:.0f} s")
            return False
        except Exception:
            log(traceback.format_exc())
            return False
        self.engine_ok_s = getattr(self, "now_s", None)
        self.t.set("engine_hb_ns", time.time_ns())
        return True

    def tick(self):
        """One loop iteration. C-08: the heartbeat (engine_hb_ns, and engine_ok_s in the state blob)
        advances only when step() completed, so a faulting engine looks stalled, not healthy."""
        if not self.tick_nopublish():
            return False
        try:
            if time.monotonic() - self.last_publish >= PUBLISH_EVERY_S:
                self.last_publish = time.monotonic()
                tp = time.perf_counter()
                self.publish()
                self._ph_add("publish", time.perf_counter() - tp)
            if self.mode == "live" and time.monotonic() - getattr(self, "_last_warm", 0.0) >= getattr(config, "WARM_SAVE_S", 30):
                self._last_warm = time.monotonic()
                tp = time.perf_counter()
                self._save_warm()
                self._ph_add("warm save", time.perf_counter() - tp)
        except Exception:
            log(traceback.format_exc())
            return False
        return True


def main():
    global LOG
    import signal
    signal.signal(signal.SIGINT, signal.SIG_IGN)   # Ctrl+C is the supervisor's: it sets ctrl.stop
    import warnings
    warnings.filterwarnings("ignore", category=RuntimeWarning)   # NaN = "no quote yet"
    mode = sys.argv[1] if len(sys.argv) > 1 else "live"
    LOG = open(os.path.join(config.LOG_DIR, "engine.log"), "a", encoding="utf-8")
    if mode == "live":
        from .host_perf import ensure_live_priority
        ensure_live_priority("apex.engine_main", log)
    t = Table()
    if mode == "live":
        from .publication import LiveStateBlob
        blob = LiveStateBlob()
    else:
        blob = StateBlob()
    eng = Engine(t, blob, mode)
    link = None
    # Off unless the owner switches it on for the session with APEX_SHADOW24=1 (docs/214).
    if mode == "live" and config.PAPER_ONLY and os.environ.get("APEX_SHADOW24", "").strip() == "1":
        try:
            from research.audits.doc210.live_bridge import Link
            link = eng._shadow24 = Link(config, log)
            log(f"SHADOW 24 paper comparison starting. http://127.0.0.1:{config.PORT}/shadow-24")
        except Exception as exc:
            log(f"SHADOW 24 unavailable, primary engine continues: {type(exc).__name__}: {exc}")
    try:
        if mode == "live" and config.FEED_SYNC_DISPATCH:
            from .host_perf import live_dispatch
            with live_dispatch("engine", log):
                eng.run()
        else:
            eng.run()
    finally:
        if mode == "live":
            blob.close_signal()
        if link is not None:
            try:
                link.close()
            except Exception as exc:
                log(f"SHADOW 24 shutdown: {type(exc).__name__}: {exc}")


if __name__ == "__main__":
    main()
