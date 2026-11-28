"""Helpers for agent a07_timing. Read-only on the lab data.

acct_table(res)   one row per trade the account TOOK, with the photograph of the copied trade (w_*) and the ACCOUNT's
                  own sequence state at that trigger (a_*), computed only from the account's earlier CLOSED trades.
seq_state(taken, t, trig)   the same state inside an admit function (so a rule and the table can never disagree).
"""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import pandas as pd

EXP = lab.EXPIRY


def side(t):
    return t.get("rr") or str(t.get("key") or "").rsplit("|", 1)[-1]


def sod(trig):
    """seconds since 09:15 IST of an epoch second (IST = UTC+5:30, no DST)."""
    s = (float(trig) + 19800.0) % 86400.0
    return s - (9 * 3600 + 15 * 60)


def seq_state(taken, t, trig):
    """The account's own day so far, at a trigger. Uses only closed trades (the account is flat when it is asked)."""
    sd = side(t)
    n = len(taken)
    wins = [x["pnl_rs"] > 0 for x in taken]
    n_loss = sum(1 for w in wins if not w)
    streak = 0                                  # +k = k wins in a row, -k = k losses in a row
    for w in reversed(wins):
        if streak == 0:
            streak = 1 if w else -1
        elif (streak > 0) == w:
            streak += 1 if w else -1
        else:
            break
    cap, peak = 1.0, 1.0
    dd = 0.0
    for x in taken:
        cap *= 1.0 + float(x["ret_pct"]) / 100.0
        peak = max(peak, cap)
        dd = min(dd, cap / peak - 1.0)
    cur_dd = cap / peak - 1.0
    last = taken[-1] if taken else None
    same = [x for x in taken if side(x) == sd]
    losses = [x for x in taken if x["pnl_rs"] <= 0]
    whip = (n >= 2 and taken[-1]["pnl_rs"] < 0 and taken[-2]["pnl_rs"] < 0 and side(taken[-1]) != side(taken[-2]))
    rsum = [float(x["ret_pct"]) for x in taken]
    csum, hi, s_ = 0.0, 0.0, 0.0
    for v in rsum:
        s_ += v
        hi = max(hi, s_)
    return {
        "a_whip": whip, "a_ret_sum": sum(rsum), "a_dd_sum": s_ - hi,
        "a_n": n, "a_n_loss": n_loss, "a_n_win": n - n_loss, "a_streak": streak,
        "a_ret_today": 100.0 * (cap - 1.0), "a_dd_max": 100.0 * dd, "a_dd_now": 100.0 * cur_dd,
        "a_last_won": (last["pnl_rs"] > 0) if last else None,
        "a_last_same_side": (side(last) == sd) if last else None,
        "a_last_ret": float(last["ret_pct"]) if last else None,
        "a_since_last_exit_s": (float(trig) - float(last["t_out"])) if last else None,
        "a_since_last_loss_s": (float(trig) - float(losses[-1]["t_out"])) if losses else None,
        "a_last_loss_same_side": (side(losses[-1]) == sd) if losses else None,
        "a_n_same_side": len(same), "a_n_loss_same_side": sum(1 for x in same if x["pnl_rs"] <= 0),
        "a_last_same_won": (same[-1]["pnl_rs"] > 0) if same else None,
        "a_sod": sod(trig), "a_mins_open": sod(trig) / 60.0,
    }


_IDX = {}


def photo_of(day, src, t_in, key):
    """the photograph of a taken trade: looked up in the copied book's own trades."""
    if day not in _IDX:
        B = lab.books_by_day()
        _IDX[day] = {(n, round(float(t["t_in"]), 3), t.get("key")): t for n, v in B[day].items() for t in v["trades"] if t.get("t_in") is not None}
    return (_IDX[day].get((src, round(float(t_in), 3), key)) or {}).get("weather_trig") or {}


def acct_table(res):
    rows = []
    for day in sorted(res):
        taken = res[day]["trades"]
        for i, t in enumerate(taken):
            st = seq_state(taken[:i], t, t["trigger_t"])
            w = photo_of(day, t["src"], t["t_in"], t.get("key"))
            r = {"day": day, "expiry": day in EXP, "i": i, "src": t["src"], "rr": side(t), "time_in": t.get("time_in"),
                 "ret": float(t["ret_pct"]), "pnl": float(t["pnl_rs"]), "win": t["pnl_rs"] > 0, "reason": t.get("reason")}
            r.update(st)
            r.update({"w_" + k: v for k, v in w.items() if not isinstance(v, (dict, list))})
            rows.append(r)
    return pd.DataFrame(rows)


def book_table(book, bbd=None):
    """one row per OWN trade of a book, with its photograph (w_*) and the book's own day so far (a_*), from its own
    earlier trades closed by the trigger."""
    B = bbd or lab.books_by_day()
    rows = []
    for day in sorted(B):
        tr = [t for t in (B[day].get(book) or {}).get("trades", []) if t.get("entry") is not None and t.get("exit") is not None and t.get("t_in") is not None]
        tr.sort(key=lambda t: t.get("trigger_t") if t.get("trigger_t") is not None else t["t_in"])
        for i, t in enumerate(tr):
            trig = t.get("trigger_t") if t.get("trigger_t") is not None else t["t_in"]
            prev = [x for x in tr[:i] if x.get("t_out") is not None and float(x["t_out"]) <= float(trig) and x.get("pnl_rs") is not None]
            st = seq_state(prev, t, trig)
            w = t.get("weather_trig") or {}
            r = {"day": day, "expiry": day in EXP, "i": i, "src": book, "rr": side(t), "time_in": t.get("time_in"),
                 "ret": float(t["ret_pct"]), "pnl": float(t.get("pnl_rs") or 0.0), "win": float(t["ret_pct"]) > 0, "reason": t.get("reason")}
            r.update(st)
            r.update({"w_" + k: v for k, v in w.items() if not isinstance(v, (dict, list))})
            rows.append(r)
    return pd.DataFrame(rows)


def x_of(w, st):
    """the one dict a condition reads: photograph items by plain name + the own-day state a_*; a missing item is None."""
    class X(dict):
        def __missing__(self, k):
            return None
    x = X(w)
    x.update(st)
    return x


def x_rows(tab):
    """the same dict for every row of acct_table / book_table (NaN -> None)."""
    out = []
    for r in tab.to_dict("records"):
        d = {}
        for k, v in r.items():
            if isinstance(v, float) and v != v:
                v = None
            d[k[2:] if k.startswith("w_") else k] = v
        out.append(x_of(d, {}))
    return out


def veto_admit(cond):
    """admit function for lab.account from a block-condition on x (True = refuse). The state a_* is the ACCOUNT's."""
    def admit(trig, m, t, taken, books):
        x = x_of(t.get("weather_trig") or {}, seq_state(taken, t, trig))
        return "a07 veto" if cond(x) else None
    return admit


def static_shuffle(tab, mask, n_perm=5000, seed=7):
    """lab.veto_test's shuffle on any trade table: the same NUMBER of trades blocked at random inside each day.
    p = share of shuffles whose blocked trades sum to as little or less than the observed blocked sum."""
    import random
    rnd = random.Random(seed)
    m = [bool(v) for v in mask]
    rets = tab["ret"].tolist(); days = tab["day"].tolist()
    obs = sum(r for r, b in zip(rets, m) if b)
    by = {}
    for r, d, b in zip(rets, days, m):
        e = by.setdefault(d, [[], 0]); e[0].append(r); e[1] += 1 if b else 0
    hits = 0
    for _ in range(n_perm):
        s = 0.0
        for vals, k in by.values():
            if k:
                s += sum(rnd.sample(vals, k))
        hits += s <= obs + 1e-12
    blk = [r for r, b in zip(rets, m) if b]
    return {"n": len(blk), "win": sum(1 for r in blk if r > 0), "lose": sum(1 for r in blk if r <= 0), "sum": round(sum(blk), 1),
            "mean": round(sum(blk) / len(blk), 2) if blk else None, "days": len({d for d, b in zip(days, m) if b}),
            "p": round(hits / n_perm, 4)}


def grp(df, by, ret="ret", min_n=1):
    """n, days, winners, losers, win rate, mean and sum of ret per group."""
    g = df.groupby(by, dropna=False).agg(n=(ret, "size"), days=("day", "nunique"), win=(ret, lambda s: int((s > 0).sum())),
                                         lose=(ret, lambda s: int((s <= 0).sum())), wr=(ret, lambda s: round(float((s > 0).mean()), 2)),
                                         mean=(ret, lambda s: round(float(s.mean()), 2)), med=(ret, lambda s: round(float(s.median()), 2)),
                                         sum=(ret, lambda s: round(float(s.sum()), 1)))
    return g[g.n >= min_n]


def show_cmp(name, new, old, verbose=False):
    s = lab.summary(new)
    c = lab.compare(new, old, show=False)
    print(f"{name:58s} sum {s['sum_pct']:+8.1f} (d {c['sum_diff']:+7.1f}) exBest {s['sum_without_best_day']:+7.1f} up {s['days_up']:2d}/13 worst {s['worst_day']:+6.1f} "
          f"tr {s['trades']:3d} W {s['winners']:2d} L {s['losers']:2d} blk {s['blocked']:3d} better {c['better']} worse {c['worse']} p {c['p_signflip']:.3f}")
    if verbose:
        print("      diff by day: " + "  ".join(f"{x[5:]} {v:+.0f}" for x, v in c["by_day"].items()))
    return s, c
