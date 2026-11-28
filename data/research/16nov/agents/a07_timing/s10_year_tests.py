"""s10: INDEPENDENT tests on a year of per-second NORMAL-day trades of the real c20 classes
(data/research/hist1s/classes_run.parquet: c20_9x and c20_9y_st15 stepped per second on a model chain built from the
broker's 1-second futures, 14 Nov 2025 .. 16 Oct 2026; docs/58). Only days < 2026-10-19 are read, so none of the 13
discovery sessions and none of the sealed sessions. Normal days were not touched by the theta-unit defect (expiry
days were, and are not used here).

Written BEFORE looking: the questions that showed something on the 13 sessions, each asked once of the year:
  Q1  gap: trades WITH the opening gap vs AGAINST it; with the gap while it is not filled
  Q2  this side already lost today (>= 1 own losing trade on this side earlier in the day)
  Q3  right after a loss on the same side
  Q4  a day stop after 1 / 2 / 3 losing trades: what the later trades of the day made
  Q5  the first trade of the day vs later ones
  Q6  the clock: open30 / morning / midday / afternoon / last hour
  Q7  the session before expiry vs other normal days
"""
import datetime as dt
import numpy as np, pandas as pd
import pyarrow.parquet as pq
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 400)
CUT = "2026-10-19"
F = [("day", "<", CUT)]
T = pq.read_table(r"D:\ApexOptions\data\research\hist1s\classes_run.parquet", filters=F).to_pandas()
S = pq.read_table(r"D:\ApexOptions\data\research\14nov\work\h1\spot.parquet", filters=F).to_pandas()
assert T.day.max() < CUT and S.day.max() < CUT
T = T[T.src == "model chain"].copy()

# gap and the path of the day from 1-minute spot closes
S = S.drop_duplicates("ts").sort_values("ts"); S["hm"] = S.ts.str[11:16]
G, prev_close, sess = {}, None, []
for d, g in S.groupby("day", sort=True):
    g = g[(g.hm >= "09:15") & (g.hm <= "15:29")]
    if len(g) < 300:
        continue
    sess.append(d)
    t0 = pd.Timestamp(d + " 09:15:00")
    idx = ((pd.to_datetime(g.ts) - t0).dt.total_seconds() // 60).astype(int).to_numpy()
    c = np.full(375, np.nan); ok = (idx >= 0) & (idx < 375); c[idx[ok]] = g.c.to_numpy(float)[ok]
    c = pd.Series(c).ffill().bfill().to_numpy()
    if prev_close is not None:
        G[d] = {"pdc": prev_close, "gap": c[0] - prev_close, "c": c}
    prev_close = float(c[-1])
sset = set(sess)


def before_expiry(d):
    """True when the NEXT session is the weekly expiry (Tuesday from Sep 2025, Thursday before; moved back over holidays)."""
    x = dt.date.fromisoformat(d)
    wd = 3 if x < dt.date(2025, 9, 1) else 1
    e = x + dt.timedelta(days=(wd - x.weekday()) % 7)
    if e == x:
        e = x + dt.timedelta(days=7)
    while e.isoformat() not in sset and e > x:
        e -= dt.timedelta(days=1)
    nxt = x + dt.timedelta(days=1)
    while nxt.isoformat() not in sset and (nxt - x).days < 10:
        nxt += dt.timedelta(days=1)
    return e.isoformat() == nxt.isoformat() or e == x      # e == x: today is itself the (moved) expiry: not in this file


def tt(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    if len(a) < 3 or len(b) < 3:
        return float("nan")
    return (a.mean() - b.mean()) / np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))


def line(nm, a, b=None):
    s = f"   {nm:44s} n {len(a):4d} days {a.day.nunique():3d} win {100 * (a.ret > 0).mean():3.0f} % mean {a.ret.mean():+6.2f} sum {a.ret.sum():+8.1f}"
    if b is not None:
        s += f" | rest n {len(b):4d} win {100 * (b.ret > 0).mean():3.0f} % mean {b.ret.mean():+6.2f} | Welch t {tt(a.ret, b.ret):+.2f}"
    print(s)


for book in ("c20_9y_st15", "c20_9x"):
    X = T[(T.book == book) & T.day.isin(G)].sort_values(["day", "i_in"]).reset_index(drop=True)
    print(f"\n================ {book}: {len(X)} trades on {X.day.nunique()} normal days, {X.day.min()} .. {X.day.max()}; winners {100 * (X.ret > 0).mean():.0f} %, mean {X.ret.mean():+.2f} % ================")
    # the book's own day so far
    rows = []
    for d, g in X.groupby("day", sort=True):
        prev = []
        for r in g.itertuples():
            same = [p for p in prev if p[0] == r.side]
            last = prev[-1] if prev else None
            gap = G[d]["gap"]; c = G[d]["c"][: int(r.i_in // 60) + 1]; pdc = G[d]["pdc"]
            rows.append({"n": len(prev), "n_loss": sum(1 for p in prev if p[1] <= 0), "n_loss_same": sum(1 for p in same if p[1] <= 0),
                         "after_loss_same": bool(last and last[1] <= 0 and last[0] == r.side), "after_loss": bool(last and last[1] <= 0),
                         "with_gap": (gap > 0) == (r.side == "CE") if gap != 0 else None,
                         "filled": bool(c.min() <= pdc) if gap > 0 else bool(c.max() >= pdc), "gap": gap, "mins": r.i_in / 60.0,
                         "dbe": before_expiry(d)})
            prev.append((r.side, r.ret))
    X = pd.concat([X, pd.DataFrame(rows)], axis=1)
    X["with_unf"] = (X.with_gap == True) & (~X.filled)
    print("Q1 gap")
    line("with the gap", X[X.with_gap == True], X[X.with_gap == False])
    line("with the gap, not filled", X[X.with_unf], X[~X.with_unf])
    line("with the gap, |gap| >= 20", X[(X.with_gap == True) & (X.gap.abs() >= 20)], X[(X.with_gap == False) & (X.gap.abs() >= 20)])
    X["q"] = X.day.str[:4] + "Q" + ((X.day.str[5:7].astype(int) - 1) // 3 + 1).astype(str)
    q = X.groupby(["q", "with_gap"]).ret.agg(n="size", mean="mean").round(2).unstack()
    print("   by quarter (mean ret, against / with):"); print(q.to_string())
    print("Q2 / Q3 the side that already lost")
    line("this side already lost today (>=1)", X[X.n_loss_same >= 1], X[X.n_loss_same == 0])
    line("right after a loss, same side", X[X.after_loss_same], X[~X.after_loss_same])
    line("right after a loss (any side)", X[X.after_loss], X[~X.after_loss])
    print("Q4 day stops: the trades that a stop would have removed")
    for k in (1, 2, 3):
        line(f"after {k} losing trade(s)", X[X.n_loss >= k], X[X.n_loss < k])
    print("Q5 first vs later")
    line("first trade of the day", X[X.n == 0], X[X.n > 0])
    print("Q6 clock")
    X["bucket"] = np.where(X.mins < 30, "1 open30", np.where(X.mins < 165, "2 morning", np.where(X.mins < 255, "3 midday", np.where(X.mins < 315, "4 afternoon", "5 last hour"))))
    for b, g in X.groupby("bucket"):
        line(b, g, X[X.bucket != b])
    line("first 45 min", X[X.mins < 45], X[X.mins >= 45])
    print("Q7 the session before expiry")
    line("session before expiry", X[X.dbe], X[~X.dbe])
    dd = X.groupby("day").agg(dbe=("dbe", "first"), s=("ret", "sum"))
    print(f"   day sums: before expiry {int(dd.dbe.sum())} days mean {dd.s[dd.dbe].mean():+.2f} ({100 * (dd.s[dd.dbe] > 0).mean():.0f} % up) | other normal {int((~dd.dbe).sum())} days mean {dd.s[~dd.dbe].mean():+.2f} "
          f"({100 * (dd.s[~dd.dbe] > 0).mean():.0f} % up) | t {tt(dd.s[dd.dbe], dd.s[~dd.dbe]):+.2f}")
