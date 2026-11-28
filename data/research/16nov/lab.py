"""Test bench for the 16 Nov investigation. DISCOVERY sessions only: the six sealed sessions are refused everywhere.

    import sys; sys.path.insert(0, r"D:\\ApexOptions\\data\\research\\16nov"); import lab

    df  = lab.trades()                 # pandas: one row per closed trade of every book, photograph as w_<item> columns
    B   = lab.books_by_day()           # {day: {book: {"trades": [...], "family": ...}}}, each trade keeps "weather_trig"
    res = lab.account()                # the LIVE account as it is today: the five c20 books, first trigger wins
    res = lab.account(members=["c20_9y", "spot_dc12_t12"], admit=my_admit)   # any pool, any yes/no admission
    lab.summary(res)                   # sum of day %, days up, trades, winners, worst day, per-day list
    lab.compare(res_new, res_old)      # day-by-day difference with a sign-flip p-value
    lab.veto_test(mask, books=[...])   # what a yes/no veto removes from a book's own trades + a shuffle test
    lab.play("c20_9y")                 # fastlab: step a council Strategy module/class through discovery sessions
    lab.to_sim(day, fast_trades)       # fastlab trades -> the account simulator's format (to pool a NEW book)

The account simulator is the engine's own offline twin (apex/conductor/account_sim.py): one position at a time, all-in
on Rs 1,00,000 fresh every day, whole lots, the first eligible trigger takes the account, same-second ties go by the
order of `members`. A trade's result is the book's own recorded entry and exit.

admit(trig, m, t, taken, books) -> None to take the trade, or a short text to refuse it.
    trig   trigger time (epoch s)        m      {"book": name, ...}
    t      the candidate trade dict; t["weather_trig"] is the photograph AT THE TRIGGER (only what was known then)
    taken  the account's trades so far today (list of dicts with src, ret_pct, pnl_rs, t_in, t_out)
Never read t["ret_pct"], t["exit"], t["reason"], t["hold_s"], t["peak_pts"] or t["worst_pts"] inside admit: that is
the future. Use only t["weather_trig"], t["trigger_t"], t["key"], t["rr"], t["strike"], t["delta_in"], t["iv_in"].
"""
import math
import os
import pickle
import random
import statistics
import sys
import warnings

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_k, "1")

DISCOVERY = ["2026-10-19", "2026-10-21", "2026-10-26", "2026-10-27", "2026-10-29", "2026-11-03", "2026-11-04", "2026-11-06",
             "2026-11-09", "2026-11-11", "2026-11-12", "2026-11-13", "2026-11-16"]
SEALED = ["2026-10-22", "2026-10-23", "2026-10-28", "2026-10-30", "2026-11-02", "2026-11-05"]
EXPIRY = {"2026-10-19", "2026-10-27", "2026-11-03", "2026-11-09"}
LIVE_POOL = ["c20_9y", "c20_9s", "c20_9v", "c20_9x", "c20_9t"]
FUTURE_FIELDS = ("ret_pct", "exit", "reason", "hold_s", "peak_pts", "worst_pts", "pnl_rs", "pnl_pts", "t_out", "time_out")
_C = {}


def trades():
    """every closed trade of every book on the discovery sessions (pandas DataFrame)."""
    if "df" not in _C:
        import pandas as pd
        _C["df"] = pd.read_parquet(os.path.join(HERE, "disc", "trades.parquet"))
    return _C["df"].copy()


def books_by_day():
    if "bbd" not in _C:
        with open(os.path.join(HERE, "disc", "books_by_day.pkl"), "rb") as fh:
            _C["bbd"] = pickle.load(fh)
    return _C["bbd"]


def books_table():
    import pandas as pd
    return pd.read_csv(os.path.join(HERE, "disc", "books.csv"))


def _members(members):
    out = []
    for i, m in enumerate(members):
        if isinstance(m, str):
            m = {"book": m}
        out.append(dict({"rule": None, "standing": "low", "ret_per_trade": 0.0, "from": "2026-01-01"}, **m))
    return out


def account(members=None, admit=None, days=None, extra=None, reg=None, B=None):
    """{day: record} for an account with `members` (book names or member dicts, in priority order) and an optional
    admit(trig, m, t, taken, books). extra = {day: {book: [trades in simulator format]}} adds NEW books (lab.to_sim).
    A member's "rule" (a register id) is checked on the photograph exactly as the engine does; reg = {id: rule} adds
    candidate rules that are not in apex/rules/register.json yet (the engine's composite form: allow_all / block_any)."""
    from apex.conductor import account_sim as sim
    from apex.engine import rules as _rules
    B = books_by_day() if B is None else B
    regs = dict(_rules.register_rules())
    regs.update(reg or {})
    ms = _members(members or LIVE_POOL)
    order = {m["book"]: i for i, m in enumerate(ms)}
    out = {}
    for day in (days or sorted(B)):
        if day not in B:
            raise ValueError(f"{day} is not a discovery session")
        books = {n: {"trades": v["trades"]} for n, v in B[day].items()}
        for n, tr in ((extra or {}).get(day) or {}).items():
            books[n] = {"trades": tr}
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            out[day] = sim.simulate_day(day, books, ms, order, reg=regs, admit=admit)
    return out


def summary(res, show=False):
    d = sorted(res)
    p = [res[x]["ret_day_pct"] for x in d]
    tr = [t for x in d for t in res[x]["trades"]]
    s = {"days": len(d), "sum_pct": round(sum(p), 1), "mean_pct": round(statistics.mean(p), 2), "median_pct": round(statistics.median(p), 2),
         "days_up": sum(v > 0 for v in p), "days_down": sum(v < 0 for v in p), "worst_day": round(min(p), 1), "best_day": round(max(p), 1),
         "sum_without_best_day": round(sum(p) - max(p), 1), "trades": len(tr), "winners": sum(1 for t in tr if t["pnl_rs"] > 0),
         "losers": sum(1 for t in tr if t["pnl_rs"] < 0),
         "blocked": sum(res[x]["counts"]["rule_block"] for x in d), "occupied": sum(res[x]["counts"]["occupied"] for x in d),
         "by_day": {x: round(v, 1) for x, v in zip(d, p)},
         "owners": {}}
    for t in tr:
        s["owners"][t["src"]] = s["owners"].get(t["src"], 0) + 1
    s["win_rate"] = round(s["winners"] / max(s["trades"], 1), 3)
    s["expiry_sum"] = round(sum(v for x, v in zip(d, p) if x in EXPIRY), 1)
    s["normal_sum"] = round(sum(v for x, v in zip(d, p) if x not in EXPIRY), 1)
    if show:
        print(f"sum {s['sum_pct']:+.1f} %  (without best day {s['sum_without_best_day']:+.1f})  days up {s['days_up']}/{s['days']}  "
              f"worst {s['worst_day']:+.1f}  trades {s['trades']}  winners {s['winners']}  losers {s['losers']}  win rate {s['win_rate']:.0%}  "
              f"expiry {s['expiry_sum']:+.1f} normal {s['normal_sum']:+.1f}")
        print("  " + "  ".join(f"{x[5:]} {v:+.0f}" for x, v in s["by_day"].items()))
        print("  owners:", dict(sorted(s["owners"].items(), key=lambda kv: -kv[1])))
    return s


def compare(new, old, n_perm=20000, seed=7, show=True):
    """day-by-day difference new - old on the common days, with a two-sided sign-flip p-value of the mean difference."""
    d = sorted(set(new) & set(old))
    diff = [new[x]["ret_day_pct"] - old[x]["ret_day_pct"] for x in d]
    m = statistics.mean(diff)
    rnd = random.Random(seed)
    hits = sum(1 for _ in range(n_perm) if abs(statistics.mean(v if rnd.random() < 0.5 else -v for v in diff)) >= abs(m) - 1e-12)
    out = {"days": len(d), "mean_diff": round(m, 2), "sum_diff": round(sum(diff), 1), "better": sum(v > 1e-9 for v in diff),
           "worse": sum(v < -1e-9 for v in diff), "same": sum(abs(v) <= 1e-9 for v in diff), "p_signflip": round(hits / n_perm, 4),
           "by_day": {x: round(v, 1) for x, v in zip(d, diff)}}
    if show:
        print(f"new - old: sum {out['sum_diff']:+.1f}, mean {out['mean_diff']:+.2f} a day, better on {out['better']}, worse on {out['worse']}, "
              f"same on {out['same']}; sign-flip p {out['p_signflip']:.3f}")
        print("  " + "  ".join(f"{x[5:]} {v:+.0f}" for x, v in out["by_day"].items()))
    return out


def veto_test(mask_fn, books=None, n_perm=5000, seed=7, show=True):
    """What a yes/no veto does to the OWN trades of `books` (default: the live pool's first book, c20_9y).
    mask_fn(row) -> True to BLOCK the trade (row = a pandas row of lab.trades(); use only w_* and entry-time columns).
    Shuffle test: block the same NUMBER of trades at random within each day, 5,000 times; p = share of shuffles that
    remove at least as much loss (lower sum of ret_pct among the blocked)."""
    df = trades()
    df = df[df["book"].isin(books or ["c20_9y"])].copy()
    m = df.apply(mask_fn, axis=1).fillna(False).astype(bool)
    blk, keep = df[m], df[~m]
    rnd = random.Random(seed)
    obs = blk["ret_pct"].sum()
    by_day = {d: (g["ret_pct"].tolist(), int(m[g.index].sum())) for d, g in df.groupby("day")}
    hits = 0
    for _ in range(n_perm):
        s = 0.0
        for vals, k in by_day.values():
            if k:
                s += sum(rnd.sample(vals, k))
        hits += s <= obs + 1e-12
    out = {"books": books or ["c20_9y"], "trades": len(df), "blocked": len(blk), "blocked_losers": int((blk["ret_pct"] <= 0).sum()),
           "blocked_winners": int((blk["ret_pct"] > 0).sum()), "blocked_sum_ret": round(float(obs), 1),
           "blocked_mean_ret": round(float(blk["ret_pct"].mean()), 2) if len(blk) else None,
           "kept": len(keep), "kept_win_rate": round(float((keep["ret_pct"] > 0).mean()), 3) if len(keep) else None,
           "kept_mean_ret": round(float(keep["ret_pct"].mean()), 2) if len(keep) else None,
           "all_win_rate": round(float((df["ret_pct"] > 0).mean()), 3), "all_mean_ret": round(float(df["ret_pct"].mean()), 2),
           "days_with_a_block": int(blk["day"].nunique()), "p_shuffle": round(hits / n_perm, 4),
           "blocked_by_day": {d: [int(len(g)), round(float(g["ret_pct"].sum()), 1)] for d, g in blk.groupby("day")}}
    if show:
        print(f"veto on {out['books']}: blocks {out['blocked']} of {out['trades']} trades ({out['blocked_losers']} losers, "
              f"{out['blocked_winners']} winners, sum {out['blocked_sum_ret']:+.1f} %, on {out['days_with_a_block']} days); kept win rate "
              f"{out['kept_win_rate']} (all {out['all_win_rate']}), kept mean {out['kept_mean_ret']} (all {out['all_mean_ret']}); "
              f"shuffle p {out['p_shuffle']:.3f}")
    return out


def photo_admit(cond):
    """admit function from a condition on the photograph: cond(w, t, m) -> True to TAKE the trade. A missing item
    (KeyError / TypeError on None) refuses the trade, as the engine's register rules do."""
    def admit(trig, m, t, taken, books):
        w = t.get("weather_trig") or {}
        try:
            ok = cond(w, t, m)
        except (KeyError, TypeError):
            return "photograph item missing"
        return None if ok else "refused by the condition"
    return admit


# ── new entry ideas: a council Strategy class stepped through the recorded sessions by fastlab ───────────────────────
def fast_days():
    from apex import fastlab as FL
    return [d for d in FL.days() if d in DISCOVERY]


def play(council, days=None):
    """{day: [fastlab trades]} for a council module name (apex/engine/council/<name>.py) or a Strategy CLASS/instance
    factory, on discovery sessions only. Fills: the ask one second after the signal, the bid one second after the exit
    decision. Sealed sessions raise."""
    from apex import fastlab as FL
    out = {}
    for day in (days or fast_days()):
        if day in SEALED or day not in DISCOVERY:
            raise ValueError(f"{day} is sealed or not a discovery session")
        D = FL.load_day(day)
        if D is None:
            continue
        L = FL.live_day(D)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            if isinstance(council, str):
                out[day] = FL.play(D, L, council)
            else:
                out[day] = play_class(D, L, council)
    return out


def play_class(D, L, cls):
    """fastlab.play for a Strategy class that is NOT a module under apex/engine/council (an idea in a scratch file).
    The same loop as apex.fastlab.play: BUY fills at the next second's ask, SELL at the next second's bid, forced flat
    15:00 on expiry days and 15:20 otherwise, no buy in a data blackout, |delta| >= 0.5 at the signal."""
    import types

    import numpy as np
    from apex import fastlab as FL
    mod = types.ModuleType("apex.engine.council._lab_idea")
    mod.Strategy = cls
    sys.modules["apex.engine.council._lab_idea"] = mod
    try:
        with np.errstate(all="ignore"):
            return FL.play(D, L, "_lab_idea")
    finally:
        sys.modules.pop("apex.engine.council._lab_idea", None)


def day_pct(fast_trades):
    """all-in day result of a list of fastlab trades (compounded, no whole-lot effect)."""
    c = 1.0
    for t in fast_trades:
        c *= 1.0 + t["ret"] / 100.0
    return 100.0 * (c - 1.0)


def to_sim(day, fast_trades):
    """fastlab trades of one day -> the account simulator's trade format (no photograph: weather_trig is {})."""
    from datetime import datetime

    from apex import config, fastlab as FL
    y, m, d = (int(x) for x in day.split("-"))
    t_open = datetime(y, m, d, 9, 15, tzinfo=config.IST).timestamp()
    exp = str(FL.load_day(day)["expiry"])
    return [{"t_in": t_open + int(t["i_in"]), "t_out": t_open + int(t["i_out"]), "entry": float(t["e"]), "exit": float(t["x"]),
             "key": f"NIFTY|OPT|{exp}|{int(t['K'])}|{t['side']}", "strike": float(t["K"]), "rr": t["side"], "ret_pct": float(t["ret"]),
             "reason": t["why"], "why": t.get("tag", ""), "time_in": t["t_in"], "time_out": t["t_out"], "weather_trig": {}}
            for t in fast_trades]


if __name__ == "__main__":
    print("the live account as it is today, on the discovery sessions:")
    summary(account(), show=True)
