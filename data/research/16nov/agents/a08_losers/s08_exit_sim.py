"""s08: exits that sell EARLIER than the engine did, replayed on the per-second bid of the contract each trade held
(paths.pkl from s07; 12 discovery sessions, 16 Nov has no path and stays as recorded).
A rule sees the bid from the entry second up to the second before the engine's own exit. If it fires at second k the
trade is sold at the bid of second k+1 (fastlab's convention); otherwise the engine's recorded result stands.
What is NOT modelled: the book's own next entry after an earlier exit (the freed time is tested at the account in s09).

    py -3.13 -B s08_exit_sim.py            per-trade tables for c20_9y and for the trades the live account took
"""
import os
import pickle
import sys

sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import numpy as np
import pandas as pd

pd.set_option("display.width", 280)
pd.set_option("display.max_columns", 60)
pd.set_option("display.max_rows", 400)
HERE = os.path.dirname(os.path.abspath(__file__))
PATHS = pickle.load(open(os.path.join(HERE, "paths.pkl"), "rb"))


# ---- the rules: f(bid[0..n-1], entry, expiry_day) -> index k at which the rule decides to sell, or None ----------
def hard_stop(X):
    def f(b, e, x):
        k = np.flatnonzero(b <= e * (1 - X))
        return int(k[0]) if len(k) else None
    return f


def be_lock(A, L=0.0):
    def f(b, e, x):
        pk = np.fmax.accumulate(np.where(np.isfinite(b), b, -np.inf))
        k = np.flatnonzero((pk >= e * (1 + A)) & (b <= e * (1 + L)))
        return int(k[0]) if len(k) else None
    return f


def stall(T, PK=0.08, BAND=0.04):
    def f(b, e, x):
        pk = np.fmax.accumulate(np.where(np.isfinite(b), b, -np.inf))
        i = np.arange(len(b))
        k = np.flatnonzero((i >= T) & (pk < e * (1 + PK)) & (np.abs(b / e - 1) < BAND))
        return int(k[0]) if len(k) else None
    return f


def underwater(T, PK=0.05):
    def f(b, e, x):
        pk = np.fmax.accumulate(np.where(np.isfinite(b), b, -np.inf))
        i = np.arange(len(b))
        k = np.flatnonzero((i >= T) & (pk < e * (1 + PK)) & (b < e))
        return int(k[0]) if len(k) else None
    return f


def early_fail(M, X):
    def f(b, e, x):
        k = np.flatnonzero((np.arange(len(b)) <= M) & (b <= e * (1 - X)))
        return int(k[0]) if len(k) else None
    return f


def no_progress(T, PK=0.03):
    def f(b, e, x):
        pk = np.fmax.accumulate(np.where(np.isfinite(b), b, -np.inf))
        k = np.flatnonzero((np.arange(len(b)) >= T) & (pk < e * (1 + PK)))
        return int(k[0]) if len(k) else None
    return f


RULES = {}
for X in (0.05, 0.08, 0.10, 0.12):
    RULES[f"hard stop -{X:.0%}"] = hard_stop(X)
for A, L in ((0.05, 0.0), (0.08, 0.0), (0.10, 0.0), (0.08, 0.02), (0.10, 0.03)):
    RULES[f"lock: +{A:.0%} seen -> sell at {L:+.0%}"] = be_lock(A, L)
for T in (180, 300, 600, 900, 1200):
    RULES[f"stall {T // 60} min (peak<8%, within 4%)"] = stall(T)
for T in (300, 600, 900):
    RULES[f"under water at {T // 60} min (peak<5%)"] = underwater(T)
for M, X in ((120, 0.08), (120, 0.10), (300, 0.10)):
    RULES[f"early fail: -{X:.0%} in first {M} s"] = early_fail(M, X)
for T in (120, 300):
    RULES[f"no +3% by {T // 60} min"] = no_progress(T)


def apply(rule, p):
    """(new ret %, seconds held, changed?) for one stored path under a rule."""
    n = p["n_held"]
    b = np.asarray(p["bid"][:max(n, 0)], dtype=float)      # seconds 0 .. n-1: before the engine's own exit second
    if len(b) < 2:
        return p["ret_pct"], n, False
    k = rule(b, p["entry"], p["expiry_day"])
    if k is None or k + 1 >= n:
        return p["ret_pct"], n, False
    fill = np.nan
    for q in range(k + 1, min(k + 31, len(p["bid"]))):       # the first live bid from the next second on
        if np.isfinite(p["bid"][q]):
            fill, kq = float(p["bid"][q]), q
            break
    if not np.isfinite(fill):
        return p["ret_pct"], n, False
    return 100.0 * (fill / p["entry"] - 1.0), kq, True


def table(keys, title):
    rows = []
    for name, rule in RULES.items():
        for lab_, sel in (("all", None), ("expiry", True), ("normal", False)):
            sl = sw = cl = cw = 0.0
            nl = nw = n = 0
            wk = 0
            byday = {}
            for k in keys:
                p = PATHS[k]
                if sel is not None and p["expiry_day"] != sel:
                    continue
                n += 1
                new, _, ch = apply(rule, p)
                if not ch:
                    continue
                d = new - p["ret_pct"]
                byday[k[1]] = byday.get(k[1], 0.0) + d
                if p["ret_pct"] <= 0:
                    nl += 1; sl += d
                else:
                    nw += 1; sw += d
                    wk += new <= 0
            rows.append({"rule": name, "days": lab_, "trades": n, "losers_cut": nl, "on_losers": round(sl, 1), "winners_cut": nw, "on_winners": round(sw, 1),
                         "winners_turned_loss": wk, "net": round(sl + sw, 1), "days_better": sum(v > 0.05 for v in byday.values()),
                         "days_worse": sum(v < -0.05 for v in byday.values())})
    T = pd.DataFrame(rows)
    print(f"\n==== {title} ====")
    for lab_ in ("all", "expiry", "normal"):
        print(f"-- {lab_} days --")
        print(T[T.days == lab_].drop(columns="days").to_string(index=False))
    return T


if __name__ == "__main__":
    # sanity: the stored path against the engine's own fills
    de, dx = [], []
    for k, p in PATHS.items():
        if k[0] != "c20_9y":
            continue
        n = p["n_held"]
        if n < len(p["bid"]) and np.isfinite(p["bid"][n]):
            dx.append(100 * (p["bid"][n] / p["exit"] - 1))
        if np.isfinite(p["ask"][0]):
            de.append(100 * (p["ask"][0] / p["entry"] - 1))
    print(f"sanity, c20_9y ({len(de)} trades): fastlab ask at the entry second vs engine entry: median {np.median(de):+.2f} %, "
          f"p10 {np.percentile(de, 10):+.2f}, p90 {np.percentile(de, 90):+.2f};  bid at the exit second vs engine exit: median {np.median(dx):+.2f} %, "
          f"p10 {np.percentile(dx, 10):+.2f}, p90 {np.percentile(dx, 90):+.2f}")
    # check: does the path reproduce st15 where the twin fired? (stall 15 min, normal days)
    ky = [k for k in PATHS if k[0] == "c20_9y"]
    print("c20_9y trades with a path:", len(ky), " expiry", sum(PATHS[k]["expiry_day"] for k in ky), " normal", sum(not PATHS[k]["expiry_day"] for k in ky))
    T1 = table(ky, "c20_9y's own trades (12 sessions)")
    T1.to_csv(os.path.join(HERE, "out_s08_c20_9y.csv"), index=False)
    # the trades the live account took
    base = lab.account()
    kc = []
    for day, r in base.items():
        for t in r["trades"]:
            k = (t["src"], day, t["key"], int(round(t["t_in"])))
            if k in PATHS:
                kc.append(k)
    print("\nlive account trades with a path:", len(kc), "of", sum(r["n"] for r in base.values()))
    T2 = table(kc, "the trades the LIVE ACCOUNT took (12 sessions)")
    T2.to_csv(os.path.join(HERE, "out_s08_account_trades.csv"), index=False)
