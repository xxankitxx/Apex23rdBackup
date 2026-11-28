"""runlib: run idea classes over the cached discovery sessions with fastlab's own play loop, and score them.

    R = runlib.run([Cls, ...])                 {name: {day: [fastlab trades]}}   (lab.play_class on every cached day)
    runlib.table(R)                            trades, days, winners, sum, sum without the best day, by day type
    runlib.pooled(R[name], name)               the live account with the book appended BEHIND the live pool
"""
import os
import pickle
import statistics
import sys
import time
from datetime import datetime

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab  # noqa: E402
import slim  # noqa: E402
import tbase  # noqa: E402

EXPIRY_OF = {}
_BASE = {}


def run(classes, days=None, verbose=True):
    out = {}
    t0 = time.time()
    for day in (days or slim.days()):
        D, L = slim.load(day)
        EXPIRY_OF[day] = L.expiry
        tbase.Base.AUX = {day: {"vwap": D["vwap"]}}
        for cls in classes:
            name = getattr(cls, "NAME", cls.__name__)
            tr = lab.play_class(D, L, cls)
            for t in tr:
                t["dte0"] = bool(L.dte0)
                j = L.col[(int(t["K"]), t["side"])]
                t["bidpath"] = np.array(L.bid[t["i_in"]:t["i_out"] + 1, j], dtype=float)   # for the take-over price
            out.setdefault(name, {})[day] = tr
        del D, L
    tbase.Base.AUX = None
    if verbose:
        print(f"[{len(classes)} classes x {len(days or slim.days())} sessions in {time.time() - t0:.0f}s]", flush=True)
    return out


def day_pct(tr):
    c = 1.0
    for t in tr:
        c *= 1.0 + t["ret"] / 100.0
    return 100.0 * (c - 1.0)


def stats(by_day):
    """by_day = {day: [trades]} for one book -> the numbers the brief asks for."""
    days = sorted(by_day)
    tr = [t for d in days for t in by_day[d]]
    dp = {d: day_pct(by_day[d]) for d in days if by_day[d]}
    n = len(tr)
    best = max(dp.values()) if dp else 0.0
    exp = sum(v for d, v in dp.items() if d in lab.EXPIRY)
    return dict(n=n, days=len(dp), days_up=sum(v > 0 for v in dp.values()), wins=sum(t["ret"] > 0 for t in tr),
                mean=(statistics.mean(t["ret"] for t in tr) if n else float("nan")),
                tsum=sum(t["ret"] for t in tr), dsum=sum(dp.values()), dsum_xbest=sum(dp.values()) - (best if dp else 0.0),
                best_day=(max(dp, key=dp.get) if dp else None), worst=(min(dp.values()) if dp else 0.0),
                exp=exp, norm=sum(dp.values()) - exp, n_exp=sum(1 for t in tr if t["day"] in lab.EXPIRY), by_day=dp)


def line(name, s):
    return (f"{name:<14} trades {s['n']:3d} on {s['days']:2d} days ({s['days_up']} up)  winners {s['wins']:3d} "
            f"({100.0 * s['wins'] / max(s['n'], 1):3.0f} %)  mean {s['mean']:+6.2f}  trade-sum {s['tsum']:+7.1f}  "
            f"day-sum {s['dsum']:+7.1f}  w/o best {s['dsum_xbest']:+7.1f}  worst day {s['worst']:+6.1f}  "
            f"normal {s['norm']:+7.1f} expiry {s['exp']:+7.1f} ({s['n_exp']} tr)")


def table(R, show=True):
    out = {}
    for name, by_day in R.items():
        out[name] = stats(by_day)
        if show:
            print(line(name, out[name]), flush=True)
    return out


def to_sim(day, fast_trades, expiry=None):
    """the same record as lab.to_sim (checked equal in s01), without reloading the fastlab day for its expiry."""
    from apex import config
    y, m, d = (int(x) for x in day.split("-"))
    t_open = datetime(y, m, d, 9, 15, tzinfo=config.IST).timestamp()
    exp = expiry or EXPIRY_OF[day]
    return [{"t_in": t_open + int(t["i_in"]), "t_out": t_open + int(t["i_out"]), "entry": float(t["e"]), "exit": float(t["x"]),
             "key": f"NIFTY|OPT|{exp}|{int(t['K'])}|{t['side']}", "strike": float(t["K"]), "rr": t["side"], "ret_pct": float(t["ret"]),
             "reason": t["why"], "why": t.get("tag", ""), "time_in": t["t_in"], "time_out": t["t_out"], "weather_trig": {}}
            for t in fast_trades]


def base_account():
    if "res" not in _BASE:
        _BASE["res"] = lab.account()
    return _BASE["res"]


def pooled(by_day, name, front=False, show=True, members=None):
    """the live account with `name` appended behind the live pool (front=True: ahead of it). -> (summary, compare, res)"""
    extra = {d: {name: to_sim(d, tr)} for d, tr in by_day.items() if tr}
    pool = members or (([name] + lab.LIVE_POOL) if front else (lab.LIVE_POOL + [name]))
    res = lab.account(members=pool, extra=extra)
    s = lab.summary(res)
    c = lab.compare(res, base_account(), show=False)
    mine = [t for d in res for t in res[d]["trades"] if t["src"] == name]
    s["mine_n"] = len(mine)
    s["mine_wins"] = sum(1 for t in mine if t["pnl_rs"] > 0)
    s["mine_days"] = len({d for d in res for t in res[d]["trades"] if t["src"] == name})
    if show:
        print(f"  pooled {'AHEAD of' if front else 'behind'} the live pool: account {s['sum_pct']:+.1f} (live alone "
              f"{lab.summary(base_account())['sum_pct']:+.1f}), diff {c['sum_diff']:+.1f}, better {c['better']} worse {c['worse']} "
              f"same {c['same']}, p {c['p_signflip']:.3f}; w/o best day {s['sum_without_best_day']:+.1f}; took {s['mine_n']} of the "
              f"book's trades ({s['mine_wins']} winners) on {s['mine_days']} days; account trades {s['trades']} "
              f"({s['winners']} W / {s['losers']} L)", flush=True)
        print("    diff by day: " + "  ".join(f"{d[5:]} {v:+.0f}" for d, v in c["by_day"].items() if abs(v) > 0.05), flush=True)
    return s, c, res


def pooled_tier2(by_day, name, show=True, label="", same_side_keep=False):
    """the live account with `name` as a tier-2 FILLER (docs/65): it trades only while the live pool is silent, and a
    live-pool trigger sells its trade at once (here: at the held option's bid of that second) and takes the account.
    The engine's own offline twin with its price_at hook. -> (summary, compare, res)
    same_side_keep=True (an arbitration idea, NOT what the engine does today): no take-over when the live-pool trigger
    is on the SAME side (call / put) as the filler's open trade; the account keeps the trade it already has."""
    import warnings

    from apex import config
    from apex.conductor import account_sim as sim
    from apex.engine import rules as _rules
    B = lab.books_by_day()
    regs = dict(_rules.register_rules())
    ms = lab._members(lab.LIVE_POOL + [{"book": name, "tier": 2}])
    order = {m["book"]: i for i, m in enumerate(ms)}
    res = {}
    for day in sorted(B):
        books = {n: {"trades": v["trades"]} for n, v in B[day].items()}
        mine = by_day.get(day) or []
        y, m_, d_ = (int(x) for x in day.split("-"))
        t_open = datetime(y, m_, d_, 9, 15, tzinfo=config.IST).timestamp()
        if mine:
            books[name] = {"trades": to_sim(day, mine)}
        paths = {(round(t_open + int(t["i_in"])), int(t["K"]), t["side"]): t for t in mine}
        sides = {}                                   # trigger second -> the sides the live pool fires on
        if same_side_keep:
            for b in lab.LIVE_POOL:
                for t in (B[day].get(b) or {}).get("trades") or []:
                    trig = t.get("trigger_t") if t.get("trigger_t") is not None else t.get("t_in")
                    rr = t.get("rr") or str(t.get("key", "")).split("|")[-1]
                    if trig is not None:
                        sides.setdefault(float(trig), set()).add(rr)

        def price_at(h, when, paths=paths, t_open=t_open, sides=sides):
            t = paths.get((round(h["t_in"]), int(h["strike"]), h["rr"]))
            if t is None or "bidpath" not in t:
                return None
            if h["rr"] in sides.get(float(when), ()):
                return None
            k = int(when - t_open) - int(t["i_in"])
            if k < 0 or k >= len(t["bidpath"]):
                return None
            v = float(t["bidpath"][k])
            return v if v == v and v > 0 else None
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            res[day] = sim.simulate_day(day, books, ms, order, reg=regs, admit=None, price_at=price_at)
    s = lab.summary(res)
    c = lab.compare(res, base_account(), show=False)
    mine_t = [t for d in res for t in res[d]["trades"] if t["src"] == name]
    s["mine_n"] = len(mine_t)
    s["mine_wins"] = sum(1 for t in mine_t if t["pnl_rs"] > 0)
    s["mine_sum"] = sum(float(t["ret_pct"]) for t in mine_t)
    s["mine_days"] = len({d for d in res for t in res[d]["trades"] if t["src"] == name})
    s["takeovers"] = sum(res[d]["counts"]["takeover"] for d in res)
    if show:
        print(f"  {label}as a tier-2 filler with take-over: account {s['sum_pct']:+.1f} (live alone {lab.summary(base_account())['sum_pct']:+.1f}), "
              f"diff {c['sum_diff']:+.1f}, better {c['better']} worse {c['worse']} same {c['same']}, p {c['p_signflip']:.3f}; w/o best day "
              f"{s['sum_without_best_day']:+.1f}; took {s['mine_n']} of the book's trades ({s['mine_wins']} winners, sum {s['mine_sum']:+.1f}) "
              f"on {s['mine_days']} days, {s['takeovers']} take-overs; account trades {s['trades']} ({s['winners']} W / {s['losers']} L)", flush=True)
        print("    diff by day: " + "  ".join(f"{d[5:]} {v:+.0f}" for d, v in c["by_day"].items() if abs(v) > 0.05), flush=True)
    return s, c, res


def save(obj, name):
    with open(os.path.join(HERE, name), "wb") as fh:
        pickle.dump(obj, fh)


def load(name):
    with open(os.path.join(HERE, name), "rb") as fh:
        return pickle.load(fh)


def show_trades(by_day, limit=200):
    k = 0
    for d in sorted(by_day):
        for t in by_day[d]:
            print(f"    {d} {t['t_in']}-{t['t_out']} {t['side']} {int(t['K'])} {t['e']:.1f}->{t['x']:.1f} {t['ret']:+6.1f} % "
                  f"peak {t['peak']:+5.1f}  {t['why']:<10} | {t['tag']}")
            k += 1
            if k >= limit:
                return
