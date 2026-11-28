"""s01: map the live account's idle windows on each discovery day and tag every non-account trade with whether its
TRIGGER fell inside an idle window. Writes idle_trades.parquet (slim, no photograph) and idle_windows.json here.

    py -3.13 -B data/research/16nov/agents/a10_idle/s01_idle_map.py
"""
import json
import os
import sys
import time

sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OPEN_S, CLOSE_S, CLOSE_EXP = 9 * 3600 + 15 * 60, 15 * 3600 + 20 * 60, 15 * 3600


def sod(t):
    return (t + 19800) % 86400


def hhmm(s):
    s = int(s)
    return f"{s // 3600:02d}:{(s % 3600) // 60:02d}"


def main():
    t0 = time.time()
    res = lab.account()
    s = lab.summary(res, show=True)
    print("load+sim s", round(time.time() - t0, 1))
    df = lab.trades()
    print("rows", len(df), "books", df.book.nunique(), "families", sorted(df.family.unique()))
    win = {}
    print("\nIDLE MAP (session 09:15 to 15:20, 15:00 on expiry days; held = account trigger to its exit)")
    print(f"{'day':10} {'exp':3} {'n':>2} {'held min':>8} {'idle %':>6}  idle windows")
    tot_h = tot_s = 0.0
    for day in lab.DISCOVERY:
        end = CLOSE_EXP if day in lab.EXPIRY else CLOSE_S
        held = sorted((sod(t["trigger_t"]), sod(t["t_out"])) for t in res[day]["trades"])
        idle, cur = [], OPEN_S
        for a, b in held:
            if a > cur:
                idle.append((cur, a))
            cur = max(cur, b)
        if cur < end:
            idle.append((cur, end))
        hs = sum(min(b, end) - a for a, b in held if a < end)
        tot_h += hs
        tot_s += end - OPEN_S
        win[day] = {"held": held, "idle": idle, "end": end}
        print(f"{day} {'E' if day in lab.EXPIRY else '':3} {len(held):>2} {hs / 60:8.1f} {100 * (1 - hs / (end - OPEN_S)):6.1f}  "
              + " ".join(f"{hhmm(a)}-{hhmm(b)}" for a, b in idle if b - a >= 600))
    print(f"all days: held {tot_h / 60:.0f} min of {tot_s / 60:.0f} = idle {100 * (1 - tot_h / tot_s):.1f} %")

    # tag every non-account trade
    keep = ["day", "expiry_day", "book", "family", "sod_in", "win", "key", "strike", "rr", "entry", "exit", "t_in", "t_out", "trigger_t",
            "ret_pct", "pnl_rs", "reason", "why", "hold_s", "delta_in", "iv_in", "peak_pts", "worst_pts", "dte_in"]
    d = df[keep].copy()
    d = d[~d.family.isin(["account", "raw"])].copy()
    d["trig"] = d["trigger_t"].fillna(d["t_in"])
    d["sod_trig"] = d["trig"].map(sod)
    d["sod_out"] = d["t_out"].map(sod)

    def tag(r):
        h = win[r["day"]]["held"]
        st, en = r["sod_trig"], r["sod_out"]
        idle = not any(a <= st < b for a, b in h)
        # the account trades whose trigger falls while this trade would still be held (the "occupied" cost)
        miss = [(a, b) for a, b in h if st < a < en]
        return idle, len(miss)
    tg = d.apply(tag, axis=1, result_type="expand")
    d["idle"], d["n_overlap_c20"] = tg[0].astype(bool), tg[1].astype(int)
    d["hour"] = (d["sod_trig"] // 3600).astype(int)
    d.to_parquet(os.path.join(HERE, "idle_trades.parquet"), index=False)
    with open(os.path.join(HERE, "idle_windows.json"), "w") as fh:
        json.dump(win, fh)
    print("\nnon-account trades", len(d), "of which trigger in an idle window", int(d.idle.sum()), f"({100 * d.idle.mean():.1f} %)")
    print("idle-start trades that would still be held when a c20 account trade triggers:", int((d.idle & (d.n_overlap_c20 > 0)).sum()))

    live = set(lab.LIVE_POOL)
    x = d[d.idle & ~d.book.isin(live)]
    print("\nBY FAMILY, trades that START in an idle window (excluding the five live books)")
    g = x.groupby("family").agg(books=("book", "nunique"), n=("ret_pct", "size"), win=("win", "mean"), mean=("ret_pct", "mean"),
                                sum=("ret_pct", "sum"), days=("day", "nunique"), overlap=("n_overlap_c20", lambda v: (v > 0).mean()))
    # days on which the family's idle trades summed positive (mean over books that day)
    dd = x.groupby(["family", "day"]).ret_pct.mean().reset_index()
    g["days_pos"] = dd.groupby("family").ret_pct.apply(lambda v: int((v > 0).sum()))
    g["per_book_sum"] = g["sum"] / g["books"]
    print(g.round(3).sort_values("mean", ascending=False).to_string())

    y = d[~d.idle & ~d.book.isin(live)]
    print("\nfor contrast: trades that start while the account is HOLDING")
    g2 = y.groupby("family").agg(n=("ret_pct", "size"), win=("win", "mean"), mean=("ret_pct", "mean"), sum=("ret_pct", "sum"))
    print(g2.round(3).sort_values("mean", ascending=False).to_string())

    print("\nBY HOUR of trigger, idle-start trades of all non-live books")
    gh = x.groupby("hour").agg(n=("ret_pct", "size"), win=("win", "mean"), mean=("ret_pct", "mean"), median=("ret_pct", "median"),
                               days=("day", "nunique"))
    print(gh.round(3).to_string())
    print("\nBY DAY, idle-start trades of all non-live books (mean per trade)")
    gd = x.groupby("day").agg(n=("ret_pct", "size"), win=("win", "mean"), mean=("ret_pct", "mean"))
    print(gd.round(3).to_string())
    print("done s", round(time.time() - t0, 1))


if __name__ == "__main__":
    main()
