"""The Conductor's own voice (13 Nov, owner point 4: "I still have not seen the system's personal commentary on what it
would do at that point of time"). Display only: nothing here is read by any decision.

Once a second, after the Conductor's step, `Voice.view(eng, ctx)` reads (never writes) the lead pool book's c20
strategy object (the smoothed forward, the rolling 20-minute high and low, the pullback arm), the Conductor's own book
(its position and pos["rules"], the real exit levels) and the pool books' veto state, and says in the first person
what the system is waiting for, how close it is, what it would buy, and when it would sell.

Design: docs/research/13nov/R12 (data contract) and R11 (card). The strategy objects are read only: nothing here calls
a strategy method that writes state (c20_8x "rw" writes self.blk inside _pick, so the strike shown is a display copy of
the picker). A fault in here is caught by engine._safe and only empties state["voice"].
"""
import math
import time
from collections import deque

import numpy as np

from .. import book_names, config

# "How close am I": chance the trigger fires within 5 / 10 / 15 minutes from each phase and progress bucket.
# R12 pilot (4 to 6 Nov, every second counted, so the seconds are dependent): a rough guide, not a forecast.
# phaseB_arm_phases.py writes the walk-forward calibration; replace this table with its output when it lands.
P_FIRE = {
    # R12 Phase B (13 Nov): normal days 19 Oct to 11 Nov, every 5th second, fit 19 Oct to 4 Nov and checked 5 to 11 Nov
    # (Brier better than a constant on all 4 test days), pooled here weighted by samples. In the test week ARMED fired
    # about half as often as in the fit window, so these odds lean high.
    "IDLE": [(0.5, (0.01, 0.06, 0.12)), (0.8, (0.02, 0.09, 0.19)), (9.0, (0.02, 0.14, 0.25))],
    "ARMED": [(0.5, (0.09, 0.18, 0.24)), (0.8, (0.22, 0.35, 0.39)), (9.0, (0.25, 0.31, 0.33))],
    "ZONE": [(0.5, (0.74, 0.74, 0.78)), (0.8, (0.92, 0.92, 0.94)), (9.0, (0.95, 0.95, 0.97))],
}
P_FIRE_NOTE = "normal days 19 Oct to 11 Nov; slower in the last week"

# 2 Dec (owner: "I don't understand fully well which book gave that trade"): each pool book in plain words.
# 25 Dec: the words are in the one table, apex/book_names.py.
def book_words(name):
    return {"book": name, "name": book_names.name(name), "short": book_names.short(name), "what": book_names.what(name)}


MODES = ("WAITING", "IMPULSE", "ARMED", "ZONE", "PENDING", "HOLDING", "EXITING", "CLOSED", "STOOD_DOWN", "PAUSED", "OFF")


def _f(x, nd=1):
    try:
        x = float(x)
    except (TypeError, ValueError):
        return None
    return round(x, nd) if math.isfinite(x) else None


def _fin(x):
    try:
        return x is not None and math.isfinite(float(x))
    except (TypeError, ValueError):
        return False


def _cash(x):
    """a finite number of rupees, else None (never a bool or text)."""
    return float(x) if isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x) else None


def _sold_line(t):
    """the card's line for the trade just closed. docs/186 A4: a true-fill account trade's exit and percent are the
    RULE's figures, so they are named as such and the account's cash result follows. Other trades: as before."""
    ret = _f(t.get("ret_pct")) or 0.0
    if not t.get("true_fill"):
        return (f"I sold at {t.get('exit'):.2f} ({ret:+.1f} %) at {t.get('time_out')}, "
                f"{_reason_words(t.get('reason'))}.")
    net = _cash(t.get("net_rs"))
    whole = 0 if net is None else int(abs(net) + 0.5)       # whole rupees, as everywhere on the page (25 Dec)
    acct = ("Account cash result unknown" if net is None else
            f"Account {'−' if net < 0 and whole else '+'}₹{whole:,} after charges")
    return (f"Rule exit {t.get('exit'):.2f} ({ret:+.1f} % at rule prices) at {t.get('time_out')}, "
            f"{_reason_words(t.get('reason'))}. {acct}.")


def _clock(t_open, i):
    return time.strftime("%H:%M", time.localtime(t_open + i)) if _fin(t_open) else None


def _mins(s):
    """seconds as minutes for a label: 1200 -> 20, 150 -> 2.5 (15 Nov review: 150 s was shown as "2 min")."""
    m = s / 60.0
    return int(m) if m == int(m) else round(m, 1)


EXIT_WORDS = {"SL": "my premium stop", "FWD_TRAIL": "my forward trail", "FLOOR": "my profit floor",
              "PREM_TRAIL": "my premium trail", "CLOCK": "the hold clock", "TARGET": "my target",
              "LOCK": "my profit lock", "SPOT_STOP": "my Nifty stop", "SPOT_TARGET": "my Nifty target"}


def _hm(m):
    """minutes since midnight -> HH:MM"""
    m = int(round(m))
    return f"{m // 60:02d}:{m % 60:02d}"


def _p_fire(phase, progress):
    for top, row in P_FIRE.get(phase, ()):
        if progress < top:
            return {"m5": row[0], "m10": row[1], "m15": row[2]}
    return None


def _odds_words(p):
    if p is None:
        return None
    n = p["m10"]
    if n >= 0.75:
        return "almost every time"
    if n >= 0.15:
        return f"about {max(1, round(n * 10))} times in 10"
    if n >= 0.05:
        return "about 1 time in 10"
    return "rarely"


def _managed_quote_status(quote, key):
    """A stale bid may be labelled as old. An invalid bid cannot be shown."""
    from .summit_entry import finite
    if not quote or not key or quote.get("key") != key:
        return "no_bid"
    age, bid, ask = quote.get("age"), quote.get("bid"), quote.get("ask")
    if not finite(age) or age < 0 or not finite(bid) or bid <= 0 or not finite(ask) or ask < bid:
        return "no_bid"
    return "old" if age > config.EXIT_QUOTE_STALE_S else None


class Voice:
    def __init__(self):
        self.v = None
        self._last_i = None
        self._med = (None, None)          # (second, median of c20_9y's IV series) cached every 10 s
        self._level = (None, None, 0.0)   # (shown level, candidate, candidate since) for the exit ladder
        self._level_pk = None             # the position that level belongs to (key, t_in)
        self._closed = None               # the last closed trade, said for 2 minutes after the exit
        self._sn = (None, None, {})       # which side now: (day, the day's band, the day's memo)
        self._cn = (None, {}, None, None)  # conditions for the held trade: (day, the day's memo, position, first seen)

    # ── reading the strategy objects (read only) ────────────────────────────────
    @staticmethod
    def _adapter(eng, name):
        return (getattr(eng, "_council_ad", None) or {}).get(name)

    def _lead(self, eng):
        c = getattr(eng, "conductor", None)
        if c is None:
            return None, None
        from .conductor import BOOK
        day = getattr(c, "day", None)
        if getattr(c, "policy", None) in ("summit", "pair"):     # 24 Dec: the pair follows both books on every kind of day
            # One council adapter cannot represent the full pool.
            return (c.members[0]["book"] if c.members else None), None
        regime_mode = getattr(c, "regime_mode", False) or (getattr(c, "name", None) == BOOK and day and day >= "2026-11-21")
        dte0 = getattr(eng, "dte0", False)
        if not dte0:
            for ad in (getattr(eng, "_council_ad", {}) or {}).values():
                if getattr(getattr(ad, "D", None), "dte0", False):
                    dte0 = True
                    break

        from .conductor import ONLY_POOL, REGIME_V2_FROM, REGIME_V2_NORMAL_BOOKS, REGIME_V2_EXPIRY_BOOKS
        v2 = bool(day and str(day) >= REGIME_V2_FROM)
        for m in (c.members if c is not None else ()):
            book = m["book"]
            if v2 and (regime_mode or getattr(c, "name", None) == BOOK):
                allowed = REGIME_V2_EXPIRY_BOOKS if dte0 else REGIME_V2_NORMAL_BOOKS
                if book not in allowed:
                    continue
                ad = self._adapter(eng, book)
                if ad is not None and getattr(ad, "strat", None) is not None:
                    return book, ad
                return book, ad
            if regime_mode and day and day >= "2026-11-21":
                if not dte0 and book not in ("t28_fill", "t28_fwd", "adv_expand"):
                    continue
                if dte0 and book in ("t28_fill", "t28_fwd"):
                    continue
            ad = self._adapter(eng, book)
            if ad is not None and getattr(ad, "strat", None) is not None:
                return book, ad
            elif regime_mode and not dte0 and book in ("t28_fill", "t28_fwd"):
                return book, ad
        return None, None

    def _trigger(self, s, D, i):
        """The lead book's trigger state at row i, in points."""
        p = getattr(s, "p", None) or {}
        fs_arr = getattr(s, "fs", None)
        if fs_arr is None or getattr(s, "day", None) != D.day or not (0 <= i < len(fs_arr)):
            return None
        fs = float(fs_arr[i])
        x = getattr(s, "x", None) or {}
        W, L, vmin = int(p.get("W", 1200)), int(p.get("L", 1200)), float(p.get("vmin", 40.0))
        tr = {"mode": "expiry" if D.dte0 else "normal", "pb_entry": float(p.get("pb", 0)) > 0,
              "need_pts": vmin, "window_min": _mins(W), "vel_min": _mins(L),
              "fwd": _f(fs), "t0": _hm(p.get("t0", 556)), "t1": _hm(p.get("t1", 900)),
              "hm": float(D.hm[i])}
        if not math.isfinite(fs):
            tr["no_forward"] = True
            return tr
        qmax, qmin = getattr(s, "qmax", None), getattr(s, "qmin", None)
        hi = float(qmax[0][1]) if qmax else None
        lo = float(qmin[0][1]) if qmin else None
        v = None
        if i >= L and math.isfinite(fs_arr[i - L]):
            v = fs - float(fs_arr[i - L])
        # 15 Nov (review): the strategy also needs a forward W seconds back. After a restart inside the session it has
        # none, so it cannot fire for W seconds: that is warming up too, and the range shown would be the range since
        # the restart. Ready when the first known forward in the window is W seconds old.
        cold = i >= W + 2 and not math.isfinite(fs_arr[i - W])
        ready_i = W + 2
        if cold:
            seg = np.isfinite(np.asarray(fs_arr[i - W:i + 1], dtype=float))
            ready_i = i + (int(np.argmax(seg)) if seg.any() else W)
        tr.update(hi=_f(hi), lo=_f(lo), range_pts=_f(hi - lo) if hi is not None and lo is not None else None,
                  move_pts=_f(v), gap_hi=_f(hi - fs) if hi is not None else None,
                  gap_lo=_f(fs - lo) if lo is not None else None,
                  warm=i < W + 2 or cold, ready_at=_clock(D.t_open, ready_i))
        cool = int(p.get("cool", 60)) - (i - int(getattr(s, "last_exit", -10 ** 9)))
        tr["cool_left_s"] = cool if cool > 0 else 0
        a = getattr(s, "arm", None)
        if a is not None and float(p.get("pb", 0)) > 0:
            sd, base, ext, pbx, t_arm = a[0], float(a[1]), float(a[2]), float(a[3]), int(a[4])
            up = sd == "CE"
            imp = abs(ext - base)
            ret = (ext - pbx) if up else (pbx - ext)
            need = float(p["pb"]) * imp
            mx = float(x.get("PB_DMAX", 0.9)) * imp
            life = min(W, int(x.get("PB_AMAX", W)))
            rs = float(p.get("rs", 5.0))
            res = (fs - pbx) if up else (pbx - fs)
            tr["arm"] = {"side": sd, "impulse_pts": _f(imp), "pullback_pts": _f(ret), "need_pts": _f(need),
                         "max_pts": _f(mx), "pullback_pct": _f(100 * ret / imp, 0) if imp > 0 else None,
                         "need_pct": round(100 * float(p["pb"])), "max_pct": round(100 * float(x.get("PB_DMAX", 0.9))),
                         "since": _clock(D.t_open, t_arm), "age_s": i - t_arm, "expires": _clock(D.t_open, t_arm + life),
                         "left_s": t_arm + life - i, "resume_pts": _f(res), "resume_need": rs,
                         "in_zone": ret >= need,
                         "fire_level": _f(pbx + rs if up else pbx - rs),
                         "drop_level": _f(ext - mx if up else ext + mx),
                         "printing": ret <= 1.0}
        return tr

    def _vetoes(self, eng, D, i, side):
        """Each pool book: ready, busy, or the veto it would apply to a buy on `side` now, with its margin."""
        out = []
        c = getattr(eng, "conductor", None)
        for m in (c.members if c is not None else ()):
            name = m["book"]
            b = eng.books.get(name)
            ad = self._adapter(eng, name)
            row = {"book": name, "ready": True, "veto": None, "text": "ready"}
            if b is None or ad is None:
                row.update(ready=False, text="not running")
                out.append(row)
                continue
            s = ad.strat
            if b.pos or b.ctl.get("pending_entry"):
                row.update(ready=False, text="holding its own copy")
            if hasattr(s, "_y_avg") and getattr(s, "_y_day", None) == D.day and 0 <= i < len(s._y_avg):
                st = int(getattr(s, "_y_st", 0))
                if i - st >= 300 and math.isfinite(s._y_avg[i]):
                    if self._med[0] is None or i - self._med[0] >= 10:
                        h = s._y_avg[st:i]
                        h = h[np.isfinite(h)]
                        self._med = (i, float(np.median(h)) if len(h) else None)
                    if self._med[1] is not None:
                        ex = float(s._y_avg[i]) - self._med[1]
                        row["iv_vs_median"] = _f(ex, 2)
                        if ex > 3.5:
                            row.update(ready=False, veto="iv_rich",
                                       text=f"would refuse: ATM IV {ex:+.1f} pts over its median (limit +3.5)")
                if side and not D.dte0 and row["veto"] is None:
                    try:
                        from .council.c20_9y import wall_ahead
                        d = wall_ahead(D, i, side, 250)
                        if math.isfinite(d):
                            row["wall_pts"] = _f(d)
                            if 0 < d <= 25:
                                row.update(ready=False, veto="oi_wall",
                                           text=f"would refuse: the biggest {'call' if side == 'CE' else 'put'} OI wall is {d:.0f} pts ahead (limit 25)")
                    except Exception:
                        pass
            if hasattr(s, "_si_arm_i") and not D.dte0 and getattr(s, "arm", None) is not None:
                age = i - int(s.arm[4])
                if age > 660 and row["veto"] is None:
                    row.update(ready=False, veto="stale_impulse",
                               text=f"would refuse: the impulse is {age // 60} min old (limit 11)")
            out.append(row)
        return out

    def _would_buy(self, eng, ctx, D, i, side, cb):
        """Display copy of the c20 picker: |delta| >= 0.52, nearest to the target delta, within 3 strikes of ATM."""
        if side not in ("CE", "PE"):
            return None
        k0 = D.atm(i)
        if not _fin(k0):
            return None
        target = 0.65 if D.dte0 else 0.52
        w0 = ctx.get("w0")
        best = None
        for k in (k0 - 150, k0 - 100, k0 - 50, k0, k0 + 50, k0 + 100, k0 + 150):
            o = (ctx.get("by_key") or {}).get(f"NIFTY|OPT|{w0}|{int(k)}|{side}")
            if not o or not o.get("ask") or (o.get("age") or 9e9) > 5:
                continue
            dl = abs(o.get("delta") or 0.0)
            if dl < 0.52:
                continue
            sc = abs(dl - target)
            if best is None or sc < best[0]:
                best = (sc, int(k), o)
        if best is None:
            return None
        _, k, o = best
        ask = float(o["ask"])
        cap = float(getattr(cb, "capital", 0.0) or 0.0)
        lots = int(cap // (ask * config.LOT_SIZE)) if ask > 0 else 0
        return {"strike": k, "rr": side, "ask": _f(ask, 2), "delta": _f(o.get("delta"), 2), "lots": lots,
                "cost_rs": round(lots * ask * config.LOT_SIZE), "approx": bool(D.dte0)}

    # ── which side now (2 Dec, apex/engine/sidenow.py): display only ─────────────────────────────
    def _side_now(self, eng, ctx, cb, D=None, i=None):
        """The four readings, the side they give, the contract to buy on it and the counted record. None outside
        the session or without a forward. Never raises."""
        try:
            from . import sidenow
            if D is None:
                for ad in (getattr(eng, "_council_ad", None) or {}).values():
                    if getattr(ad, "D", None) is not None:
                        D = ad.D
                        break
                if D is None:
                    return None
                i = int(float(ctx.get("now_s") or time.time()) - D.t_open)
            if not (0 <= i < len(D.hm)) or D.hm[i] >= config.mins(config.MARKET_CLOSE):
                return None
            if self._sn[0] != D.day:
                from .council import noise_brk
                self._sn = (D.day, noise_brk.band_for(D.day)[0], {})
            r = sidenow.read(i, D.fwd, self._sn[1], self._sn[2])
            if r is None:
                return None
            r["expiry"] = bool(D.dte0)
            r["record"] = sidenow.record(r["score"], D.dte0) if r["side"] else None
            r["buy"] = self._would_buy(eng, ctx, D, i, r["side"], cb) if r["side"] else None
            return r
        except Exception:
            return None

    # ── conditions for the held trade (3 Dec, apex/engine/conditions.py): display only ───────────────
    def _avwap(self, eng, pos, now):
        """5 Dec: the two five-day AVWAP levels, and for a held trade how far its entry sat from the supportive one
        with both counted records (apex/engine/avwap.py). None without a reading. Never raises."""
        try:
            from . import avwap
            live = getattr(eng, "avwap", None)
            if live is None:
                return None
            pos = pos or {}
            return avwap.card(live, now, pos.get("rr"), pos.get("trigger_t") or pos.get("t_in"))
        except Exception:
            return None

    def _conditions(self, eng, pos, D=None, i=None, now=None):
        """The five readings signed to the held trade, AGAINST / FAVOUR / MIXED, when each was first seen in this
        trade, and the counted record. None without a council day or a forward. Never raises."""
        try:
            from . import conditions
            if D is None:
                for ad in (getattr(eng, "_council_ad", None) or {}).values():
                    if getattr(ad, "D", None) is not None:
                        D = ad.D
                        break
                if D is None:
                    return None
                i = int(float(now or time.time()) - D.t_open)
            if not (0 <= i < len(D.hm)):
                return None
            day, memo, pk, first = self._cn
            if day != D.day:
                memo, pk, first = {}, None, None
            key = (pos.get("key"), pos.get("t_in"))
            if pk != key:
                pk, first = key, {}
            r = conditions.read(i, D, pos.get("rr"), memo)
            if r is None:
                self._cn = (D.day, memo, pk, first)
                return None
            if r["state"] != "MIXED" and r["state"] not in first:
                first[r["state"]] = time.strftime("%H:%M:%S", time.localtime(D.t_open + i))
            self._cn = (D.day, memo, pk, first)
            r["first"] = dict(first)
            r["record"] = conditions.record(r["state"]) if r["state"] != "MIXED" else None
            return r
        except Exception:
            return None

    # ── the held position ──────────────────────────────────────────────────────
    def _council_snapshot(self, eng, pos):
        """Display the actual adapter's fixed levels on the fill step.
        Its first held tick supplies clocks and dynamic trails later."""
        src = pos.get("src")
        if pos.get("exit_plan") != "source" or src not in ("ts_c20_9y", "noise_brk"):
            return pos
        ad = self._adapter(eng, src)
        params = getattr(getattr(ad, "strat", None), "p", None) or {}
        rules = dict(pos.get("rules") or {})
        expiry = getattr(getattr(ad, "D", None), "dte0", None)
        if expiry is not None:
            rules.setdefault("mode", "expiry" if expiry else "normal")
            rules.setdefault("flat_at", "15:00" if expiry else "15:20")
        if params.get("sl"):
            rules.setdefault("sl_pct", 100*params["sl"])
            rules.setdefault("sl_px", pos["entry"]*(1-params["sl"]))
        if src == "ts_c20_9y" and rules.get("mode") == "expiry" and params.get("tp"):
            rules["tp_pct"] = 100*params["tp"]
        return dict(pos, rules=rules)

    @staticmethod
    def _paper_ladder(ctx, pos, now, params):
        """Mirror paper.check_exit's active manager. No distance from a bid
        to a last-print or spot threshold, and no guessed forced-flat time."""
        e = float(pos["entry"])
        held = max(0.0, now - float(pos["t_in"]))
        day = ctx.get("now_dt") or pos.get("plan_day")
        trading_day = day.date().isoformat() if hasattr(day, "date") else str(day)
        expiry = str(pos.get("expiry")) == trading_day and day is not None
        times = [config.flatten_at(day, expiring=expiry)]
        if params.get("pb_flatten"):
            times.append(tuple(params["pb_flatten"]))
        timers = [t for t in (params.get("max_hold_s"), params.get("dte0_max_hold_s") if expiry else 0)
                  if t and t > 0]
        r = dict(flat_at="%02d:%02d" % min(times), held_s=held,
                 clock_left_s=max(0.0, min(timers)-held) if timers else None,
                 peak_pct=100 * (pos["peak_pts"]/e) if _fin(pos.get("peak_pts")) else None)
        levels = []

        def level(kind, label, basis, value):
            if _fin(value) and float(value) > 0:
                levels.append(dict(kind=kind, label=label, price_basis=basis, px=_f(value, 2)))

        target, stop = params.get("prem_tgt"), params.get("prem_stop")
        if pos.get("fill"):
            target, stop = params.get("fill_tgt", 10.), params.get("fill_stop", 7.)
        if target:
            level("TARGET", f"premium target +{target:g} %", "print", e*(1+target/100))
        else:
            pb, orb = pos.get("pb") or {}, pos.get("orb") or {}
            side = pos.get("dir") or (1 if pos.get("rr") == "CE" else -1)
            floor = pos.get("stop_spot")
            goal = pos.get("target_spot")
            if orb:
                floor = orb.get("stop")
                if goal is None and _fin(pos.get("spot_in")):
                    goal = next((v for v, _ in (pos.get("lv_ahead") or [])
                                 if (v-pos["spot_in"])*side >= params.get("orb_gap", 15.)), None)
            elif pb:
                floor = pb.get("origin")
                if _fin(pb.get("ext_px")) and _fin(pb.get("rng")):
                    goal = pb["ext_px"] + side*params.get("pb_ext", 1.)*pb["rng"]
            level("SPOT_STOP", "stop on Nifty", "spot", floor)
            level("SPOT_TARGET", "target on Nifty", "spot", goal)
        stops = [s for s in (stop, params.get("prem_hard_stop")) if s and s > 0]
        if stops:
            stop = min(stops)
            level("SL", f"premium stop -{stop:g} %", "print", e*(1-stop/100))
        if params.get("lock_pct") and params.get("lock_trail_pct"):
            if pos.get("lock_armed"):
                level("LOCK", "profit lock", "print", pos.get("lock_floor"))
            else:
                # Display only. Match the live card's upward paisa rounding.
                # The fresh-price comparison and arming stay in paper.py.
                trigger = math.ceil(e * (1 + params["lock_pct"] / 100) * 100 - 1e-6) / 100
                level("LOCK_ARM", "profit lock starts here", "print", trigger)
        return r, levels

    def _hold(self, ctx, pos, now):
        r = pos.get("rules") or {}
        policy = (pos.get("conviction") or {}).get("execution_policy") or {}
        manager = {"premium": "apex_edge", "structure": "spot_pb45"}.get(pos.get("exit_plan"), pos.get("src"))
        managed = pos.get("exit_plan") is not None
        paper_policy = managed and manager in ("spot_orb45", "apex_edge", "spot_pb45")
        if paper_policy:
            r, paper_levels = self._paper_ladder(ctx, pos, now, config.VARIANTS[manager])
        elif not r and policy.get("source") == "apex_edge":
            e = float(pos["entry"])
            stop = policy.get("premium_stop_pct")
            held = max(0.0, now - float(pos["t_in"]))
            hold = policy.get("max_hold_s")
            r = {"sl_pct": stop, "sl_px": e * (1 - stop / 100) if stop is not None else None,
                 "clock_left_s": max(0.0, hold - held) if hold else None,
                 "held_s": held, "peak_pct": 100 * float(pos.get("peak_pts") or 0) / e}
        o = (ctx.get("by_key") or {}).get(pos.get("key")) or {}
        bid = o.get("bid")
        age = o.get("age")
        # 15 Nov (review): the held price can be old (a feed gap, a stale quote). The card says so and never calls an
        # old price "now"; a sale needs a fresh quote (paper.request_exit waits for one).
        if managed:
            stale = _managed_quote_status(o, pos.get("key"))
            if stale == "no_bid":
                bid = None
        elif not bid:
            stale = "no_bid"
        elif _fin(age) and float(age) > config.EXIT_QUOTE_STALE_S:
            stale = "old"
        else:
            stale = None
        if (ctx.get("blackout") or {}).get("on"):
            stale = "gap"
        pk = (pos.get("key"), pos.get("t_in"), pos.get("src"), pos.get("exit_plan"))
        if self._level_pk != pk:                 # a new position never inherits the last one's level
            self._level_pk, self._level = pk, (None, None, 0.0)
        e = float(pos["entry"])
        dl = abs(float(o["delta"])) if _fin(o.get("delta")) else 0.5
        ret = 100.0 * (bid / e - 1.0) if bid else None
        # docs/186 A4: a true-fill account paid fill_entry, not the rule's entry `e` (display only)
        paid = _cash(pos.get("fill_entry")) if pos.get("true_fill") else None
        paid = paid if paid and paid > 0 else None
        ex = []
        if paper_policy:
            ex.extend(paper_levels)
            ltp, spot = _cash(o.get("ltp")), _cash(ctx.get("spot"))
            up = 1 if pos.get("rr") == "CE" else -1
            for x in ex:                             # 25 Dec: how far each is, so the card can warn before the sale (words only)
                k = x["kind"]
                if k in ("TARGET", "SL", "LOCK") and ltp:
                    x["away_px"] = _f(x["px"] - ltp if k == "TARGET" else ltp - x["px"], 2)
                elif k in ("SPOT_STOP", "SPOT_TARGET") and spot:
                    x["away_spot"] = _f((spot - x["px"]) * up if k == "SPOT_STOP" else (x["px"] - spot) * up)
        elif managed and manager == "ts_c20_9y" and r.get("mode") == "expiry" and r.get("tp_pct"):
            target = r["tp_pct"]
            ex.append(dict(kind="TARGET", label=f"expiry target +{target:g} %", price_basis="bid",
                           px=_f(e * (1+target/100), 2)))
        elif managed and manager == "ts_c20_9y" and r.get("mode") == "normal":
            from .council.c20_9y_st15 import ST
            peak = r.get("peak_bid")
            if _fin(peak) and peak / e - 1 >= ST["PK"]:
                label = "stall test cleared by peak bid"
            else:
                label = (f"stall check from {ST['AFTER']/60:g} min if peak below +{100*ST['PK']:g}% "
                         f"and bid within ±{100*ST['BAND']:g}%")
            ex.append(dict(kind="STALL_CHECK", label=label))
        elif policy.get("source") == "apex_edge" and policy.get("premium_target_pct") is not None:
            target = float(policy["premium_target_pct"])
            ex.append({"kind": "TARGET", "label": f"premium target +{target:g} %",
                       "px": e * (1 + target / 100)})
        if _fin(r.get("sl_px")):
            ex.append({"kind": "SL", "label": f"premium stop -{r.get('sl_pct') or 15:.0f} %", "px": _f(r["sl_px"], 2),
                       "away_px": _f(bid - r["sl_px"], 2) if bid else None})
        if _fin(r.get("trail_px")):
            give, tp = r.get("trail_give"), r.get("trail_pts")
            away_f = (tp - give) if _fin(give) and _fin(tp) else None
            ex.append({"kind": "FWD_TRAIL", "label": f"forward trail {tp:.0f} pts" if _fin(tp) else "forward trail",
                       "fwd_level": _f(r["trail_px"]), "fwd_now": _f(r.get("fwd_now")), "away_fwd": _f(away_f),
                       "away_px": _f(away_f * dl, 2) if away_f is not None else None})
        if _fin(r.get("floor_px")):
            ex.append({"kind": "FLOOR", "label": f"profit floor ({(r.get('floor_kind') or 'floor').lower()})",
                       "px": _f(r["floor_px"], 2), "away_px": _f(bid - r["floor_px"], 2) if bid else None})
        if r.get("pt_armed") and _fin(r.get("pt_trail_px")):
            ex.append({"kind": "PREM_TRAIL", "label": f"premium trail {r.get('pt_give_pct') or 8:.0f} % off the peak",
                       "px": _f(r["pt_trail_px"], 2), "away_px": _f(bid - r["pt_trail_px"], 2) if bid else None})
        if _fin(r.get("clock_left_s")):
            ex.append({"kind": "CLOCK", "label": "time limit", "left_s": int(max(0, r["clock_left_s"]))})
        if r.get("flat_at") or not managed:
            ex.append({"kind": "TIME", "label": "sold at the latest", "at": r.get("flat_at") or "15:20"})
        for row in ex:
            if "px" in row:
                row.setdefault("price_basis", "bid")
        def gap(x):                              # in rupees of premium; a Nifty level's distance goes through the option's delta
            return x["away_px"] if x.get("away_px") is not None else x["away_spot"] * dl
        near = [x for x in ex if x.get("away_px") is not None or x.get("away_spot") is not None]
        nearest = min(near, key=gap) if near else None
        pending = bool(pos.get("pending"))
        near_px = nearest is not None and gap(nearest) <= 0.04 * e
        near_clock = bool(_fin(r.get("clock_left_s")) and r["clock_left_s"] < 300)
        # the exit that is actually close: a price exit within 4 % of the entry, else the clock when it has under
        # 5 minutes left (15 Nov review: the clock used to be announced under the nearest price exit's name)
        near_kind = nearest["kind"] if near_px else ("CLOCK" if near_clock else (nearest["kind"] if nearest else None))
        if pending:
            cand = "EXITING"
        elif near_px or near_clock:
            cand = "NEAR"
        elif _fin(r.get("floor_px")) and r["floor_px"] >= (paid or e):   # docs/186 A4: a true fill's floor vs the price PAID
            cand = "PROTECTED"
        else:
            cand = "HOLD"
        shown, c0, since = self._level
        if cand == "EXITING" or shown is None:
            self._level = (cand, cand, now)
        elif cand != shown:
            if cand != c0:
                self._level = (shown, cand, now)
            elif now - since >= 10:              # a new level must hold 10 s before it is shown (no flicker)
                self._level = (cand, cand, now)
        else:
            self._level = (shown, cand, now)
        floor_arm = r.get("be_arm_pct")
        earned_fl = pos.get("earned_floor_pct")
        if earned_fl is None and _fin(r.get("floor_pct")):
            earned_fl = r["floor_pct"]
        gt_t = pos.get("gt_peak_t")
        stall_s = int(now - gt_t) if (gt_t is not None and now >= gt_t) else None
        held_s = r.get("held_s")
        if held_s is None and pos.get("t_in") is not None:
            held_s = max(0.0, now - float(pos["t_in"]))
        exit_pending = bool(pos.get("pending"))
        true_fill = {}
        if pos.get("true_fill"):                 # docs/186 A4: keys only on a true-fill position; others unchanged
            true_fill["true_fill"] = True
            if paid:
                true_fill.update(fill_entry=_f(paid, 2), acct_ret_pct=_f(100.0 * (bid / paid - 1.0)) if bid else None)
        return {**true_fill, "key": pos.get("key"), "rr": pos.get("rr"), "strike": pos.get("strike"), "lots": pos.get("lots"),
                "exit_plan": pos.get("exit_plan"), "manager": manager, "mark_basis": "top bid",
                "trigger_t": pos.get("trigger_t"), "fill_t": pos.get("t_in"),
                "entry_provenance": (pos.get("conviction") or {}).get("provenance"),
                "entry": _f(e, 2), "bid": _f(bid, 2), "ret_pct": _f(ret), "peak_pct": _f(r.get("peak_pct")),
                "since": pos.get("time_in"), "src": pos.get("src"), "from": book_words(pos.get("src")),
                "record": self._record(pos), "why": pos.get("why"), "held_s": _f(held_s, 0) if _fin(held_s) else None,
                "exits": ex, "nearest": near_kind, "level": self._level[0],
                "stale": stale, "quote_age_s": _f(age, 0) if _fin(age) else None,
                "floor_arms_pct": _f(floor_arm, 0) if not _fin(r.get("floor_px")) else None,
                "earned_floor_pct": _f(earned_fl, 2) if _fin(earned_fl) else None,
                "stall_s": stall_s,
                "exit_pending": exit_pending,
                "exit_requested": exit_pending,
                "conviction": pos.get("conviction"),
                "mode": r.get("mode")}

    @staticmethod
    def _record(pos):
        """the counted record of this book's live trades with the same readings (apex/engine/track.py), or None."""
        try:
            from . import track
            return track.line(pos, pos.get("src"))
        except Exception:
            return None

    # ── words ──────────────────────────────────────────────────────────────────
    @staticmethod
    def _say_hold(h):
        side = "CALL" if h["rr"] == "CE" else "PUT"
        stale = h.get("stale")
        when = "now" if not stale else "at the last price I have"
        head = (f"I hold {h['lots']} lots of the {h['strike']:.0f} {h['rr']} ({side}), "
                f"{h['ret_pct']:+.1f} % {when}" if h["ret_pct"] is not None else
                f"I hold {h['lots']} lots of the {h['strike']:.0f} {h['rr']}")
        if h.get("true_fill") and h["ret_pct"] is not None:   # docs/186 A4: the percent is on the RULE entry
            head = (f"I hold {h['lots']} lots of the {h['strike']:.0f} {h['rr']} ({side}), "
                    f"{h['ret_pct']:+.1f} % on the rule entry {when}")
            if h.get("acct_ret_pct") is not None:
                head += (f" · account {h['acct_ret_pct']:+.1f} % at the "
                         f"{'last' if stale else 'top'} bid before charges")
        if h["peak_pct"] is not None:
            # 23 Dec (docs/187 B1): the best point is measured on the RULE entry; after the account clause it read as the account's
            head += (f", rule best {h['peak_pct']:+.1f} %" if h.get("true_fill") and h["ret_pct"] is not None
                     else f", best {h['peak_pct']:+.1f} %")
        head += "."
        fr = h.get("from") or {}
        if fr.get("book"):
            head += f" {fr['name']} gave this trade." + (f" {fr['what']}" if fr.get("what") else "")
        lines = []
        firsts = []
        for x in h["exits"]:
            if x["kind"] == "SL":
                firsts.append(f"{x.get('price_basis', 'bid')} {x['px']:.2f} ({x.get('label') or 'configured premium stop'})")
            elif x["kind"] == "TARGET":
                firsts.append(f"{x.get('price_basis', 'premium')} {x['px']:.2f} ({x['label']})")
            elif x["kind"] == "FWD_TRAIL":
                firsts.append(f"forward back to {x['fwd_level']:,.0f}" +
                              (f" ({x['away_fwd']:.0f} pts away)" if x.get("away_fwd") is not None else ""))
            elif x["kind"] == "FLOOR":
                firsts.append(f"bid {x['px']:.2f} (my profit floor)")
            elif x["kind"] == "PREM_TRAIL":
                firsts.append(f"bid {x['px']:.2f} (my premium trail)")
            elif x["kind"] == "CLOCK":
                firsts.append(f"{x['left_s'] // 60} min more on the clock")
            elif x["kind"] == "TIME":
                firsts.append(x["at"])
        lines.append("I sell at the first of: " + "; ".join(firsts) + ".")
        if h["floor_arms_pct"] is not None:
            lines.append(f"My profit floor arms once the bid is {h['floor_arms_pct']:+.0f} % over my entry.")
        if h["level"] == "EXITING":
            lines.insert(0, "An exit rule has fired. I am selling at the next print.")
        elif h["level"] == "NEAR":
            lines.append(f"Nearest exit: {EXIT_WORDS.get(h['nearest'], 'the hold clock')}. I am close to selling.")
        elif h["level"] == "PROTECTED":
            lines.append("My floor is above my entry: this trade can no longer lose much.")
        elif not stale:
            lines.append("Nothing says sell yet. I hold.")
        if not stale and h.get("conviction"):
            cv = h["conviction"]
            lines.insert(0, f"Directive: {cv.get('directive')}. {cv.get('guidance_detail')}")
            plan_text = (cv.get("premium_plan") or {}).get("commentary")
            if not plan_text:
                lines.insert(1, "Target probabilities are not calibrated; a heuristic score does not establish a +20% or +30% runner.")
        if stale == "gap":
            lines.insert(0, "The data has a gap. The price I show is old, and I can sell only on a fresh one.")
        elif stale == "old":
            lines.insert(0, f"The last price is {h.get('quote_age_s') or 0:.0f} s old. I can sell only on a fresh one.")
        elif stale == "no_bid":
            lines.insert(0, "I have no bid for it right now. I can sell only on a fresh price.")
        return head, lines

    @staticmethod
    def _say_flat(tr, wb, books, mode):
        lines = []
        arm = tr.get("arm")
        if mode == "ZONE":
            side = "CALL" if arm["side"] == "CE" else "PUT"
            head = (f"Ready to buy a {side}. The pullback is {arm['pullback_pts']:.0f} pts ({arm['pullback_pct']:.0f} %). "
                    f"I buy the moment the forward turns {'up' if arm['side'] == 'CE' else 'down'} to {arm['fire_level']:,.1f}.")
        elif mode == "ARMED":
            side = "CALL" if arm["side"] == "CE" else "PUT"
            head = (f"Armed for a {side} since {arm['since']} (impulse {arm['impulse_pts']:.0f} pts). "
                    f"The pullback is {arm['pullback_pts']:.0f} of the {arm['need_pts']:.0f} pts I need.")
            lines.append(f"If it falls back more than {arm['max_pts']:.0f} pts (past {arm['drop_level']:,.0f}) I drop the idea. "
                         f"The arm expires at {arm['expires']}.")
        elif mode == "IMPULSE":
            side = "CALL" if arm["side"] == "CE" else "PUT"
            head = (f"An impulse is printing: forward {tr['move_pts']:+.0f} pts in {tr['vel_min']} min. "
                    f"I do not buy the breakout. I wait for a pullback of about "
                    f"{0.5 * (arm['impulse_pts'] or 0):.0f} pts, then a {arm['resume_need']:.0f}-pt turn back.")
        elif tr.get("mode") == "expiry":
            mv = tr.get("move_pts")
            up = mv is None or mv >= 0
            gap = tr.get("gap_hi") if up else tr.get("gap_lo")
            head = (f"Expiry day. I am flat. I buy a {'CALL' if up else 'PUT'} when the forward breaks its "
                    f"{tr['window_min']}-min {'high' if up else 'low'} with {tr['need_pts']:.0f} pts of speed in "
                    f"{tr['vel_min']} min.")
            if mv is not None:
                lines.append(f"Now: {abs(mv):.0f} of {tr['need_pts']:.0f} pts of speed, "
                             f"{max(gap or 0, 0):.0f} pts from the {'high' if up else 'low'}.")
        else:
            mv = tr.get("move_pts")
            head = f"I am flat. I need a {tr['need_pts']:.0f}-pt move of the forward in {tr['vel_min']} min to a new {tr['window_min']}-min high or low."
            if mv is not None:
                up = mv >= 0
                gap = tr.get("gap_hi") if up else tr.get("gap_lo")
                lines.append(f"The forward has moved {mv:+.0f} pts and sits {max(gap or 0, 0):.0f} pts "
                             f"{'under its high' if up else 'over its low'}. "
                             f"{tr['window_min']}-min range {tr.get('range_pts') or 0:.0f} pts.")
        if wb and mode in ("ZONE", "ARMED"):
            lines.append(f"I would buy the {wb['strike']} {wb['rr']} at about {wb['ask']:.2f}, {wb['lots']} lots "
                         f"(Rs {wb['cost_rs']:,}). I would sell at -15 %, on a "
                         + ("25-pt forward trail or after 15 minutes." if tr.get("mode") == "expiry"
                            else "40-pt forward trail or after 90 minutes."))
        vet = [b for b in books if b.get("veto")]
        if vet:
            v = vet[0]
            lines.append(f"{v['book']} {v['text']}." + (" Another pool book would still take it." if len(vet) < len(books) else ""))
        p = tr.get("p_fire")
        if p:
            lines.append(f"From here I fired within 10 minutes {_odds_words(p)} ({P_FIRE_NOTE}).")
        return head, lines[:4]

    def _unchanged(self, eng, ctx, cb, second):
        # Throttle price prose, never a same-second ownership or exit transition.
        pos = cb.pos or {}
        owner = cb.ctl.get("owner") or {}
        turn = eng.books.get("summit_turn")
        quote_status = None
        if pos.get("exit_plan"):
            q = (ctx.get("by_key") or {}).get(pos.get("key"))
            quote_status = _managed_quote_status(q, pos.get("key"))
        key = (second, id(cb), id(cb.pos), quote_status, pos.get("key"), pos.get("t_in"), pos.get("src"),
               pos.get("exit_plan"), bool(pos.get("pending")), bool(pos.get("unresolved")),
               pos.get("pressure_at"), bool(pos.get("pressure_waiting")), len(cb.trades),
               owner.get("book"), owner.get("t"), owner.get("key"), ctx.get("kill"),
               bool((ctx.get("blackout") or {}).get("on")), getattr(eng.conductor, "events", 0),
               bool(turn and turn.pos), bool(turn and turn.ctl.get("pending_entry")))
        if self._last_i == key:
            return True
        self._last_i = key
        return False

    @staticmethod
    def _source_status(name, book, cb, now, expiry):
        """Source state only. Idle is not permission to trade."""
        from . import summit
        state, detail = "idle", "No current trigger. Admission is checked on a signal."
        if book is None:
            state, detail = "missing", "Source book unavailable"
        elif book.pos:
            state, detail = "holding", "Source holds its own position"
        elif book.ctl.get("pending_entry"):
            state, detail = "pending", "Source awaits a print. Account acceptance is separate."
        elif name == summit.BRK and expiry:
            state, detail = "inactive", "Breakout is inactive on expiry"
        elif name == summit.FILL and "filler" in summit.rules_for("summit", cb.day):
            sides = sorted({t["rr"] for t in cb.trades if not t.get("adjustment")
                            and t.get("rr") in ("CE", "PE") and summit.fam(t.get("src")) == "Leader"
                            and summit.loss(t) and _fin(t.get("t_out"))
                            and 0 <= now-float(t["t_out"]) < 60*summit.P["filler_min"]})
            if not sides:
                state, detail = "inactive", "No same-side Leader loss or scratch in the last hour"
            else:
                detail = "Filler window open for " + " and ".join(sides) + ". Other checks still apply."
        return dict(book=name, state=state, ready=False, veto=None, text=detail)

    def _view_non_council(self, eng, ctx, cb, now, name):
        """Render truthful live status when the lead pool book is non-council (ad is None),
        so the Conductor card never claims 'The Conductor is not running.' while trading."""
        from datetime import datetime
        c = getattr(eng, "conductor", None)
        if self._unchanged(eng, ctx, cb, int(now)):
            return self.v
        self.v = None
        now_dt = ctx.get("now_dt") or getattr(eng, "now_dt", None)
        if now_dt is None:
            now_dt = datetime.fromtimestamp(now, config.IST)
        hm = now_dt.hour * 60 + now_dt.minute + now_dt.second / 60.0
        out = {"v": 1, "t": now, "time": now_dt.strftime("%H:%M:%S"), "lead": name or "conductor",
               "capital": round(float(cb.capital)), "day": self._day(cb),
               "recent": list(getattr(c, "recent", ()) or ())[-5:]}
        out["avwap"] = self._avwap(eng, cb.pos, now)
        if cb.pos:
            h = self._hold(ctx, self._council_snapshot(eng, cb.pos), now)
            h["cond"] = self._conditions(eng, cb.pos, now=now)
            turn = eng.books.get("summit_turn")
            h["turn_status"] = ("unavailable" if turn is None else "busy" if turn.pos
                                else "pending" if turn.ctl.get("pending_entry") else "idle")
            out["hold"] = h
            out["mode"] = "EXITING" if h["level"] == "EXITING" else "HOLDING"
            out["headline"], out["lines"] = self._say_hold(h)
            self._closed = None
        elif cb.ctl.get("owner"):
            own = cb.ctl["owner"]
            self._level = (None, None, 0.0)
            out["mode"] = "PENDING"
            out["headline"] = (f"My trigger fired at {own.get('time') or ''} from {book_names.short(own.get('book'))}. "
                               f"The order awaits an eligible print and can still lapse.")
            out["lines"] = [str(own.get("why") or "")]
        else:
            self._level = (None, None, 0.0)
            t = cb.trades[-1] if cb.trades else None
            if t is not None and (self._closed is None or self._closed[0] != t.get("t_out")):
                self._closed = (t.get("t_out"), t)
            bo = (ctx.get("blackout") or {}).get("on")
            if hm >= config.mins(config.MARKET_CLOSE):
                out["mode"], out["headline"], out["lines"] = "STOOD_DOWN", "The session is over. I am done for today.", []
            elif hm < config.mins(config.MARKET_OPEN):
                out["mode"], out["headline"], out["lines"] = "STOOD_DOWN", "The market is not open yet.", []
            elif bo:
                out["mode"], out["headline"], out["lines"] = "PAUSED", "The data has a gap. I take no entry until it is clean.", []
            elif ctx.get("kill"):
                out["mode"], out["headline"], out["lines"] = "PAUSED", "The kill switch is on. I take no entries.", []
            elif hm < 9 * 60 + 16:
                out["mode"], out["headline"], out["lines"] = "STOOD_DOWN", "I start watching at 09:16.", []
            elif hm >= config.mins(config.last_entry(ctx.get("now_dt"))):
                out["mode"] = "STOOD_DOWN"
                out["headline"] = "I take no new entries after %02d:%02d. I am done for today." % config.last_entry(ctx.get("now_dt"))
                out["lines"] = []
            elif ctx.get("spot") is None and ctx.get("fut") is None:
                out["mode"], out["headline"], out["lines"] = "PAUSED", "The spot and futures quotes are missing. I wait.", []
            else:
                pb = (ctx.get("pb") or getattr(eng, "_pb_view", None) or {})
                day = ctx.get("day") or {}
                dte0 = (str(ctx.get("w0")) == str(getattr(c, "day", "")) if ctx.get("w0") else
                        bool(getattr(eng, "dte0", False)))
                books = []
                for m in (c.members if c is not None else ()):
                    bn = m["book"]
                    b = eng.books.get(bn) if getattr(eng, "books", None) else None
                    row = {"book": bn, "ready": True, "veto": None, "text": "ready"}
                    if b is None:
                        row.update(ready=False, text="not running")
                    elif b.pos or b.ctl.get("pending_entry"):
                        row.update(ready=False, text="holding its own copy")
                    if getattr(c, "policy", None) == "summit":
                        row = self._source_status(bn, b, cb, now, dte0)
                    books.append(row)
                mode = "WAITING"
                lines = []
                sp = ctx.get("spot")
                if getattr(c, "policy", None) == "summit":
                    head = f"Summit is flat. Monitoring {len(books)} source books for an eligible trigger."
                elif pb.get("ok") and pb.get("rng"):
                    imp_pts = pb.get("rng") or 0.0
                    d_imp = pb.get("d") or 1
                    side_word = "CALL" if d_imp > 0 else "PUT"
                    ext_px = pb.get("hi") if d_imp > 0 else pb.get("lo")
                    if sp is not None and ext_px is not None and imp_pts > 0:
                        ret_f = (ext_px - sp) * d_imp / imp_pts
                        if ret_f >= 0.45:
                            mode = "ARMED"
                            head = f"Watching a {imp_pts:.0f}-pt impulse for a {side_word} pullback entry (pullback {ret_f * 100:.0f}%)."
                        else:
                            head = f"Active ({'expiry' if dte0 else 'normal'} session). Monitoring {side_word} impulse of {imp_pts:.0f} pts via {', '.join(m['book'] for m in c.members)}."
                    else:
                        head = f"Active ({'expiry' if dte0 else 'normal'} session). Waiting for an eligible signal across {', '.join(m['book'] for m in c.members)}."
                else:
                    head = f"Active ({'expiry' if dte0 else 'normal'} session). Waiting for an eligible trigger across {', '.join(m['book'] for m in c.members)}."
                if day.get("or_done") and day.get("or_hi") and day.get("or_lo"):
                    lines.append(f"Opening range: {day['or_lo']:.1f} – {day['or_hi']:.1f}" + (f" (spot {sp:.1f})." if sp else "."))
                elif getattr(c, "reason", None):
                    lines.append(str(c.reason))
                out.update(mode=mode, books=books, headline=head, lines=lines)
            if self._closed is not None and now - float(self._closed[0] or 0) < 120 and _fin(self._closed[1].get("exit")):
                t = self._closed[1]
                out["closed"] = {"exit": t.get("exit"), "ret_pct": _f(t.get("ret_pct")), "reason": t.get("reason"),
                                 "time": t.get("time_out")}
                if t.get("true_fill"):           # docs/186 A4: the account's own result beside the rule figure
                    out["closed"].update(true_fill=True, net_rs=_cash(t.get("net_rs")))
                out["lines"].insert(0, _sold_line(t))
        out["lines"] = [x for x in out.get("lines") or [] if x][:5]
        out["now"] = self._side_now(eng, ctx, cb)
        from .decision_commentary import is_pair, paragraph
        if is_pair(c):                           # 24 Dec: the pair account's own short words (headline, lines, commentary)
            from .decision_commentary import pair_commentary
            pair_commentary(out, eng, ctx, cb, c, now)
        elif config.SUMMIT_LIVE_PARALLEL and "entry" in getattr(c, "features", ()):
            from .decision_commentary import summit_commentary
            summit_commentary(out, cb.pos, ctx, c)
        else:
            out["commentary"] = paragraph(out, getattr(c, "reason", None))
        self.v = out
        return out

    # ── once a second ──────────────────────────────────────────────────────────
    def view(self, eng, ctx):
        from .decision_commentary import is_pair, pair_plain
        if not is_pair(getattr(eng, "conductor", None)):
            return self._view(eng, ctx)
        try:
            return self._view(eng, ctx)
        except Exception:                        # 24 Dec: the pair's card degrades to one plain line, and the fault still
            self.v = pair_plain(eng)             # reaches engine._safe, which logs it and carries on with the step
            raise

    def _view(self, eng, ctx):
        from . import conductor as conductor_mod
        now = float(ctx.get("now_s") or time.time())
        cb = eng.books.get(conductor_mod.BOOK) if getattr(eng, "books", None) else None
        c = getattr(eng, "conductor", None)
        name, ad = self._lead(eng)
        if cb is None or c is None or not getattr(c, "members", None):
            self.v = {"v": 1, "mode": "OFF", "headline": "The Conductor is not running.", "lines": []}
            from .decision_commentary import is_pair, pair_plain, paragraph
            if is_pair(c):
                self.v = dict(pair_plain(None), headline="The account is not running.", commentary="The account is not running.")
                return self.v
            self.v["commentary"] = paragraph(self.v)
            return self.v
        if ad is None:
            return self._view_non_council(eng, ctx, cb, now, name)
        D, s = ad.D, ad.strat
        i = int(now - D.t_open)
        if self._unchanged(eng, ctx, cb, i):
            return self.v
        self.v = None                            # 15 Nov (review): a fault below leaves NO card for this second, never
        #                                          the last second's card with its old time (engine._safe logs the fault)
        out = {"v": 1, "t": now, "time": time.strftime("%H:%M:%S", time.localtime(now)), "lead": name,
               "capital": round(float(cb.capital)), "day": self._day(cb)}
        c = eng.conductor
        out["recent"] = list(getattr(c, "recent", ()) or ())[-5:]
        out["avwap"] = self._avwap(eng, cb.pos, now)
        if cb.pos:
            h = self._hold(ctx, cb.pos, now)
            h["cond"] = self._conditions(eng, cb.pos, D, i)
            out["hold"] = h
            out["mode"] = "EXITING" if h["level"] == "EXITING" else "HOLDING"
            out["headline"], out["lines"] = self._say_hold(h)
            self._closed = None
        elif cb.ctl.get("owner"):
            own = cb.ctl["owner"]
            self._level = (None, None, 0.0)
            out["mode"] = "PENDING"
            out["headline"] = (f"My trigger fired at {own.get('time') or ''} from {book_names.short(own.get('book'))}. "
                               f"I am buying at the next print.")
            out["lines"] = [str(own.get("why") or "")]
        else:
            self._level = (None, None, 0.0)
            t = cb.trades[-1] if cb.trades else None
            if t is not None and (self._closed is None or self._closed[0] != t.get("t_out")):
                self._closed = (t.get("t_out"), t)
            tr = self._trigger(s, D, i) if 0 <= i else None
            out["trigger"] = tr
            bo = (ctx.get("blackout") or {}).get("on")
            if i >= len(D.hm):                   # 15 Nov (review): past the last row (15:30) the day is over
                out["mode"], out["headline"], out["lines"] = "STOOD_DOWN", "The session is over. I am done for today.", []
            elif i < 0:
                out["mode"], out["headline"], out["lines"] = "STOOD_DOWN", "The market is not open yet.", []
            elif tr is None:
                out["mode"], out["headline"], out["lines"] = "OFF", "My trigger is warming up.", []
            elif bo:
                out["mode"], out["headline"] = "PAUSED", "The data has a gap. I take no entry until it is clean."
                out["lines"] = []
            elif ctx.get("kill"):                # 15 Nov (review): the kill switch refuses every buy (Adapter.step)
                out["mode"], out["headline"] = "PAUSED", "The kill switch is on. I take no entries."
                out["lines"] = []
            elif tr["hm"] < (9 * 60 + 16):
                out["mode"], out["headline"], out["lines"] = "STOOD_DOWN", f"I start watching at {tr['t0']}.", []
            elif tr["hm"] >= float((s.p or {}).get("t1", 900)):
                out["mode"] = "STOOD_DOWN"
                out["headline"] = f"I take no new entries after {tr['t1']}. I am done for today."
                out["lines"] = []
            elif tr.get("no_forward"):
                out["mode"], out["headline"], out["lines"] = "PAUSED", "The parity forward is missing. I wait.", []
            elif tr.get("warm"):
                out["mode"] = "WAITING"
                out["headline"] = f"I am learning the {tr['window_min']}-min range. My trigger is ready at {tr['ready_at']}."
                out["lines"] = []
            else:
                arm = tr.get("arm")
                if arm is not None:
                    mode = "ZONE" if arm["in_zone"] else ("IMPULSE" if arm["printing"] else "ARMED")
                    side = arm["side"]
                    prog = (arm["resume_pts"] or 0) / max(arm["resume_need"], 1e-9) if mode == "ZONE" else \
                        (arm["pullback_pts"] or 0) / max(arm["need_pts"] or 1e-9, 1e-9)
                    tr["p_fire"] = _p_fire("ZONE" if mode == "ZONE" else "ARMED", prog)
                else:
                    mode = "WAITING"
                    mv = tr.get("move_pts")
                    side = ("CE" if mv >= 0 else "PE") if mv is not None else None
                    prog = abs(mv) / tr["need_pts"] if mv is not None else 0.0
                    tr["p_fire"] = _p_fire("IDLE", prog) if tr["mode"] == "normal" else None
                tr["progress"] = _f(min(prog, 1.5), 2)
                books = self._vetoes(eng, D, i, side)
                wb = self._would_buy(eng, ctx, D, i, side, cb) if mode in ("ZONE", "ARMED", "IMPULSE") else None
                out.update(mode=mode, books=books, would_buy=wb)
                out["headline"], out["lines"] = self._say_flat(tr, wb, books, mode)
                if tr.get("cool_left_s"):
                    out["lines"].insert(0, f"I just closed a trade. I wait {tr['cool_left_s']} s more.")
            if self._closed is not None and now - float(self._closed[0] or 0) < 120 and _fin(self._closed[1].get("exit")):
                t = self._closed[1]
                out["closed"] = {"exit": t.get("exit"), "ret_pct": _f(t.get("ret_pct")), "reason": t.get("reason"),
                                 "time": t.get("time_out")}
                if t.get("true_fill"):           # docs/186 A4: the account's own result beside the rule figure
                    out["closed"].update(true_fill=True, net_rs=_cash(t.get("net_rs")))
                out["lines"].insert(0, _sold_line(t))
        out["lines"] = [x for x in out.get("lines") or [] if x][:5]
        out["now"] = self._side_now(eng, ctx, cb, D, i)
        from .decision_commentary import paragraph
        if config.SUMMIT_LIVE_PARALLEL and "entry" in getattr(c, "features", ()):
            from .decision_commentary import summit_commentary
            summit_commentary(out, cb.pos, ctx, c)
        else:
            out["commentary"] = paragraph(out, getattr(c, "reason", None))
        self.v = out
        return out

    @staticmethod
    def _day(cb):
        ts = [t for t in cb.trades if not t.get("adjustment")]
        w = sum(1 for t in ts if (t.get("pnl_rs") or 0) > 0)
        out = {"trades": len(ts), "won": w, "pnl_rs": round(sum(t.get("pnl_rs") or 0 for t in ts))}
        # docs/184 (183 C-02): on a true-fill day the account's cash moved by net_rs, not pnl_rs. The three keys above
        # stay as they were (rule prices); these are added beside them for the card. Display only.
        from . import paper
        a = paper._account_totals(cb.trades)
        if a is not None:
            out.update(net_rs=a["net_rs"], won_net=a["wins"], lost_net=a["losses"], net_trades=a["trades"],
                       estimated=a["estimated"])
        return out


def _reason_words(r):
    r = (r or "").replace("COUNCIL ", "")
    return {"FWD_TRAIL": "my forward trail", "SL": "my premium stop", "TIME": "my hold clock", "TP": "my take-profit",
            "GIVEBACK": "my profit floor", "BE_LOCK": "my break-even floor", "RAMP": "my profit floor",
            "PREM_TRAIL": "my premium trail", "STALE_PTRAIL": "my premium trail (forward stale)"}.get(
        r.split(" ")[0], r.lower() or "an exit rule")
