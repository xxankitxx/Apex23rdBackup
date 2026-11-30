"""1 Dec: winners against losers on the replayed trades. Reads out/trades.pkl (build.py), writes out/an1.txt.

Three questions, each answered with its chance level beside it:
  A. which fact known AT ENTRY separates winners from losers (513 facts, so the best of 513 by luck is shown too)
  B. what the option did in the first seconds and minutes of winners and of losers
  C. what happened after the book sold: how far did the +20 % trades go on

    py -3.13 research/winners/an1.py"""
import os
import pickle
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
RNG = np.random.default_rng(20261201)


def slim():
    p = os.path.join(OUT, "src.pkl")
    if os.path.exists(p):
        return pickle.load(open(p, "rb")), pickle.load(open(os.path.join(OUT, "wide.pkl"), "rb"))
    rows = pickle.load(open(os.path.join(OUT, "trades.pkl"), "rb"))
    src = [r for r in rows if r["src"]]
    wide = [{k: v for k, v in r.items() if k != "g"} for r in rows]
    pickle.dump(src, open(p, "wb")); pickle.dump(wide, open(os.path.join(OUT, "wide.pkl"), "wb"))
    return src, wide


def auc(x, y):
    """chance that a random winner has a higher x than a random loser (0.5 = no separation)."""
    a, b = x[y], x[~y]
    if len(a) < 5 or len(b) < 5:
        return np.nan
    r = np.argsort(np.argsort(np.concatenate([a, b]), kind="stable"), kind="stable") + 1.0
    allv = np.concatenate([a, b])
    # average ranks for ties
    order = np.argsort(allv, kind="stable"); sv = allv[order]
    ranks = np.empty(len(allv)); i = 0
    while i < len(sv):
        j = i
        while j + 1 < len(sv) and sv[j + 1] == sv[i]:
            j += 1
        ranks[order[i:j + 1]] = 0.5 * (i + j) + 1.0
        i = j + 1
    return (ranks[:len(a)].sum() - len(a) * (len(a) + 1) / 2.0) / (len(a) * len(b))


def fact_table(T, label, P, n_perm=400, min_cov=0.85):
    y = np.array([t["ret"] > 0 for t in T])
    names = sorted({k for t in T for k in t["facts"]})
    X, keep = [], []
    for k in names:
        v = np.array([t["facts"].get(k, np.nan) for t in T], float)
        if k.startswith(("adv.",)) or "=" in k:
            v = np.where(np.isfinite(v), v, 0.0)
        if np.isfinite(v).mean() < min_cov or np.nanstd(v) == 0:
            continue
        v = np.where(np.isfinite(v), v, np.nanmedian(v))
        X.append(v); keep.append(k)
    X = np.array(X)
    a = np.array([auc(x, y) for x in X])
    # chance: shuffle the win/lose labels BY DAY BLOCK (a day's trades share their weather) and keep the best of all facts
    days = np.array([t["day"] for t in T]); ud = sorted(set(days))
    best = []
    for _ in range(n_perm):
        perm = RNG.permutation(len(T))
        yy = y[perm]
        aa = np.array([auc(x, yy) for x in X])
        best.append(np.nanmax(np.abs(aa - 0.5)))
    thr = float(np.quantile(best, 0.95))
    P(f"\n{label}: {len(T)} trades, {int(y.sum())} winners, {int((~y).sum())} losers; {len(keep)} facts tested")
    P(f"    the best of {len(keep)} facts by luck alone separates this well 1 time in 20: {0.5 + thr:.3f} (or {0.5 - thr:.3f})")
    o = np.argsort(-np.abs(a - 0.5))
    P("    fact                              separation   winners' middle   losers' middle   beyond luck?")
    for i in o[:14]:
        P(f"    {keep[i]:34s}  {a[i]:.3f}      {np.median(X[i][y]):>12.3f}   {np.median(X[i][~y]):>12.3f}   "
          f"{'YES' if abs(a[i] - 0.5) > thr else 'no'}")
    return {k: float(v) for k, v in zip(keep, a)}, thr


def pct(x):
    return f"{100.0 * np.mean(x):.0f} %"


def early(T, label, P):
    T = [t for t in T if t["follow"]]
    W = [t for t in T if t["ret"] > 0]; L = [t for t in T if t["ret"] <= 0]
    P(f"\n{label}: the option's bid after entry, {len(W)} winners and {len(L)} losers (the book's exit ignored)")
    P("    after      winners above entry   losers above entry   winners' middle gain   losers' middle gain")
    for m in (30, 60, 120, 180, 300, 600):
        gw = np.array([t["follow"][f"g{m}"] for t in W if t["follow"][f"g{m}"] is not None and t["hold_s"] >= m])
        gl = np.array([t["follow"][f"g{m}"] for t in L if t["follow"][f"g{m}"] is not None and t["hold_s"] >= m])
        if len(gw) < 5 or len(gl) < 5:
            continue
        P(f"    {m:4d} s     {pct(gw > 0):>8s} of {len(gw):3d}       {pct(gl > 0):>8s} of {len(gl):3d}      {np.median(gw):+8.1f} %          "
          f"{np.median(gl):+8.1f} %")
    # how deep winners dipped, how high losers went, while the book held them
    def held(t, fn):
        g = t["g"][:int(t["hold_s"]) + 1]
        g = g[np.isfinite(g)]
        return fn(g) if len(g) else np.nan
    dw = np.array([held(t, np.min) for t in W]); ul = np.array([held(t, np.max) for t in L])
    P(f"    winners' worst dip while held: middle {np.nanmedian(dw):+.1f} %; dipped below -3 %: {pct(dw < -3)}, below -5 %: "
      f"{pct(dw < -5)}, below -7 %: {pct(dw < -7)}")
    P(f"    losers' best point while held: middle {np.nanmedian(ul):+.1f} %; showed +3 %: {pct(ul >= 3)}, +5 %: {pct(ul >= 5)}, "
      f"+10 %: {pct(ul >= 10)}")


def after(T, label, P):
    T = [t for t in T if t["follow"] and t["follow"].get("after_exit_max") is not None]
    P(f"\n{label}: what the same option did AFTER the book's exit, to 15:20")
    for name, sel in (("sold at the +20 % target", [t for t in T if t["reason"] == "TARGET"]),
                      ("stopped out", [t for t in T if t["reason"] == "STOP"]),
                      ("sold on the clock", [t for t in T if t["reason"] == "TIME"]),
                      ("other exits", [t for t in T if t["reason"] not in ("TARGET", "STOP", "TIME")])):
        if len(sel) < 3:
            continue
        mx = np.array([t["follow"]["after_exit_max"] for t in sel]); mn = np.array([t["follow"]["after_exit_min"] for t in sel])
        at = np.array([t["follow"]["at_exit"] for t in sel]); end = np.array([t["follow"]["end_day"] for t in sel], float)
        P(f"    {name}: {len(sel)} trades; at exit {np.median(at):+.1f} %; later high (middle) {np.median(mx):+.1f} %, "
          f"later low (middle) {np.median(mn):+.1f} %, at 15:20 (middle) {np.nanmedian(end):+.1f} %")
        P(f"        later reached +30 %: {pct(mx >= 30)}, +40 %: {pct(mx >= 40)}, +60 %: {pct(mx >= 60)}, +100 %: {pct(mx >= 100)}; "
          f"later fell below entry: {pct(mn < 0)}, below -10 %: {pct(mn <= -10)}; ended the day above the exit: {pct(end > at)}")


def main():
    src, wide = slim()
    lines = []
    def P(s=""):
        print(s); lines.append(s)
    pb = [t for t in src if t["book"] == "apex_edge"]; orb = [t for t in src if t["book"] == "spot_orb45"]
    P(f"source-book trades: {len(src)} on {len(set(t['day'] for t in src))} days; pullback {len(pb)}, opening-range {len(orb)}; "
      f"all distinct entries of every book: {len(wide)}")
    for name, T in (("PULLBACK", pb), ("OPENING-RANGE", orb), ("BOTH", src)):
        r = np.array([t["ret"] for t in T])
        P(f"  {name}: won {int((r > 0).sum())}, lost {int((r <= 0).sum())}; winners' middle {np.median(r[r > 0]):+.1f} %, losers' middle "
          f"{np.median(r[r <= 0]):+.1f} %; exits: " + ", ".join(f"{k} {sum(t['reason'] == k for t in T)}" for k in sorted({t['reason'] for t in T})))
    P("\n=== A. FACTS KNOWN AT ENTRY ===")
    fact_table(pb, "PULLBACK book", P)
    fact_table(orb, "OPENING-RANGE book", P, min_cov=0.85)
    fact_table(src, "BOTH books", P)
    for ep in ("SPOT-PULLBACK", "ORB"):
        W = [t for t in wide if t["ep_type"] == ep]
        if len(W) > 150:
            fact_table(W, f"WIDER: every book's distinct '{ep}' entries (different exits, so read with care)", P, n_perm=60)
    P("\n=== B. THE FIRST SECONDS AND MINUTES ===")
    early(pb, "PULLBACK", P); early(orb, "OPENING-RANGE", P)
    P("\n=== C. AFTER THE BOOK SOLD ===")
    after(pb, "PULLBACK", P); after(orb, "OPENING-RANGE", P)
    open(os.path.join(OUT, "an1.txt"), "w", encoding="utf-8").write("\n".join(lines))


if __name__ == "__main__":
    main()
