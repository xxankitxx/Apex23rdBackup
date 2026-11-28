"""twin: the fast research twin of a new-entry rule (a17_new_vol).

A rule is a function  state(ctx) -> {"CE": bool array, "PE": bool array}  over the N seconds of a session: True where
the rule's yes/no conditions all hold for that side AT that second (rows <= i only). The twin turns the state into
signals exactly as the thrust books do (the first second of a stretch, at most one per side per GAP seconds, counted
whether or not the account could take it) and lets fastlab.run trade them: one position at a time, the champion's
contract choice and exit ladder, the buy at the next second's ask, the sale at the next second's bid, no entry in a
data blackout. It is a research tool: every rule that survives is re-run as a real strategy class with lab.play_class.

ctx gives the per-second arrays: D, X (fastlab.features), M (s01.my_features), and opt(side) -> per-second arrays of
the contract the champion's picker would buy for that side (computed only on the rows asked for).
"""
import os
import pickle

import numpy as np

import common as C
import s01_grid as S1
from common import FL, lab

GAP = 600
_CTX = {}


FKEYS = ("mom60", "mom180", "mom300", "mom600", "mom900", "mom1200", "mom1800", "mom3600",
         "hi300", "lo300", "hi600", "lo600", "hi900", "lo900", "hi1200", "lo1200", "hi1800", "lo1800", "hi3600", "lo3600",
         "rng300", "rng600", "rng900", "rng1200", "rng1800", "rng3600", "day_rng", "dhi", "dlo", "er300", "er1200", "er3600",
         "iv", "iv300", "iv_rich", "straddle", "em15", "since_gap", "vix", "hw60", "hw300", "bn60", "fin60", "brd300")


class Ctx:
    """one session: D (fastlab day), f (per-second causal feature arrays), o (per-second arrays of the contract the
    champion's picker would buy, each side). The feature arrays are cached in this folder (feat_<day>.npz)."""

    def __init__(self, day):
        self.day = day
        self.D = D = C.load(day)
        p = os.path.join(C.HERE, f"feat_{day}.npz")
        if not os.path.exists(p):
            X = FL.features(D)
            M = S1.my_features(D, X)
            f = {k: X[k].astype(np.float32) for k in FKEYS}
            f.update({k: v.astype(np.float32) for k, v in M.items()})
            np.savez_compressed(p, **f)
        with np.load(p) as z:
            self.f = {k: z[k].astype(float) for k in z.files}
        self.f["fs"] = D["fs"]
        with np.load(os.path.join(C.HERE, f"opt_{day}.npz")) as z:
            self.o = {s: {k: z[f"{s}_{k}"].astype(float) for k in ("j", "bid", "ask", "iv", "delta", "gamma", "theta")} for s in ("CE", "PE")}
        self.dte = C.dte(D)
        self.exp = bool(D["dte0"])
        self.N = FL.N
        self.sec = np.arange(FL.N)
        self.mins = 555.0 + self.sec / 60.0
        self.rows_ok = (~D["black"]) & np.isfinite(D["fs"]) & np.isfinite(D["fwd"])
        self._opt = {}

    def opt(self, rows):
        """{side: dict of arrays over ALL N seconds (NaN outside `rows`)}: j, bid, ask, iv (vol pts), delta, gamma,
        theta (|pts| per trading minute), req10 (index points needed for +10 % at the bid after 10 min of theta)."""
        rows = np.asarray(rows)
        key = (len(rows), int(rows[0]) if len(rows) else -1, int(rows.sum()) if len(rows) else -1)
        if key in self._opt:
            return self._opt[key]
        out = {}
        if len(rows):
            pk = S1.picks(self.D, rows)
        for side in ("CE", "PE"):
            o = {k: np.full(self.N, np.nan) for k in ("j", "bid", "ask", "iv", "delta", "gamma", "theta")}
            if len(rows):
                j, bid, ask, iv, ad, gm, th = pk[side]
                good = (j >= 0) & np.isfinite(iv)
                for k, a in (("j", j.astype(float)), ("bid", bid), ("ask", ask), ("iv", 100.0 * iv), ("delta", ad), ("gamma", gm), ("theta", th)):
                    o[k][rows] = np.where(good, a, np.nan)
            out[side] = o
        self._opt[key] = out
        return out


def ctx(day):
    if day not in _CTX:
        _CTX.clear()                      # one session in memory at a time
        _CTX[day] = Ctx(day)
    return _CTX[day]


def req_move(o, tgt=0.10, mins=10.0):
    """index points the option needs for +tgt at the BID after `mins` trading minutes of theta (delta-gamma)."""
    need = tgt * o["ask"] + (o["ask"] - o["bid"]) + mins * o["theta"]
    d, g = o["delta"], o["gamma"]
    return (-d + np.sqrt(d * d + 2.0 * g * need)) / g


def edges(state, gap=GAP):
    """rows where `state` turns True (the first second of a stretch), at most one per `gap` seconds."""
    s = np.asarray(state, bool)
    first = np.flatnonzero(s & ~np.concatenate([[False], s[:-1]]))
    out, last = [], -10 ** 9
    for i in first:
        if i - last >= gap:
            out.append(int(i))
            last = i
    return out


def signals(st, gap=GAP):
    sig = [(i, "CE") for i in edges(st["CE"], gap)] + [(i, "PE") for i in edges(st["PE"], gap)]
    return sorted(sig)


def finish(c, tr):
    """add what the account simulator needs to fastlab trades: clock strings, the session's expiry and open, and the
    held contract's bid for every second of the hold (for a take-over by the main family: the sale at that second)."""
    D = c.D
    kix = {int(k): j for j, k in enumerate(D["K"])}
    for t in tr:
        t["t_in"], t["t_out"] = FL.hm(t["i_in"]), FL.hm(t["i_out"])
        t["dte"], t["expiry"], t["t_open"] = c.dte, D["expiry"], D["t_open"]
        j, cc = kix[int(t["K"])], 0 if t["side"] == "CE" else 1
        t["bidpath"] = FL._ffill0(D["opt"][t["i_in"]:t["i_out"] + 1, j, cc, 0].astype(float)).astype(np.float32)
    return tr


def trade(c, st, gap=GAP, P=None, tag="", extra=None):
    """the session's trades for a state (fastlab.run: one position, champion picker and ladder unless P is given)."""
    sig = [(i, side, tag) for i, side in signals(st, gap)]
    tr = FL.run(c.D, sig, P=P, extra=extra)
    return finish(c, tr), len(sig)


def stats(by_day):
    """by_day {day: [trades]} -> the report line the brief asks for."""
    days = sorted(by_day)
    tr = [t for d in days for t in by_day[d]]
    dp = {d: lab.day_pct(by_day[d]) for d in days}
    act = [d for d in days if by_day[d]]
    r = np.array([t["ret"] for t in tr], float)
    best = max(dp.values()) if dp else 0.0
    return dict(trades=len(tr), days=len(act), winners=int((r > 0).sum()), win=float((r > 0).mean()) if len(r) else float("nan"),
                mean=float(r.mean()) if len(r) else float("nan"), sum_trades=float(r.sum()), day_sum=float(sum(dp.values())),
                wo_best=float(sum(dp.values()) - best), days_up=sum(v > 0 for v in dp.values()), days_down=sum(v < 0 for v in dp.values()),
                worst_day=float(min(dp.values())) if dp else 0.0, by_day={d: round(v, 1) for d, v in dp.items()})


def line(name, s):
    return (f"{name:<34s} trades {s['trades']:3d} on {s['days']:2d} days  win {100 * s['win'] if s['trades'] else 0:3.0f} %  mean {s['mean']:+6.2f}  "
            f"day-sum {s['day_sum']:+7.1f}  w/o best {s['wo_best']:+7.1f}  up/down {s['days_up']}/{s['days_down']}  worst {s['worst_day']:+6.1f}")


_BASE = {}


def to_sim(tr):
    """fastlab trades of one session (after finish) -> the account simulator's format; the same fields as lab.to_sim
    (which reloads the session for its expiry; this reads the expiry kept on the trade)."""
    return [{"t_in": t["t_open"] + int(t["i_in"]), "t_out": t["t_open"] + int(t["i_out"]), "entry": float(t["e"]), "exit": float(t["x"]),
             "key": f"NIFTY|OPT|{t['expiry']}|{int(t['K'])}|{t['side']}", "strike": float(t["K"]), "rr": t["side"], "ret_pct": float(t["ret"]),
             "reason": t["why"], "why": t.get("tag", ""), "time_in": t["t_in"], "time_out": t["t_out"], "weather_trig": {}}
            for t in tr]


def base():
    if "res" not in _BASE:
        _BASE["res"] = lab.account()
    return _BASE["res"]


def pooled(by_day, name="a17", first=False):
    """THE BRIEF'S TEST: the live account with the new book pooled BEHIND the five c20 books (first=True: in front),
    lab.account, first trigger wins, no take-over. Returns (summary, compare vs the live account, trades taken)."""
    extra = {d: {name: to_sim(tr)} for d, tr in by_day.items() if tr}
    mem = ([name] + lab.LIVE_POOL) if first else (lab.LIVE_POOL + [name])
    res = lab.account(members=mem, extra=extra)
    s = lab.summary(res)
    cmp_ = lab.compare(res, base(), show=False, n_perm=5000)
    return s, cmp_, s["owners"].get(name, 0)


def pooled_filler(by_day, name="a17"):
    """The book as a FILLER (tier 2, docs/65): it trades only while the five c20 books are silent, and a c20 trigger
    sells its trade (here at the held contract's bid one second later, from the tape) and takes the account.
    The engine's own offline twin (account_sim.simulate_day with price_at). Returns (summary, compare, taken, take-overs)."""
    from apex.conductor import account_sim as sim
    from apex.engine import rules as _rules
    B = lab.books_by_day()
    if "regs" not in _BASE:
        _BASE["regs"] = dict(_rules.register_rules())
    ms = lab._members(lab.LIVE_POOL + [{"book": name, "tier": 2}])
    order = {m["book"]: i for i, m in enumerate(ms)}
    res, n_over = {}, 0
    for day in sorted(B):
        books = {n: {"trades": v["trades"]} for n, v in B[day].items()}
        tr = by_day.get(day) or []
        paths = {}
        if tr:
            st = to_sim(tr)
            books[name] = {"trades": st}
            for t, s_ in zip(tr, st):
                paths[(s_["key"], int(s_["t_in"]))] = (int(s_["t_in"]), t["bidpath"], float(t["e"]))

        def price_at(h, when, paths=paths):
            p = paths.get((h.get("key"), int(h["t_in"])))
            if p is None:
                return None
            t0, path, e = p
            k = int(when - t0) + 1                       # the sale fills one second after the decision, at the bid
            if k < 0:
                return None
            seg = path[min(k, len(path) - 1):]
            seg = seg[np.isfinite(seg) & (seg > 0)]
            return float(seg[0]) if len(seg) else None
        res[day] = sim.simulate_day(day, books, ms, order, reg=_BASE["regs"], price_at=price_at)
        n_over += res[day]["counts"]["takeover"]
    s = lab.summary(res)
    cmp_ = lab.compare(res, base(), show=False, n_perm=5000)
    return s, cmp_, s["owners"].get(name, 0), n_over


def pline(s, c, took, label="pooled behind the live pool", over=None):
    return (f"   {label}: account {s['sum_pct']:+7.1f} (w/o best {s['sum_without_best_day']:+7.1f}), vs live {c['sum_diff']:+6.1f}, "
            f"better {c['better']} worse {c['worse']} same {c['same']}, p {c['p_signflip']:.2f}, took {took}"
            + (f", take-overs {over}" if over is not None else "") + "; "
            + " ".join(f"{d[5:]}{v:+.0f}" for d, v in c["by_day"].items() if abs(v) > 0.05))


def save(name, by_day):
    with open(os.path.join(C.HERE, f"trades_{name}.pkl"), "wb") as fh:
        pickle.dump(by_day, fh)
