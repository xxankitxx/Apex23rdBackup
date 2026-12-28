"""
Preview of the owner's screen on http://127.0.0.1:8785. No engine, no gateway, no orders.

  py -3.13 -m apex.preview_server [port]            the real page on a recorded session, with a trade held and the total
                                                    score computed from that session's own prices (25 Dec 2026)
  py -3.13 -m apex.preview_server [port] flat       another scene: flat, pending, held_win, held_lose, full_orb, full_apex,
                                                    full_loss, sale, gap20, stall, clock2, closed ...
  py -3.13 -m apex.preview_server [port] sample     a made-up session, marked SAMPLE DATA on the page. Needs no recording.
                                                    A trade of the Pullback is held, all nine readings answer, the score moves.
                                                    After 27 minutes it is sold as its rule says; the next one is bought 6 minutes later.

The recorded scenes are served by research/ui30/rig (README.md there says what is recorded and what is made up).
In the sample every price is invented. What is built on the prices comes from the project's own modules (voice, conditions,
side reading, money map, trade card, agreement, indicators, forecaster and the evidence observer), so the page gets the
fields, names and words it gets live. Its clock starts at 10:17 whatever the time of day; start it again after four hours. The first
start takes one to three minutes, because the evidence observer is given a quarter of an hour of history first.
"""
from __future__ import annotations
import asyncio
import datetime
import glob
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from types import SimpleNamespace as NS

# Ensure project root is on sys.path
_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

import numpy as np
from fastapi import FastAPI, Response, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
import uvicorn

from apex import config, greeks

STATIC_DIR = config.STATIC_DIR
BUILD = "171.1"                              # the evidence build the page accepts (gateway.GATEWAY_BUILD)
SAMPLE_TAG = "SAMPLE DATA · made-up prices, no real trade"
OPEN_AT, BUY_AT, SHOW_FROM = 555 * 60, 3571, 3720                          # seconds: 09:15 · 10:14:31 · 10:17:00
# The quarter of an hour the observer is given before the page opens, so its readings have the history a live one has: every
# second around the purchase and just before the page opens, every fifth second elsewhere (a longer step would be a gap).
HISTORY = (*range(2790, 3500, 5), *range(3500, 3575), *range(3575, 3650, 5), *range(3650, SHOW_FROM))
SECONDS = 22500
LOT = config.LOT_SIZE
STEP = 50
PAUSE, LAST_BUY = 360, 19800                 # six minutes between a sale and the next purchase; none after 14:45


def _r5(x):
    """a price on the exchange's 5-paise grid"""
    return round(round(float(x) * 20) / 20, 2)


# ── the made-up market ──────────────────────────────────────────────────────
class Market:
    """Nifty, its future, Bank Nifty, the fifty stocks and 21 strikes of options for one morning. Same numbers every run."""

    def __init__(self, today=None):
        d = today or datetime.datetime.now(config.IST).date()
        while d.weekday() > 4:
            d -= datetime.timedelta(1)
        e = d + datetime.timedelta(2)
        while e.weekday() != 1:                          # the next Tuesday, never the sample day itself
            e += datetime.timedelta(1)
        p, before = d, []
        while len(before) < 5:
            p -= datetime.timedelta(1)
            if p.weekday() < 5:
                before.append(p.isoformat())
        self.day, self.exp, self.nxt, self.before = d.isoformat(), e.isoformat(), (e + datetime.timedelta(7)).isoformat(), before[::-1]
        self.t0 = datetime.datetime(d.year, d.month, d.day, 9, 15, tzinfo=config.IST).timestamp()
        self.dte = (e - d).days
        i = np.arange(SECONDS)
        rng = np.random.default_rng(25)
        # a rise to 10:06, a fall back to the day's average price at 10:13, the purchase, and a rise after it
        shape = np.interp(i, (0, 240, 1080, 2460, 2700, 2765, 3060, 3420, 3480, 3500, BUY_AT, SHOW_FROM, 5400, SECONDS),
                          (25262, 25249, 25286, 25352, 25349, 25338, 25381, 25333, 25326, 25311, 25331, 25354, 25357, 25372))
        late = np.clip((i - BUY_AT - 60) / 240.0, 0, 1)
        e_ = rng.normal(0, 0.42, SECONDS)
        for j in range(1, SECONDS):
            e_[j] += 0.93 * e_[j - 1]
        self.F = shape + 1.6 * np.sin(i / 61.0) + late * (6.0 * np.sin((i - BUY_AT) / 66.0) + 2.5 * np.sin(i / 19.0)) + e_
        self.spot = self.F - 21.0 + 0.4 * np.sin(i / 31.0)
        g = np.log(self.F / self.F[0])
        self.bank = 58900.0 * np.exp(1.15 * g + 0.0002 * np.sin(i / 140.0))
        self.cum = np.cumsum(self.F) / (i + 1)           # the day's average price of the future
        from apex.breadth_live import roster             # the project's own list of the fifty with weights and sectors
        self.stocks = {s: (float(w), sec) for s, (w, sec) in roster().items()}
        self.sg = g
        self.beta = {s: 0.75 + 0.5 * ((j * 37) % 10) / 10.0 for j, s in enumerate(self.stocks)}
        self.base = {s: 300.0 + 97.0 * ((j * 53) % 41) for j, s in enumerate(self.stocks)}
        self.ids = {"NIFTY|SPOT": 0, "NIFTY|FUT": 1, "BANKNIFTY|FUT": 2}
        self.K = np.arange(24850, 25900, STEP)
        for k in self.K:
            for rr in ("CE", "PE"):
                self.ids[f"NIFTY|OPT|{self.exp}|{k}|{rr}"] = len(self.ids) + 7
        self.top = sorted(self.stocks, key=lambda s: -self.stocks[s][0])[:14]
        for s in self.top:
            self.ids[f"{s}|EQ"] = len(self.ids) + 7
        self.hwl = np.log(np.column_stack([self.stock(s, i) for s in self.top[:10]]))
        self.hww = np.array([self.stocks[s][0] for s in self.top[:10]])
        self._memo = (None, None)

    def key(self, k, rr):
        return f"NIFTY|OPT|{self.exp}|{int(k)}|{rr}"

    def stock(self, s, i):
        j = list(self.stocks).index(s)
        return self.base[s] * np.exp(self.beta[s] * self.sg[i] + 0.00035 * np.sin(np.asarray(i) / (47.0 + j) + j))

    def iv(self, k, F, i):
        """volatility: dearer to the downside, and slowly moving"""
        x = (F - np.asarray(k, float)) / F
        return 0.112 + 0.0011 * math.sin(i / 340.0) + np.where(x > 0, 0.30, -0.10) * x * (1.0 + 0.05 * math.sin(i / 55.0))

    def price(self, k, rr, i, F=None):
        """mid prices of strikes k at second i (F: another price of the future, for the average-price lines)"""
        F = float(self.F[int(i)] if F is None else F)
        now = datetime.datetime.fromtimestamp(self.t0 + float(i), config.IST)
        T = greeks.years_to_expiry(self.exp, now)
        return greeks.b76_price(F, np.asarray(k, float), T, self.iv(k, F, float(i)), rr == "CE")

    def lean(self, i):
        """how far the buyers of calls outweigh the sellers in the made-up order books, -1 to +1"""
        return 0.34 + 0.42 * math.sin(i / 58.0) + 0.20 * math.sin(i / 17.0)

    def options(self, i):
        """every option at second i: {(strike, side): row}"""
        i = int(i)
        if self._memo[0] == i:
            return self._memo[1]
        F, now = float(self.F[i]), datetime.datetime.fromtimestamp(self.t0 + i, config.IST)
        T, out = greeks.years_to_expiry(self.exp, now), {}
        for rr in ("CE", "PE"):
            iv = self.iv(self.K, F, i)
            mid = np.asarray(greeks.b76_price(F, self.K.astype(float), T, iv, rr == "CE"), float)
            g = greeks.greeks(F, self.K.astype(float), T, iv, np.full(len(self.K), rr == "CE"))
            up = 1 if rr == "CE" else -1
            for j, k in enumerate(self.K):
                m, h = float(mid[j]), 0.05 if mid[j] < 60 else 0.10
                bid = _r5(m - h)
                near, lean = max(0.15, 1.0 - abs(k - F) / 420.0), up * self.lean(i + 5 * (j % 3))
                rate = LOT * (22 + 160 * near)
                q = lambda n: int(max(1, round(n))) * LOT                         # noqa: E731
                out[(int(k), rr)] = dict(
                    bid=bid, ask=_r5(bid + 2 * h), ltp=_r5(m), mid=m, iv=float(iv[j]), delta=float(g["delta"][j]),
                    gamma=float(g["gamma"][j]), theta=float(g["theta_min"][j]), vega=float(g["vega"][j]), lean=lean,
                    bqty=q(15 + 11 * lean), aqty=q(14 - 9 * lean), sb=q(70 + 34 * lean), ss=q(66 - 26 * lean),
                    ttq=int(rate * (i + 900 - 14 * math.cos(i / 23.0 + j))) // LOT * LOT)
        self._memo = (i, out)
        return out

    def chain(self, i):
        """open interest as polled once a minute: [strike, calls, puts, calls added today, puts added today]"""
        n = max(0, (int(i) - 20) // 60)
        rows = []
        for k in self.K:
            x = (int(k) - 25350) / 50.0
            c0, p0 = 5.2e6 * math.exp(-((x - 3) / 5.0) ** 2), 5.8e6 * math.exp(-((x + 3) / 5.0) ** 2)
            c0 *= 1.9 if k % 500 == 0 else 1.0
            p0 *= 1.7 if k % 500 == 0 else 1.0
            dc, dp = 0.0009 * c0 * n * (1 if x > 2 else -0.6), 0.0021 * p0 * n * (1 if x < 3 else 0.2)
            q = lambda v: int(round(v / LOT)) * LOT                               # noqa: E731
            rows.append([int(k), q(c0 + dc), q(p0 + dp), q(dc), q(dp)])
        return rows, self.t0 + 20 + 60 * n


# ── the made-up account ─────────────────────────────────────────────────────
class Account:
    """The account's day: trades of the two live books, each sold as its book's rules would (target, stop or the hold clock). The
    Pullback's call of 10:14:31 is on when the page opens; six minutes after each sale the next one is bought."""

    def __init__(self, m):
        from apex.engine.truefill import fees
        self.m, self._fees, self.deals = m, fees, []
        self._deal(1092, 25300, "CE", "apex_edge")
        self._deal(2766, 25350, "PE", "spot_orb45")
        self._deal(BUY_AT, 25350, "CE", "apex_edge")

    def clock(self, i):
        s = OPEN_AT + int(i)
        return f"{s // 3600:02d}:{s // 60 % 60:02d}:{s % 60:02d}"

    def at(self, i):
        """(the deal that is on or None, the closed trades newest first, the cash) at second i"""
        while (n := self.deals[-1]["sold"] + PAUSE) <= min(i, LAST_BUY):
            self._deal(n, int(round(self.m.F[n] / STEP)) * STEP, "CE", "apex_edge")
        done = [d for d in self.deals if d["sold"] <= i]
        return (next((d for d in self.deals if d["buy"] < i < d["sold"]), None), [d["row"] for d in done[::-1]],
                done[-1]["row"]["capital_after"] if done else 100000.0)

    def _deal(self, i, k, rr, src):
        """buy at second i, then walk the made-up prices to the rule that would have sold"""
        m, p, day = self.m, config.VARIANTS[src], self.m.day
        cash, o, up = self.deals[-1]["row"]["capital_after"] if self.deals else 100000.0, m.options(i)[(k, rr)], 1 if rr == "CE" else -1
        paid, entry, t = o["ask"], _r5(o["ask"] + 0.25), m.t0 + i + 0.41837
        lots = int((cash - 200) // (paid * LOT))
        q, flat = lots * LOT, min(tuple(config.flatten_at(datetime.datetime.fromtimestamp(t, config.IST))), tuple(p.get("pb_flatten") or (23, 59)))
        target, stop, clock = p.get("prem_tgt"), p.get("prem_stop") or p.get("prem_hard_stop"), p.get("max_hold_s") or 660
        own = bool(target)                                       # the Pullback: a premium target and stop; the Breakout: Nifty levels
        pos = dict(
            key=m.key(k, rr), id=m.ids[m.key(k, rr)], strike=k, rr=rr, expiry=m.exp, lots=lots, qty=q, slices=1, entry=entry,
            entry_bid=o["bid"], entry_ask=o["ask"], t_in=t, time_in=self.clock(i), dir=up, fut_in=_r5(m.F[i]), spot_in=_r5(m.spot[i]),
            delta_in=round(o["delta"], 3), iv_in=round(100 * o["iv"], 2), why=(f"spot turned {'up' if up > 0 else 'down'} from the pullback" if own else f"spot {m.spot[i]:.1f} broke the opening range {'high' if up > 0 else 'low'}"),
            ep_type="SPOT-PULLBACK" if own else "ORB",
            regime="TREND", phase_in="CTS", gap=False, trigger_t=t - 0.496, trigger_time=self.clock(i), trigger_ltp=o["ltp"], fill_delay_s=0.5,
            fill_slip=0.25, src=src, rule=None, standing="full", tier=1, true_fill=True, fill_entry=paid, fill_in="sweep", fill_in_why=None,
            fill_in_age=0.18, buy_fee=round(self._fees(q, paid * q, True, day), 2), plan_day=day, exit_plan="source", source_instance=src,
            funded=None, mark_stale=False, on_spot=not own, premium_stop_pct=stop if own else None, premium_target_pct=target, stop_spot=None,
            target_spot=None, d_star=None, hard_stop_pct=None if own else stop, lock_pct=p.get("lock_pct"), lock_trail_pct=p.get("lock_trail_pct"),
            time_exit="%02d:%02d" % flat, max_hold_s=p.get("max_hold_s"),
            pb=dict(origin=_r5(m.spot[360]), ext_px=_r5(m.spot[3060]), rng=round(float(m.spot[3060] - m.spot[360]), 2)),
            lv_ahead=[[25379.5, "day high"], [25400.0, "25400"]])
        pos["conviction"] = self._card(pos, i)
        j, why = i + 30, None
        while why is None:
            j += 1
            ret = 100.0 * (float(m.price(k, rr, j)) / entry - 1.0)
            why = (f"TARGET (premium +{ret:.1f} %)" if target and ret >= target else f"STOP (premium {ret:.1f} %)" if ret <= -stop
                   else "TIME (hold clock)" if j - i >= clock else None)
        x = m.options(j)[(k, rr)]
        exit_, sell = x["ltp"], self._fees(q, x["bid"] * q, False, day)
        net = round((x["bid"] - paid) * q - pos["buy_fee"] - sell, 2)
        row = dict(
            time_in=self.clock(i), time_out=self.clock(j), t_in=t, trigger_t=t - 0.496, t_out=m.t0 + j + 0.4, exit_trigger_t=m.t0 + j - 0.6,
            key=pos["key"], adjustment=None, rr=rr, strike=k, lots=lots, qty=q, entry=entry, exit=exit_, pnl_pts=round(exit_ - entry, 2),
            pnl_rs=round((exit_ - entry) * q, 2), reason=why, capital_after=round(cash + net, 2), ep_type="SPOT-PULLBACK" if own else "ORB",
            spot_in=pos["spot_in"], best_spot=_r5(m.spot[i:j].max() if up > 0 else m.spot[i:j].min()), hold_s=float(j - i),
            ret_pct=round(100.0 * (exit_ / entry - 1.0), 2), entry_bid=o["bid"], entry_ask=o["ask"], exit_bid=x["bid"], src=src, lock_armed=None,
            fill_delay_s=0.5, fill_slip=0.25, true_fill=True, fill_entry=paid, fill_exit=x["bid"], fill_in="sweep", fill_out="sweep",
            buy_fee=pos["buy_fee"], fees_rs=round(pos["buy_fee"] + sell, 2), net_rs=net, unpriced=False, conviction=None)
        self.deals.append(dict(buy=i, sold=j, pos=pos, row=row, seen={}))

    def _card(self, p, i):
        """the reach card at the entry, from the real module"""
        try:
            from apex.engine.trade_conviction import compute_trade_conviction
            m = self.m
            book = NS(name=p["src"], pos=None, p=config.VARIANTS[p["src"]], ctl={"pb_trade": {"rng": p["pb"]["rng"], "f": 0.6}, "ep_type": "SPOT-PULLBACK"})
            ctx = {"spot": p["spot_in"], "fut": p["fut_in"], "regime": {"state": "TREND_EXPANSION"}, "spot_hi": float(m.spot[:i].max()),
                   "spot_lo": float(m.spot[:i].min()), "pb_trade": {"rng": p["pb"]["rng"]}, "edge": {"v_min30": 64.0},
                   "now_dt": datetime.datetime.fromtimestamp(p["t_in"], config.IST), "now_s": p["t_in"], "pb": {"ext_t": m.t0 + 3060.0},
                   "pressure": {"fut_ofi": 0.4, "bid_depth": 60.0, "ask_depth": 40.0}, "advisors": []}
            opt = {"key": p["key"], "id": p["id"], "strike": p["strike"], "rr": p["rr"], "expiry": p["expiry"], "ltp": p["entry"],
                   "bid": p["entry_bid"], "ask": p["entry_ask"], "delta": p["delta_in"], "gamma": 0.0013, "theta_min": -0.05, "iv": p["iv_in"],
                   "entry": p["entry"]}
            return compute_trade_conviction(ctx, opt, book, f"{p['rr']} pullback")
        except Exception:
            return None

    def held(self, deal, i):
        """the open trade as it stands at second i"""
        m, p, seen = self.m, dict(deal["pos"]), deal["seen"]
        o, e, buy = m.options(i)[(p["strike"], p["rr"])], p["entry"], deal["buy"]
        for j in range(max(seen, default=buy - 15) + 15, int(i) + 1, 15):              # its price every 15 s since the purchase
            seen[j] = float(m.price(p["strike"], p["rr"], j))
        path = [x for j, x in seen.items() if j <= i] + [o["mid"]]
        last, best = o["ltp"], max(_r5(max(path)), o["ltp"])
        g = 100.0 * (last / e - 1.0)
        p.update(last=last, pnl_pts=round(last - e, 2), pnl_rs=round((last - e) * p["qty"]), ret_pct=round(g, 2), best_prem=best,
                 peak_pts=round(best - e, 2), worst_pts=round(min(path) - e, 2), hold_s=int(i - buy), fut_now=_r5(m.F[int(i)]),
                 spot_now=_r5(m.spot[int(i)]), g=dict(iv=round(100 * o["iv"], 2), delta=round(o["delta"], 3), theta_min=round(o["theta"], 4),
                                                      vega=round(o["vega"], 2), gamma=round(o["gamma"], 5)))
        try:
            from apex.engine import winchance
            from apex.engine.trade_conviction import get_live_holding_status
            p["live_status"] = get_live_holding_status(p, last)
            p["win_chance"] = winchance.chance(winchance.load(), p["src"], 100.0 * (o["bid"] / e - 1.0), max(1.0, float(i - buy)))
        except Exception:
            pass
        return p

    def events(self, i):
        """the event tape, newest first, in the engine's words"""
        out, how = [], "the whole order through the visible order book"
        for d in self.deals:
            p, x = d["pos"], d["row"]
            if d["buy"] < i:
                out.append(dict(t=p["time_in"], k="ENTRY", x=f"BUY {p['lots']} lots NIFTY {p['strike']} {p['rr']} ({p['expiry']}) @ {p['entry']:.2f} · {p['why']} · "
                                                             f"via {p['src']} · account paid {p['fill_entry']:.2f} ({how})"))
            if d["sold"] <= i:
                n = x["net_rs"]
                out.append(dict(t=x["time_out"], k="EXIT", x=f"{x['rr']} {x['strike']} {x['lots']} lots · {x['entry']:.2f} → {x['exit']:.2f} = {x['pnl_pts']:+.2f} pts / "
                                f"₹{x['pnl_rs']:+,.0f} (rule price, before charges) · {x['reason']} · via {x['src']} · account after charges "
                                f"₹{'-' if n < 0 else '+'}{abs(n):,.2f} ({how}) · capital ₹{x['capital_after']:,.0f}"))
        return out[::-1]

    def remarks(self, deal, i):
        """remarks on the held trade, one every two and a half minutes: what the made-up prices did, in engine/commentary.py's shape"""
        p, m, items = deal["pos"], self.m, []
        up, side, buy = p["dir"], "call" if p["rr"] == "CE" else "put", deal["buy"]
        for n, j in enumerate(range(buy + 4, int(i) + 1, 150)):
            r, d = 100.0 * (float(m.price(p["strike"], p["rr"], j)) / p["entry"] - 1.0), up * float(m.spot[j] - m.spot[buy])
            pull = {s: up * m.stocks[s][0] * float(m.stock(s, j) / m.stock(s, buy) - 1.0) for s in m.top}
            order, tone, slots = sorted(pull, key=pull.get), "confidence" if r > 1 else "caution" if r < -1 else "information", {}
            if n == 0:
                ways = [f"at a gain of {p['premium_target_pct']:.0f} %"] if p["premium_target_pct"] else []
                ways += [f"at a loss of {p['premium_stop_pct'] or p['hard_stop_pct']:.0f} %", f"after {p['max_hold_s'] // 60} minutes" if p["max_hold_s"] else f"at {p['time_exit']}"]
                kind, tone, text = "entry", "information", f"Bought the {p['strike']} {side}. It sells {', '.join(ways[:-1])} or {ways[-1]}."
            elif n % 2:
                kind, text = "pace", f"Nifty is {abs(d):.0f} points {'with' if d > 0 else 'against'} this trade since the purchase. The option is {r:+.1f} %."
            else:
                a, b, c = order[-1], order[-2], order[0]
                kind, slots = "stocks", {"stocks": {a: "helping", b: "helping", c: "hurting" if pull[c] < 0 else "helping"}}
                text = f"{a} and {b} help this trade most. " + (f"{c} works against it." if pull[c] < 0 else f"{c} helps it least.")
            items.append(dict(t=m.t0 + j, time=self.clock(j), kind=kind, tone=tone, text=text, score=0.5, key=f"sample_{kind}", n=n, slots=slots))
        return dict(trade_id=f"{p['key']}|{p['time_in']}", verdict=None, items=items[::-1], review=None, entry_card=None, review_card=None, n_today=len(items), eval_ms=1)

    def book(self, open_, ts, cash):
        from apex.engine import paper
        net, rs = sum(t["net_rs"] for t in ts), sum(t["pnl_rs"] for t in ts)
        acct = dict(paper._account_totals(ts) or {}, open_rs=100000.0, close_rs=cash, day_rs=round(net, 2), residual_rs=0.0, reconciled=True)
        won = sum(1 for t in ts if t["pnl_rs"] > 0)
        return dict(name="conductor", trades=len(ts), wins=won, pnl_pts=round(sum(t["pnl_pts"] for t in ts), 2), pnl_rs=round(rs), capital=round(cash),
                    win_rate=round(100.0 * won / max(1, len(ts))), open=open_, acct=acct, capital_exact=cash, funded_cash=None)


# ── everything the page asks for ────────────────────────────────────────────
class Sample:
    """state(t): what /ws/state sends. files(t): the side files under /static/live. Both at the sample's own time."""

    def __init__(self):
        self.m = Market()
        self.a = Account(self.m)
        self.slow = {}                                    # files made in the background: forecaster, indicators, other books' day
        self._voice = self._agree = self._map = None
        self._pairs, self._kept, self._holding = {}, {}, None
        self.accounts = list(dict.fromkeys([*config.panel_books(self.m.day), *(n for n in config.VARIANTS if n.startswith("conductor"))]))
        self._fakes()

    # the other books: made-up holdings, so the agreement, the shadow list and the leaders have something to count
    def _fakes(self):
        from apex.engine import agree
        m, names = self.m, [n for n in config.VARIANTS if agree.is_voice(n) and n not in ("apex_edge", "spot_orb45")]
        self.others = {}
        for j, n in enumerate(names[:70]):
            trades, x = [], (j * 7919) % 100
            for h in range((j * 31) % 3):
                a, rr = 1500 + 260 * ((j + 5 * h) % 6) + 900 * h, "CE" if (j + h) % 3 else "PE"
                b = a + 240 + 37 * ((j + h) % 9)
                trades.append(self._deal(a, b, 25300, rr))
            pos = None
            if x < 34:
                pos = self._deal(BUY_AT - 60 + 9 * (j % 12), None, 25350, "CE" if x < 25 else "PE")
            self.others[n] = (trades, pos, 60 * (6 + j % 11) + SHOW_FROM if x in (3, 11, 27) else None)

    def _deal(self, a, b, k, rr):
        m, o = self.m, self.m.options(a)[(k, rr)]
        d = dict(key=m.key(k, rr), strike=k, rr=rr, t_in=m.t0 + a, time_in=self.a.clock(a), entry=o["ask"], entry_ask=o["ask"], qty=LOT, lots=1)
        if b:
            x = m.options(b)[(k, rr)]
            d.update(t_out=m.t0 + b, time_out=self.a.clock(b), exit=x["bid"], exit_bid=x["bid"], pnl_pts=round(x["bid"] - o["ask"], 2),
                     ret_pct=round(100.0 * (x["bid"] / o["ask"] - 1.0), 2), reason="sample")
        return d

    def books(self, i):
        out, q = {}, self.m.options(i)
        for n, (trades, pos, leaves) in self.others.items():
            p = None
            if pos and pos["t_in"] <= self.m.t0 + i and not (leaves and i >= leaves):
                p = dict(pos, last=q[(pos["strike"], pos["rr"])]["bid"])
            out[n] = NS(trades=trades, pos=p, day=self.m.day, capital=100000.0, ctl={})
        return out

    # ---- the state the engine publishes
    def state(self, t, full=True):
        """full=False: the voice, the books' table and the straddle's line stay as they were (used while the history is made)"""
        m, a = self.m, self.a
        i = int(t - m.t0)
        deal, trades, cash = a.at(i)
        F, S = float(m.F[i]), float(m.spot[i])
        q, atm = m.options(i), int(round(F / STEP) * STEP)
        # the live engine never changes the middle strike for a wobble of a point or two
        atm = 25350 if abs(F - 25350) < 35 else atm
        ch, stamp = m.chain(i)
        pos = a.held(deal, i) if deal else None
        now = datetime.datetime.fromtimestamp(t, config.IST)
        heroes = []
        for k in range(atm - 2 * STEP, atm + 3 * STEP, STEP):
            for rr in ("CE", "PE"):
                o, L = q[(k, rr)], None
                L = o["lean"]
                heroes.append(dict(
                    id=m.ids[m.key(k, rr)], rr=rr, strike=k, ttq=o["ttq"], iv=round(100 * o["iv"], 3), delta=round(o["delta"], 3),
                    theta=round(o["theta"], 4), vega=round(o["vega"], 2), gamma=round(o["gamma"], 5), sb=o["sb"], ss=o["ss"], sbo=int(34 + 12 * L),
                    sso=int(31 - 9 * L), cls_b="REFILLING" if L > 0 else "DRAIN-SLOW", cls_s="DRAIN-SLOW" if L > 0.2 else "HOLDING",
                    cls_bo="REFILLING" if L > 0 else "HOLDING", cls_so="HOLDING", imb_q=round(0.6 * L, 2), imb_o=round(0.4 * L, 2),
                    imb_t=round(0.5 * L, 2), lead=round(0.1 * L, 2), avg_b=140, avg_s=150, agg_b=int(3000 + 1400 * L), agg_s=int(2700 - 1000 * L),
                    vol_s=5400, oi_chg=int(9e5 * L), run_up=0.0, age_s=0.05, depth_age_s=0.05, bid=o["bid"], ask=o["ask"], bqty=o["bqty"],
                    aqty=o["aqty"], depth_bid=o["bid"], depth_bqty=o["bqty"]))
        lean = m.lean(i)
        hi, lo = float(m.F[:i + 1].max()), float(m.F[:i + 1].min())
        ce, pe = q[(atm, "CE")], q[(atm, "PE")]
        strad = ce["mid"] + pe["mid"]
        eq = []
        for s in m.top:
            px = float(m.stock(s, i))
            eq.append(dict(sym=s, group="bank" if m.stocks[s][1] == "bank" else "other", wn=m.stocks[s][0], wb=None, wf=None, id=m.ids[f"{s}|EQ"],
                           fid=None, wtag="exact", chg=round(100 * (px / m.base[s] - 1), 2), cls_b="REFILLING" if lean > 0 else "HOLDING",
                           cls_s="HOLDING", agg=int(120 * lean), fut_oi_chg=0, age_s=0.4, ltp=round(px, 2)))
        s = dict(
            mode="live", now=now.strftime("%Y-%m-%d %H:%M:%S"), phase="CTS", fo_close="15:45", expiry_close=None, cas_test=False,
            entry_window="09:25-15:30", feed="LIVE", health=dict(ce_live=0.97, pe_live=0.96, frozen=[], lag_s=0.4, feed_sync=0, rec_state=0,
                                                                 rec_dropped=0, rec_backlog=0, packet_errors=0, on_battery=None),
            slice_limit=1755, hot_p50=0, hot_p99=0, msgs_s=0, rest_today=0, reconnects=0, loop_ms=60, perf=None, vix=13.2, atm=atm, fwd=round(F, 2),
            atm_iv=round(100 * ce["iv"], 2), iv5=0.02, w0=m.exp, w1=m.nxt, heroes=heroes, K_up=0, K_dn=0,
            domino=dict(z=round(lean, 2), r15=round(F - float(m.F[i - 15]), 2), sigma15=4.2, dir=1 if lean > 0 else -1, S_up=round(max(lean, 0), 2),
                        S_dn=round(max(-lean, 0), 2), S_up_nv=0.2, S_dn_nv=0.1, Mb=1.4, Mf=1.1, gap=0.3, conc=0.16, coverage=61.4, warm=True),
            tiles=[dict(sym=e["sym"], w=e["wn"], m=round(0.2 * lean, 2), z=round(lean, 2), act=0.6) for e in eq], eq=eq,
            episode=dict(id=1, age=40, dir=1, type="BASKET-LED", first=m.top[1], first_t=int(t) - 40, fut_cross_t=None, fut0=_r5(m.F[i - 40]), n_cross=5,
                         max_S=0.3, gap=False),
            iv_rise=None, atm_iv_interp=round(100 * ce["iv"], 2), iv_rise_interp=None, engine_ok_s=t, reason="", advisors={},
            pressure=dict(walls_up=[[25500, 9880000]], walls_dn=[[25000, 9860000]], pcr=round(sum(r[2] for r in ch) / sum(r[1] for r in ch), 3),
                          chain_age=round(t - stamp, 1), chain_rejected=None, pair_skew_s=0.4, dest_up=dict(level=25500, room=round(25500 - S, 1)),
                          dest_dn=dict(level=25000, room=round(S - 25000, 1))),
            chain=ch, chain_stamp_s=stamp, chain_expiry=m.exp, fut=_r5(F), fut_ltp=_r5(F), fut_bid=_r5(F - 0.4), fut_ask=_r5(F + 0.4), fut_trade_age_s=0.3,
            fut_trade_stamp_s=int(t), fut_depth_age_s=0.2, fut_age=0.2, fut_prev=25241.0, fut_hi=_r5(hi), fut_lo=_r5(lo), spot=_r5(S), spot_prev=25218.0,
            spot_range=dict(hi=_r5(m.spot[:i + 1].max()), lo=_r5(m.spot[:i + 1].min()), age=0.1, swing_last=None), greek_age_s=0, late=0.0,
            straddle=dict(px=round(strad, 2), vwap=round(strad + 3, 2), state="BELOW VWAP", slope5=-0.4, atm=atm), bank=dict(z=round(0.8 * lean, 2), sigma=13.4, cross_t=None),
            lag=dict(n=0, median=None, last=None), gex=self._gex(ch, F), event=None,
            fut_book=dict(ttq=610000 + 41 * i, imb_q=round(0.6 * lean, 2), imb_o=round(0.5 * lean, 2), imb_t=round(0.4 * lean, 2), imb_t_chg=0.01, lead=0.1,
                          bid_cls="REFILLING" if lean > 0 else "HOLDING", ask_cls="DRAIN-SLOW", bid_ord_cls="HOLDING", ask_ord_cls="HOLDING", sbo=24, sso=15),
            episodes_logged=0, force=None, params={k: v for k, v in config.VARIANTS["apex_edge"].items() if isinstance(v, (int, float, str, bool))},
            champion="conductor", gates=[], conductor=self._conductor(pos, i, trades, cash), forecast=self._forecast(q, pos, t, atm, lean),
            learning=dict(status="COLLECTING", scoreboard=dict(n=0, sum=0.0, go_line=0.0, kill_line=0.0, sd_obs=0.0), champion_since=m.day, retired=[], candidates={}),
            controls=[], blackout=dict(opening_pause_s=None, outages_today=0, on=False, why="", settling_s=0, exits_ok=True, for_s=0, resume_in=None,
                                       gaps_today=0, gap_s_today=0),
            regime=dict(state="TREND", dir=1, text="trend up (sample)", er5=0.6, er1=0.4, breadth=0.7, rv_pct=48, ext_pct=70, vwap=round(float(m.cum[i]), 1),
                        ext=round(F - float(m.cum[i]), 1), broke=1),
            quant=None, ledger=None, commentary=a.remarks(deal, i) if deal else None, vix_prev=13.4, flatten_at="15:40", lock_pct=18, lock_trail_pct=10, book=a.book(bool(deal), trades, cash), pos=pos,
            pos_pending=None, trades=trades, events=a.events(i), lot_size=LOT, published_s=round(t, 3), ideas=None, gateway_time_s=round(t + 0.03, 3), engine_age_ms=60, feed_age_ms=90)
        if full or not self._kept or self._holding != bool(deal):
            self._kept = dict(straddle_watch=self._straddle(i, atm), variants=self._variants(i, s["book"]), voice=self._say(s, pos, t, i, q))
            self._holding = bool(deal)
        return dict(s, **self._kept)

    def _gex(self, ch, F):
        rows = [[k, round((p - c) / 6e7, 4)] for k, c, p, _, _ in ch]
        return dict(ok=True, regime="MIXED", balance=0.08, flip=25310.0, call_wall=25500, put_wall=25000, max_pain=25350, F=round(F, 1), T_days=float(self.m.dte),
                    expiry=self.m.exp, strikes=rows)

    def _straddle(self, i, atm):
        m = self.m
        ser = []
        for j in range(1080, i + 1, 60):
            x = self._pairs.get((atm, j))
            if x is None:
                c, p = float(m.price(atm, "CE", j)), float(m.price(atm, "PE", j))
                x = self._pairs[(atm, j)] = [int(m.t0 + j), round(c + p, 2), round(c, 2), round(p, 2), round(246.0 - 0.0006 * (j - 1080), 2)]
            ser.append(x)
        px = ser[-1][1]
        ago = ser[-6][1] if len(ser) > 6 else px
        q = m.options(i)
        leg = lambda rr: dict(px=q[(atm, rr)]["ltp"], chg5=round(q[(atm, rr)]["mid"] - float(m.price(atm, rr, max(0, i - 300))), 2),       # noqa: E731
                              chg1=round(q[(atm, rr)]["mid"] - float(m.price(atm, rr, max(0, i - 60))), 2), acc=0.0, delta=round(q[(atm, rr)]["delta"], 3),
                              delta5=round(q[(atm, rr)]["delta"], 3), ddelta=0.0, gamma=round(q[(atm, rr)]["gamma"], 5), theta=round(q[(atm, rr)]["theta"], 4))
        return dict(K=atm, since="09:33:00", px=px, ce=ser[-1][2], pe=ser[-1][3], open_px=ser[0][1], vwap=round(sum(x[1] for x in ser) / len(ser), 2),
                    expected=ser[-1][4], theta_min=-0.06, drift_min=round((px - ago) / 5.0, 3), chg5=round(px - ago, 2), excess=round(px - ago + 0.3, 2), thr=14.0,
                    sigma=2.1, expected5=-0.3, expected5_0dte=-0.3, excess_0dte=0.0, zero_dte=False, state="FLAT", leg=None, legs=dict(CE=leg("CE"), PE=leg("PE")),
                    spike=None, spikes=[], shifts=[], series=ser)

    def _accounts(self, pos, trades, cash):
        """one line for each paper account the page lists: the live pair and its shadows (made-up results)"""
        from apex.engine import truefill
        rows = []
        for n in config.panel_books(self.m.day):
            x = self.a.book(bool(pos), trades, cash) if n == "conductor" else self._shadow(n, bool(pos))
            legs = truefill.legs(trades) if n == "conductor" else dict(sweep=2 * x["trades"], touch=0, ltp=0)
            net = round(x["acct"]["close_rs"] - 100000.0, 2)
            rows.append(dict(book=n, label=config.PAIR_LABELS.get(n, n), active=True, fault_at=None, policy="pair", activity={}, trades=x["trades"], funded_net=None,
                             funded_missing=None, funded_qty=None, accounting=None, fills=legs, true_fills=True, depth_priced=0, depth_net=None, holding=x["open"],
                             pending=False, basis="net_order_book", estimated=False, open_fill_in="sweep" if x["open"] else None, acct=x["acct"], capital_change=net, gross=net))
        return rows

    def _shadow(self, n, open_):
        """a shadow account's made-up day"""
        j = self.accounts.index(n)
        net, tr = round(100000.0 * (0.11 - 0.017 * (j % 13)), 2), 2 + j % 3
        w = max(0, min(tr, int(tr * (0.35 + 0.5 * (net > 0)) + 0.5)))
        acct = dict(trades=tr, wins=w, losses=tr - w, flat=0, unknown=0, net_rs=net, ref_rs=net + 400, fees_rs=400.0, legs=dict(sweep=2 * tr, touch=0, ltp=0), incomplete=0,
                    estimated=False, unpriced=0, rule_gain_cash_loss=0, rule_loss_cash_gain=0, adj_n=0, adj_rs=0, legacy_n=0, legacy_rs=0, open_rs=100000.0,
                    close_rs=100000.0 + net, day_rs=net, residual_rs=0, reconciled=True)
        return dict(name=n, trades=tr, wins=w, pnl_pts=round(net / 700, 2), pnl_rs=round(net + 400), capital=round(100000 + net), win_rate=round(100 * w / tr),
                    open=open_ and j % 3 == 0, acct=acct)

    def _conductor(self, pos, i, trades, cash):
        members = [dict(book=b, rule=None, standing="full", ret_per_trade=None, ret_basis="sample") for b in config.PAIR_BOOKS]
        al = None
        if pos:
            other = next(b for b in config.PAIR_BOOKS if b != pos["src"])
            al = dict(src=pos["src"], rr=pos["rr"], key=pos["key"], t_in=pos["t_in"], trigger_t=pos["trigger_t"], source_instance=pos["src"],
                      rows=[dict(book=other, instance=other, state="neutral", rr=None, strike=None, pending=False)], expected=[other])
        inputs = dict(peers=["Bank Nifty", "heavyweights"], tape=True, activity=None, turn_busy=False, turn_held_s=None, history_s=3600, required_s=1260, paused=False)
        return dict(inputs=inputs, features=[], policy="pair", fault=None, members=members, reason="flat: no eligible trigger", asof="",
                    parallel=self._accounts(pos, trades, cash), alignment=al,
                    refused_n=0, refused=[], owner=None, src=pos["src"] if pos else None, buys_until="14:45")

    def _forecast(self, q, pos, t, atm, lean):
        """the option forecast: made-up chances for the held option and the strikes beside it"""
        def row(k, rr, tag):
            up = 0.36 + 0.07 * lean * (1 if rr == "CE" else -1) + 0.02 * math.sin(t / 41.0)
            dn = 0.71 - up
            return dict(strike=k, side=rr, tag=tag, ask=q[(k, rr)]["ask"], up=round(up, 4), down=round(dn, 4), flat=round(1 - up - dn, 4), up60=round(up / 5, 4),
                        down60=round(dn / 5, 4), edge=round(up - dn, 4), above_line=False, rng60=[-0.04, -0.01, 0.0, 0.01, 0.04], rng300=[-0.09, -0.04, 0.0, 0.05, 0.1])
        rows = [row(pos["strike"], pos["rr"], "held")] if pos else []
        rows += [row(k, rr, "exe") for k, rr in ((atm, "CE"), (atm, "PE"), (atm - STEP, "CE"), (atm + STEP, "PE")) if not pos or (k, rr) != (pos["strike"], pos["rr"])]
        return dict(ok=True, ready=True, why=None, model="sample", trained_through=None, in_sample=False, horizon_s=300, short_s=60, barrier_pct=5, line_in=None, line_out=None,
                    expiry=self.m.exp, rows=rows, near=[row(k, rr, "near") for k in (atm - STEP, atm, atm + STEP) for rr in ("CE", "PE")], missing=[], signals=0,
                    last=None, ranges=True, t=round(t, 3), range_model="sample", range_trained_through=None, evaluation=None, books={})

    def _variants(self, i, mine):
        """the live account and its shadows with made-up results, and the books that are holding"""
        out = [mine if n == "conductor" else self._shadow(n, mine["open"]) for n in self.accounts]
        for n, b in self.books(i).items():
            pts = sum(t["pnl_pts"] for t in b.trades) + ((b.pos["last"] - b.pos["entry"]) if b.pos else 0.0)
            w = sum(1 for t in b.trades if t["pnl_pts"] > 0)
            out.append(dict(name=n, trades=len(b.trades), wins=w, pnl_pts=round(pts, 2), pnl_rs=round(pts * 700), capital=round(100000 + pts * 700),
                            win_rate=round(100 * w / len(b.trades)) if b.trades else None, open=b.pos is not None, acct=None))
        return out

    def _say(self, s, pos, t, i, q):
        """the 'what I would do now' card: the engine's own voice, reading this made-up market"""
        from apex.engine import avwap, sidenow
        from apex.engine.voice import Voice
        m = self.m
        if self._voice is None:
            i_ = np.arange(SECONDS)
            D = NS(day=m.day, fwd=m.F, hm=555.0 + i_ / 60.0, t_open=m.t0, dte0=False, bnf=m.bank, hwl=m.hwl, hww=m.hww)
            pri = [(d, *(25255.0 + 9.0 * k + x * np.ones(375) + 25.0 * np.sin(np.arange(375) / 47.0 + k) for x in (5.0, -5.0, 0.0)), np.full(375, 9000.0))
                   for k, d in enumerate(m.before)]
            self._voice = (Voice(), D, avwap.Live(m.day, t_open=m.t0, prior=pri, persist=False), {})
            self._book = NS(pos=None, trades=[], capital=100000.0, ctl={}, day=m.day)
            from apex.engine.impulse import ImpulseWindow
            self._impulse = [ImpulseWindow(config.PB_WINDOW_S), 0]
        V, D, av, memo = self._voice
        n = i // 60
        bars = m.F[:n * 60].reshape(-1, 60) if n else np.empty((0, 60))
        av.h[:n], av.l[:n], av.c[:n], av.v[:n] = (bars.max(1), bars.min(1), bars[:, -1], 12000.0) if n else ((), (), (), ())
        self._book.trades, self._book.pos, self._book.capital = s["trades"][::-1], pos, s["book"]["capital_exact"]
        w, done = self._impulse
        for j in range(done, i + 1):
            w.add(m.t0 + j, m.spot[j])
        self._impulse[1] = i + 1
        # as after their purchases of this morning: the Pullback has used Nifty's move, the Breakout its put
        view, first = w.view(t), m.spot[:3100]
        used = dict(apex_edge={"pb_done": [view["d"], round(view["ext_t"] or 0.0, 1)]}, spot_orb45={"orb_done": [-1]})
        two = {b: NS(name=b, p=config.VARIANTS[b], pos=None, ctl=used[b], trades=[], capital=100000.0, last_exit_s=None) for b in config.PAIR_BOOKS}
        day = dict(or_hi=_r5(first.max()), or_lo=_r5(first.min()), or_done=True, or_late=False, hi=s["spot_range"]["hi"], lo=s["spot_range"]["lo"], t0=m.t0)
        by = {m.key(k, rr): dict(o, key=m.key(k, rr), strike=k, rr=rr, age=0.1, depth_age=0.1, bid=o["bid"], ask=o["ask"]) for (k, rr), o in q.items()}
        eng = NS(books={"conductor": self._book, **two}, _council_ad={"c20_9y": NS(D=D, strat=None)}, avwap=av, dte0=False, now_dt=None,
                 conductor=NS(policy="pair", members=[{"book": b} for b in config.PAIR_BOOKS], recent=[], reason="flat: no eligible trigger", day=m.day, events=0, features=[]))
        ctx = dict(now_s=t, now_dt=datetime.datetime.fromtimestamp(t, config.IST), by_key=by, spot=s["spot"], fut=s["fut"], blackout={"on": False}, w0=m.exp, day=day,
                   pb=view, spot_age=0.1, spot_hi=s["spot_range"]["hi"], spot_lo=s["spot_range"]["lo"], domino=s["domino"], episode=s["episode"], advisors={})
        v = dict(V.view(eng, ctx) or {})
        if v.get("now") is None:                             # the band of the Breakout needs earlier sessions: read the side without it
            r = sidenow.read(i, D.fwd, None, memo)
            if r:
                r.update(expiry=False, record=sidenow.record(r["score"], False) if r["side"] else None, buy=None)
            v["now"] = r
        v["buys_until"] = v.get("buys_until") or "14:45"
        return v

    # ---- the side files, each stamped with the sample's own day and time
    def files(self, t):
        m, i = self.m, int(t - self.m.t0)
        out = {"nifty_breadth": self._breadth(t, i), "side_watch": self._side(t, i), "premium_hold": self._premium(t, i)}
        money = self._money(i)
        deal, trades, _ = self.a.at(i)
        out["agree"] = self._agreement(t, i, deal, trades)
        out["trade_card"] = self._tradecard(t, i, money, deal, trades) if deal else {"ok": True, "held": False, "made": t}
        if money:
            out["money_map"] = dict(money, made=t)
        out.update(self.slow)
        return {k: v for k, v in out.items() if v is not None}

    def _agreement(self, t, i, deal, trades):
        from apex.engine import agree
        if self._agree is None:
            self._agree = [agree.Live(self.m.day, (agree.load(os.path.join(config.LEARN_DIR, "agree.json")) or {}).get("table"), config.PAIR_BOOKS), None]
        bk = self.books(i)
        bk["conductor"] = NS(pos=deal and deal["pos"], trades=trades[::-1])
        self._agree[1] = self._agree[0].step(bk, "conductor", t, self.a.clock(i)) or self._agree[1]
        return dict(self._agree[1], made=t)

    def _money(self, i):
        from apex.engine import moneymap, tradecard
        if self._map is None:
            self._map = [moneymap.Live(self.m.day, self.m.exp), tradecard.Tracker(self.m.day), -1]
        live, tracker, done = self._map
        for n in range(done + 1, i // 60):                   # one step for each finished minute, as the engine does
            j = n * 60 + 59
            q, (rows, stamp) = self.m.options(j), self.m.chain(j)
            view = live.minute(n, float(self.m.F[j]), {str(r[0]): {"call": r[1], "put": r[2]} for r in rows}, {k: o["mid"] for k, o in q.items()},
                               self.m.t0 + j - stamp, None)
            tracker.note(view)
            self._map[2] = n
        return live.view()

    def _tradecard(self, t, i, money, deal, trades):
        from apex.engine import tradecard, winchance
        from apex.engine.tradecard import leaders
        p, buy = deal["pos"], deal["buy"]
        o = self.m.options(i)[(p["strike"], p["rr"])]
        gain, own = 100.0 * (o["bid"] / p["entry"] - 1.0), [x for x in trades if x["src"] == p["src"]]
        won = sum(1 for x in own if x["net_rs"] > 0)
        rows = [dict(key=p["src"], pnl_pct=round(sum(x["ret_pct"] for x in own), 1), trades=len(own), lost=len(own) - won, won=won, is_account=True,
                     pos=dict(side=p["rr"], since=p["time_in"], held_min=(i - buy) / 60.0, open_pnl_pct=round(gain, 1)))]
        for n, b in self.books(i).items():
            w = sum(1 for x in b.trades if x["pnl_pts"] > 0)
            rows.append(dict(key=n, pnl_pct=round(sum(x["ret_pct"] for x in b.trades), 1), trades=len(b.trades), lost=len(b.trades) - w, won=w,
                             pos=dict(side=b.pos["rr"], since=b.pos["time_in"], held_min=round((t - b.pos["t_in"]) / 60.0, 1),
                                      open_pnl_pct=round(100.0 * (b.pos["last"] / b.pos["entry"] - 1.0), 1)) if b.pos else None))
        tr = dict(side=p["rr"], strike=p["strike"], entry=p["entry"], book=p["src"], key=f"{p['key']}|{p['t_in']}", t_in=p["t_in"], time_in=p["time_in"], name=p["key"])
        card = tradecard.build(money, self._map[1], tr, winchance.chance(winchance.load(), p["src"], gain, float(i - buy)), gain, float(i - buy),
                               buy // 60 - 1, leaders=leaders.top_books(rows, dict(side=p["rr"], book=p["src"])))
        return dict(card, made=t)

    def _lines(self, i):
        """the options' average-price lines: {(strike, side): [today, the session before, the one before that]}"""
        m, out = self.m, {}
        for rr in ("CE", "PE"):
            cols = [np.asarray(m.price(m.K, rr, i, F), float) for F in (float(m.cum[i]), 25291.0, 25268.0)]
            for j, k in enumerate(m.K):
                out[(int(k), rr)] = [round(float(c[j]), 2) for c in cols]
        return out

    def _breadth(self, t, i):
        """the fifty stocks and the average-price lines: the file the levels and the stocks of the evidence are read from"""
        m, n = self.m, i // 60                               # n: finished minutes
        rows = [[s, w, sec, int(t), round(float(m.stock(s, i)), 2)] for s, (w, sec) in m.stocks.items()]
        q, hm = m.options(i), lambda b: f"{(555 + b) // 60:02d}:{(555 + b) % 60:02d}"
        lows = [b for b in (57, 70) if b + 3 <= n]           # the two turns of the made-up morning: 10:06 high, 10:13 low
        highs = [b for b in (39, 51) if b + 3 <= n]
        opts, swings, marks, lines = {}, {}, {"FUT": [_r5(m.F[i]), int(t)]}, self._lines(i)
        since = {(b, rr): np.asarray(m.price(m.K, rr, i, float(np.mean(m.F[b * 60:i + 1]))), float) for b in lows + highs for rr in ("CE", "PE")}
        for (k, rr), o in q.items():
            if abs(k - 25350) > 400:
                continue
            key, up, j = f"{k}|{rr}", rr == "CE", (k - int(m.K[0])) // STEP
            opts[key], marks[key] = lines[(k, rr)], [o["ltp"], int(t)]
            piv = [dict(kind=kind, t=hm(b), known=hm(b + 3), line=round(float(since[(b, rr)][j]), 2), rank=2.4, broke=False, prominence=4.0, departure=9.0)
                   for b, kind in [(b, "low" if up else "high") for b in lows] + [(b, "high" if up else "low") for b in highs]]
            swings[key] = dict(minutes=min(n, 60), pivots=piv, timing=dict(latest=True, prior=None, bounce=up, follow=up), continuous=min(n, 60))
        F = lambda b: round(float(np.mean(m.F[b * 60:i + 1])), 2)                                                                             # noqa: E731
        fp = [dict(kind="low", start=hm(b), known=hm(b + 3), line=F(b), rank=5.0, prominence=38.0, reach=42, order=j + 1) for j, b in enumerate(lows)]
        fp += [dict(kind="high", start=hm(b), known=hm(b + 3), line=F(b), rank=4.0, prominence=30.0, reach=30, order=j + 1) for j, b in enumerate(highs)]
        fut = dict(expiry=m.exp, today=round(float(m.cum[i]), 2), previous=25262.4, second=25241.8, methods={d: "snapshot" for d in m.before[-2:]}, pivots=fp, earlier=[])
        idx = {"NIFTY|SPOT": [_r5(m.spot[i]), int(t)], "NIFTY|FUT": [_r5(m.F[i]), int(t)], "BANKNIFTY|SPOT": [round(float(m.bank[i]), 2), int(t)]}
        idx.update({f"{r[0]}|EQ": [r[4], int(t)] for r in rows})
        ch, stamp = m.chain(i)
        oi = {f"{r[0]}|{rr}": [r[1 + (rr == "PE")], round(stamp, 3)] for r in ch for rr in ("CE", "PE")}
        depth = {}
        for (k, rr), o in q.items():
            if abs(k - 25350) <= 150:
                lv = lambda px, s, qty: [[_r5(px + s * 0.05 * j), int(qty * (1 + 0.7 * j)) // LOT * LOT or LOT, 2 + j] for j in range(5)]    # noqa: E731
                depth[f"{k}|{rr}"] = dict(stamp=round(t - 0.05, 3), received=round(t - 0.03, 3), volume=o["ttq"], bids=lv(o["bid"], -1, o["bqty"]), asks=lv(o["ask"], 1, o["aqty"]))
        return dict(
            day=m.day, made=t, asof=m.before[-1], verified=m.before[-1], status="Streaming", stream="sample", resolved=len(rows),
            stats=dict(accepted=1, stale=0, bad=0, duplicate=0, gaps=0), attempts=1, last_seen={}, av={}, cash_health={},
            reader=dict(stage="wait", progress_age_s=0.2, remaining_s=59, last_disconnect=None), receiving=len(rows), fresh=len(rows),
            fresh_weight=round(sum(r[1] for r in rows), 4), stocks=rows, anchor_status="Ready", write_failures=0, max_gap=1, previous_cycle_ms={}, max_write_gap_s=1,
            previous_write_age_s=1, previous_write=t - 1, last_failure=None, sampler_errors=0, sampler_kept=0,
            anchors=dict(day=m.day, made=t, previous=m.before[-1], second=m.before[-2], expiry=m.exp, future=fut, options=opts, earlier={}, marks=marks, generation=0,
                         swings=dict(through=hm(n), rows=swings, days={}), common=[dict(x, lines={}) for x in fp],
                         context=dict(markets=idx, depth=depth, oi={m.exp: oi}, oiClock="field", monthly=m.exp,
                                      terms={m.exp: {f"{k}|{rr}": [o["bid"], o["ask"], round(t - 0.05, 3)] for (k, rr), o in q.items()}})))

    def _side(self, t, i):
        """which side's options trade above yesterday's average price"""
        m, made = self.m, self.m.t0 + (i // 60) * 60 + 1
        kc, kp, lines = 25300, 25400, self._lines(i)

        def one(k, rr):
            px, line = m.options(i)[(k, rr)]["ltp"], lines[(k, rr)][1]
            up = px >= line
            return dict(strike=k, side=rr, px=px, line=line, gap_pct=round(100.0 * (px / line - 1.0), 1), state=int(up), word="above" if up else "below", since="10:16", want=k)
        c, p = one(kc, "CE"), one(kp, "PE")
        from apex.engine import sidewatch
        return dict(day=m.day, expiry=m.exp, t=self.a.clock(i)[:5], asof=m.before[-1], ok=True, F=round(float(m.F[i]), 1), call=c, put=p, missed=0,
                    calls=sidewatch.verdict(p["state"], c["state"]), puts=sidewatch.verdict(c["state"], p["state"]), state={}, samples=None, made=made)

    def _premium(self, t, i):
        """an option that costs more than it did when Nifty last stood here"""
        m, on = self.m, i >= BUY_AT + 90
        px = m.options(i)[(25350, "CE")]["ltp"]
        base = dict(ok=True, day=m.day, expiry=m.exp, t=self.a.clock(i // 60 * 60)[:5], made=m.t0 + (i // 60) * 60 + 1, events=[], n_active=0)
        if on:
            lvl, then = round(float(m.spot[i]), 1), round(px - 6.2, 2)
            cur = dict(strike=25350, s=lvl, m0=50, p0=then, p1=px, fair=round(then + 0.4, 2), extra=5.8, basis=1.2, vol=0.3, raw=6.2, decay=-0.4, other=-3.1, beats=2, refs=2,
                       kind="lean", exc=0, gap=14, rng=12, tight=False, prob=None, pcr=1.04, dpcr15=0.02, dpcr30=0.03, ce15=-1.1, pe15=2.6, oi="with")
            base.update(n_active=1, events=[dict(
                side="CE", mode="sat", strike=25350, active=True, start="10:16", last=base["t"], mins=max(1, i // 60 - 61), level=lvl, then_t="10:05", then_px=then, start_px=px,
                extra_start=5.1, extra_max=6.4, now_px=px, peak_px=px, low_px=then, since_pct=2.1, best_pct=6.0, worst_pct=-1.2, cur=cur, cur_then_t="10:05",
                oi_start="with", prob_start=None, why="the other side got cheaper: buyers lean to this side")])
        return base

    # ---- the files that take longer: made in the background
    def indicators(self, i):
        """the 127 indicator readings on this market's finished minutes"""
        from apex.engine import indicators as IND, indpanel as IP
        m, n = self.m, min(i // 60, 375)
        pri = [(d, *(25255.0 + 9.0 * k + x + 25.0 * np.sin(np.arange(375) / 47.0 + k) for x in (5.0, -5.0, 0.0)), np.full(375, 9000.0)) for k, d in enumerate(m.before)]
        B = IND.Book(m.day, pri)
        w = n * 60 + 1
        B.sec["px"][:w], B.sec["cv"][:w] = m.F[:w], 41.0 * np.arange(w)
        B.sec["bq"][:w], B.sec["aq"][:w] = 9000.0 + 2500.0 * np.sin(np.arange(w) / 58.0), 8400.0
        for b in range(n):
            B.close(b, None, float(m.cum[b * 60 + 59]))
        v = IP._clean(IP.build_view(*B.cols(n), m.day, n, IP.load_record()))
        return dict(v, made=m.t0 + i, day=m.day)

    def shadows(self, i):
        """the panel of the other paper books"""
        from apex.engine import indpanel as IP, learning, track
        v = IP._clean(IP.shadow_view(self.books(i), "conductor", track.load(), accounts=learning.SHADOW_ACCOUNTS, now_s=self.m.t0 + i))
        return dict(v, t=self.a.clock(i)[:5], day=self.m.day)

    def lab_row(self, i):
        """one second of this market as the forecaster reads it"""
        m, q = self.m, self.m.options(i)
        ks = np.arange(25100, 25650, STEP)
        o = lambda f: np.array([[q[(int(k), rr)][f] for rr in ("CE", "PE")] for k in ks], float)                                              # noqa: E731
        return dict(t=m.t0 + i, fb=_r5(m.F[i] - 0.4), fa=_r5(m.F[i] + 0.4), fl=_r5(m.F[i]), fv=41.0 * i, fbq=500.0 + 200 * m.lean(i), faq=500.0, K=ks.astype(float),
                    ob=o("bid"), oa=o("ask"), og=np.full((len(ks), 2), 0.3), expiry=m.exp)


# ── the evidence observer: the project's own worker, on the sample's clock ──
SHIM = r"""'use strict';
// Written by apex/preview_server.py. The observer's clock is the sample's, and it says "ok" when a publication is handled.
const real=Date.now.bind(Date),R=Date;let base=real(),from=real(),speed=1;
const now=()=>base+(real()-from)*speed;
global.Date=class extends R{constructor(...a){a.length?super(...a):super(now());}static now(){return Math.floor(now());}};
const rl=require('node:readline'),create=rl.createInterface;
rl.createInterface=function(...args){
  const io=create.apply(this,args),on=io.on.bind(io);
  io.on=(name,fn)=>name!=='line'?on(name,fn):on('line',line=>{
    if(line.startsWith('clock\t')){const [,t,v]=line.split('\t');base=Number(t)*1000;from=real();speed=Number(v);return;}
    try{fn(line);}finally{process.stdout.write('ok\n');}
  });
  return io;
};
"""


class Observer:
    """apex/session_evidence.cjs, fed with the sample. Without node there is none, and the page says so as it does live."""

    def __init__(self, root, port):
        self.dir, self.live, self.seq, self.p = os.path.join(root, "evidence"), os.path.join(root, "live"), 0, None
        os.makedirs(self.dir, exist_ok=True)
        os.makedirs(self.live, exist_ok=True)
        node, shim = shutil.which("node"), os.path.join(root, "clock.cjs")
        if not node:
            return
        with open(shim, "w", encoding="utf-8") as f:
            f.write(SHIM)
        env = {k: os.environ[k] for k in ("SystemRoot", "PATH", "TEMP") if k in os.environ}
        env["APEX_OBSERVER_NS"] = str(time.time_ns())
        self._log = open(os.path.join(root, "observer.log"), "wb")
        self.p = subprocess.Popen([node, "--require", shim, os.path.join(_ROOT, "apex", "session_evidence.cjs"), self.dir, self.live, f"_{port}"],
                                  stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=self._log, env=env)

    @property
    def running(self):
        return self.p is not None and self.p.poll() is None

    def feed(self, t, text, speed):
        if not self.running:
            return
        self.seq += 2
        try:
            self.p.stdin.write(f"clock\t{t}\t{speed}\n{self.seq}\t{text}\n".encode("utf-8"))
            self.p.stdin.flush()
            self.p.stdout.readline()
        except OSError:
            pass

    def packet(self):
        try:
            with open(os.path.join(self.dir, "current.json"), "rb") as f:
                return f.read()
        except OSError:
            return None

    def stop(self):
        if self.running:
            self.p.terminate()


class Session:
    """The running sample: fills the observer's history, then follows the clock. One for the whole server."""

    def __init__(self, port):
        for old in glob.glob(os.path.join(tempfile.gettempdir(), "apex_sample_*")):     # left by a preview that was closed by force
            if time.time() - os.path.getmtime(old) > 86400:
                shutil.rmtree(old, ignore_errors=True)
        self.port, self.root = port, tempfile.mkdtemp(prefix="apex_sample_")
        self.s, self.ready, self.fault, self.halt = None, threading.Event(), None, threading.Event()
        self.text, self.ticks, self.items, self.version, self.f = "{}", "{}", [], 0, {}
        self.obs = Observer(self.root, port)
        threading.Thread(target=self._run, daemon=True).start()

    def now(self):
        return self.start + (time.monotonic() - self.mono)

    def _write(self, files, names=None):
        for n, v in files.items():
            if names is None or n in names:
                p = os.path.join(self.obs.live, f"{n}_{self.port}.json")
                with open(p + ".tmp", "w", encoding="utf-8") as f:
                    f.write(json.dumps(v, allow_nan=False, default=_plain))
                os.replace(p + ".tmp", p)

    def _run(self):
        try:
            self.s = s = Sample()
            self.items = [dict(id=v, key=k, kind="OPT" if "|OPT|" in k else k.split("|")[-1], sym=k.split("|")[0],
                               strike=int(k.split("|")[3]) if "|OPT|" in k else None, rr=k[-2:] if "|OPT|" in k else None,
                               expiry=self.s.m.exp if "|OPT|" in k else None) for k, v in s.m.ids.items()]
            threading.Thread(target=self._background, daemon=True).start()
            for n, i in enumerate(HISTORY):
                if self.halt.is_set():
                    return
                t = s.m.t0 + i + 0.5
                self._publish(t, 0, full=n % 10 == 0)
            self.start, self.mono = s.m.t0 + SHOW_FROM, time.monotonic()
            self.ready.set()
            while not self.halt.wait(0.25):
                t = self.now()
                if t - s.m.t0 > 21000:                           # 15:05: stop moving, never an invented close
                    return
                self._publish(t, 1, full=True)
        except Exception as e:                                   # shown on the page and in the window, never a silent blank
            import traceback
            traceback.print_exc()
            self.fault = f"{type(e).__name__}: {e}"
            self.ready.set()

    def _publish(self, t, speed, full):
        s, i = self.s, int(t - self.s.m.t0)
        if self.f.get("i") != i:
            files = s.files(t) if full else dict(self.f, nifty_breadth=s._breadth(t, i))
            self.f = dict(files, i=i)
            self._write({k: v for k, v in files.items() if k != "i"}, None if full else ("nifty_breadth",))
        st = s.state(t, full)
        text = json.dumps(st, allow_nan=False, default=_plain)
        self.obs.feed(round(t, 3), text, speed)
        rows = [[h["id"], round((h["bid"] + h["ask"]) / 2, 2), h["bid"], h["ask"], h["bqty"], h["aqty"], h["ttq"], None, 60] for h in st["heroes"]]
        rows += [[e["id"], e["ltp"], e["ltp"], e["ltp"], 0, 0, 0, None, 60] for e in st["eq"]]
        rows += [[0, st["spot"], st["spot"], st["spot"], 0, 0, 0, None, 60], [1, st["fut"], st["fut_bid"], st["fut_ask"], 0, 0, st["fut_book"]["ttq"], None, 60]]
        self.text, self.ticks, self.version = text, json.dumps(dict(v=1, r=rows)), self.version + 1

    def _background(self):
        """the forecaster (one step a second), the indicators and the other books (once a minute)"""
        s, lab, at, minute = self.s, None, SHOW_FROM - 660, -1
        try:
            from apex.forecast_lab import core
            lab = core.Lab(n_paths=100)
        except Exception as e:
            s.slow["forecast_lab"] = dict(ok=False, why=f"{type(e).__name__}: {e}")
        while not self.halt.is_set():
            i = int(self.now() - s.m.t0) if self.ready.is_set() and not self.fault else SHOW_FROM
            if i // 60 != minute:
                minute = i // 60
                for name, make in (("indicators", s.indicators), ("shadow_books", s.shadows)):
                    try:
                        s.slow[name] = make(i)
                    except Exception as e:
                        s.slow[name] = dict(ok=False, err=f"{type(e).__name__}: {e}")
            if lab is not None and at <= i:
                while at <= i and not self.halt.is_set():
                    lab.step(s.lab_row(at))
                    at += 1
                p = lab.panel()
                s.slow["forecast_lab"] = dict(p, date=s.m.day, errors=0, runner=None)
            self.halt.wait(0.4)

    def stop(self):
        self.halt.set()
        self.obs.stop()
        shutil.rmtree(self.root, ignore_errors=True)


def _plain(x):
    """numpy numbers as plain ones"""
    if isinstance(x, np.ndarray):
        return x.tolist()
    if isinstance(x, np.generic):
        return x.item()
    raise TypeError(type(x).__name__)


SESSION = None
_SESSION_LOCK = threading.Lock()


def session(port=8785):
    global SESSION
    with _SESSION_LOCK:
        if SESSION is None:
            SESSION = Session(port)
        return SESSION


# ── the server ──────────────────────────────────────────────────────────────
app = FastAPI(title="ApexOptions UI Preview")


@app.middleware("http")
async def no_cache(request, call_next):
    """13 Dec: an edited panels.js / style.css must be picked up on a normal reload, as the gateway already does. The Date header is
    the sample's clock: the forecast panel judges the age of its file by it."""
    resp = await call_next(request)
    resp.headers["Cache-Control"] = "no-store, max-age=0"
    s = SESSION
    if s is not None and s.ready.is_set() and not s.fault:
        resp.headers["Date"] = time.strftime("%a, %d %b %Y %H:%M:%S GMT", time.gmtime(s.now()))
    return resp


def page(clock_ms: int) -> str:
    """the real page, with the browser's clock moved to the sample's and the sample label put on it"""
    with open(os.path.join(STATIC_DIR, "index.html"), "r", encoding="utf-8", newline="") as f:
        html = f.read()
    move = ("<script>(()=>{const R=Date,p=performance.now(),b=%d,now=()=>b+performance.now()-p;"
            "window.Date=class extends R{constructor(...a){a.length?super(...a):super(now());}static now(){return Math.floor(now());}};})();</script>" % clock_ms)
    # in the strip under the header: in sight wherever the page is scrolled to, and over nothing
    tag = ('<div id="sampleTag" role="note" style="flex:none;margin-left:auto;padding:0 14px;border-radius:999px;background:#ffd34d;color:#1b1400;'
           f'font:700 14px/24px system-ui,sans-serif;white-space:nowrap">{SAMPLE_TAG}</div>')
    html = re.sub(r"(?i)<head>", lambda x: x.group(0) + move, html, count=1)
    html = re.sub(r"(?is)<title>.*?</title>", "<title>SAMPLE DATA · ApexOptions</title>", html, count=1)
    html = re.sub(r'(<span id="buildStamp"[^>]*>)[^<]*', lambda x: x.group(1) + "sample data", html, count=1)
    html, put = re.subn(r'(?i)<div class="tradeflash" id="tradeflash"[^>]*></div>', lambda x: x.group(0) + tag, html, count=1)
    return html if put else re.sub(r"(?i)<body[^>]*>", lambda x: x.group(0) + tag, html, count=1)


async def _wait(s, seconds=180):
    for _ in range(seconds * 5):
        if s.ready.is_set():
            return s.fault is None
        await asyncio.sleep(0.2)
    return False


@app.get("/")
async def get_index():
    s = session()
    if not await _wait(s):
        return Response(f"The sample could not be made: {s.fault or 'it took too long'}", status_code=500, media_type="text/plain")
    return Response(page(int(s.now() * 1000)), media_type="text/html")


@app.get("/static/live/{name}")
def live_sample(name: str):
    s, stem = session(), re.sub(r"(_\d+)?\.json$", "", name)      # the page asks for <stem>_<port>.json off the live port
    v = s.f.get(stem) if stem != "i" else None
    if v is None:
        return Response('{"ok":false,"why":"being made"}', status_code=404, media_type="application/json")
    return Response(json.dumps(v, allow_nan=False, default=_plain), media_type="application/json")


app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/api/instruments")
def get_instruments():
    return {"version": 1, "items": session().items}


@app.get("/api/state")
def get_state():
    return Response(session().text, media_type="application/json")


@app.get("/api/evidence")
def get_evidence():
    s = session()
    head = {"X-Apex-Build": BUILD, "X-Apex-Observer": "running" if s.obs.running else "inactive"}
    data = s.obs.packet() if s.obs.running else None
    return Response(data, media_type="application/json", headers=head) if data else Response(status_code=503, headers=head)


async def _follow(ws, pick):
    await ws.accept()
    s, seen = session(), -1
    try:
        while True:
            if s.version != seen and s.ready.is_set():
                seen = s.version
                await ws.send_text(pick(s))
            await asyncio.sleep(0.05)
    except (WebSocketDisconnect, asyncio.CancelledError, RuntimeError):
        pass


@app.websocket("/ws/state")
async def ws_state(ws: WebSocket):
    await _follow(ws, lambda s: s.text)


@app.websocket("/ws/ticks")
async def ws_ticks(ws: WebSocket):
    await _follow(ws, lambda s: s.ticks)


# ── the recorded scenes ─────────────────────────────────────────────────────
RIG = os.path.join(_ROOT, "research", "ui30", "rig")
LIVE_PORTS = (8780, 8788)


def recorded_command(port: int, scene: str = "held_win"):
    """The command that serves the real page on a recorded session, or None when node or the recordings are missing."""
    node, tape = shutil.which("node"), os.path.join(RIG, "tape")
    if port in LIVE_PORTS or not node or not os.path.isfile(os.path.join(RIG, "server.mjs")):
        return None
    if not (os.path.isdir(tape) and any(os.path.isfile(os.path.join(tape, d, "head.json")) for d in os.listdir(tape))):
        return None
    return [node, os.path.join(RIG, "server.mjs"), "--port", str(port), "--work", os.path.join(tempfile.gettempdir(), "apex_preview"),
            "--static", STATIC_DIR, "--scenario", scene]


def run_recorded(port: int, scene: str = "held_win") -> bool:
    """Serve the recorded session until Ctrl+C. False when it cannot be served (the caller then shows the sample)."""
    cmd = recorded_command(port, scene)
    if cmd is None:
        return False
    print(f"\nPREVIEW, recorded session of 24 Dec 2026, scene '{scene}'. No orders, no engine.")
    print(f"Open http://127.0.0.1:{port}/?scenario={scene}   (the first answer takes 10 to 60 s; all scenes: http://127.0.0.1:{port}/rig)\n", flush=True)
    p = subprocess.Popen(cmd, cwd=RIG)
    try:
        return p.wait() == 0
    except KeyboardInterrupt:
        return True
    finally:
        if p.poll() is None:
            p.terminate()


def run_preview(port: int = 8785):
    print(f"\nPREVIEW, {SAMPLE_TAG}. No orders, no engine.")
    print(f"Open http://127.0.0.1:{port}   (ready in one to three minutes)\n", flush=True)
    s = session(port)
    try:
        uvicorn.run(app, host="127.0.0.1", port=port, log_level="warning", date_header=False)
    finally:
        s.stop()


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8785
    scene = sys.argv[2] if len(sys.argv) > 2 else "held_win"
    if port in LIVE_PORTS:
        sys.exit(f"refused: {port} is a live port")
    if scene == "sample" or not run_recorded(port, scene):
        run_preview(port)
