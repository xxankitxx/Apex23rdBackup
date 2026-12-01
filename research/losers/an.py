"""1 Dec (evening): losers, trades that fell more than 5 % after entry, and winners, side by side, for the three account books.

Reads out/trades.pkl (build.py). Writes out/report.txt. Three parts, the owner's three questions:
  1. WHY it fell: what Nifty did after the entry, and how much of the option's fall was Nifty and how much was not
  2. CHEAPER: bids placed under the entry price, and entries delayed until the option confirms
  3. AVOID: what was on record at the trigger (facts, advisor votes, the run-up into the entry)
Every rule is also shown on the first and the second half of the days, because a rule found on all days and only
working on one half is luck.

    py -3.13 research/losers/an.py"""
import os
import pickle
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "winners"))
from an1 import auc                                                       # noqa: E402

OUT = os.path.join(HERE, "out")
NAMES = {"c20_9y": "c20_9y (breakout)", "apex_edge": "pullback", "spot_orb45": "opening-range"}
RNG = np.random.default_rng(2)
LINES = []


def P(s=""):
    print(s); LINES.append(s)


def side(t):
    return 1.0 if t["rr"] == "CE" else -1.0


def held(t):
    """bid path while the book held the trade, as % of the entry price; None without quotes."""
    q = t["q"]
    if q is None:
        return None
    n = max(int(round(t["hold_s"])), 1)
    return 100.0 * (q["bid"][q["i0"]: q["i0"] + n + 1].astype(float) / t["entry"] - 1.0)


def enrich(T):
    for t in T:
        g = held(t)
        t["win"] = t["ret"] > 0
        if g is None or not np.isfinite(g).any():
            w = t.get("worst_pts")
            t["dip"] = 100.0 * float(w) / t["entry"] if w is not None else np.nan
            continue
        q, i0, s = t["q"], t["q"]["i0"], side(t)
        k = int(np.nanargmin(g))
        t["dip"], t["dip_s"] = float(np.nanmin(g)), k
        t["peak_before_dip"] = float(np.nanmax(g[:k + 1]))
        f = q["fwd"].astype(float)
        t["nifty_at_dip"] = s * (f[i0 + k] - f[i0])
        t["nifty_60"] = s * (f[min(i0 + 60, len(f) - 1)] - f[i0])
        t["nifty_300"] = s * (f[min(i0 + 300, len(f) - 1)] - f[i0])
        t["nifty_exit"] = s * (f[min(i0 + len(g) - 1, len(f) - 1)] - f[i0])
        for L in (30, 60, 300):
            a = max(i0 - L, 0)
            t[f"opt_run{L}"] = 100.0 * (q["ask"][i0] / q["ask"][a] - 1.0) if q["ask"][a] > 0 else np.nan
            t[f"nifty_run{L}"] = s * (f[i0] - f[a])
        t["spread_pct"] = 100.0 * (q["ask"][i0] - q["bid"][i0]) / t["entry"]
        # the option's fall at its worst point, split: Nifty's move through the option's delta, and the rest
        dl = abs(float(t.get("delta_in") or 0.5))
        fall = t["dip"] / 100.0 * t["entry"]                              # premium points, negative
        t["fall_pts"], t["fall_nifty"] = fall, dl * t["nifty_at_dip"]
        t["fall_rest"] = fall - t["fall_nifty"]
    return T


def med(x):
    x = [v for v in x if v is not None and np.isfinite(v)]
    return float(np.median(x)) if x else float("nan")


def halves(T):
    days = sorted({t["day"] for t in T}); h = len(days) // 2
    a = set(days[:h])
    return [t for t in T if t["day"] in a], [t for t in T if t["day"] not in a]


# ── 1. why it fell ──────────────────────────────────────────────────────────────────────────────────────────────────────
def part1(B):
    P("=" * 110); P("1. WHY IT FELL"); P("=" * 110)
    for b, T in B.items():
        W = [t for t in T if t["win"]]; L = [t for t in T if not t["win"]]
        D5 = [t for t in T if np.isfinite(t.get("dip", np.nan)) and t["dip"] <= -5.0]
        P(f"\n{NAMES[b]}: {len(T)} trades on {len(set(t['day'] for t in T))} days; winners {len(W)}, losers {len(L)}; fell more than 5 % "
          f"after entry at some point: {len(D5)} (of those {sum(t['win'] for t in D5)} still won, {sum(not t['win'] for t in D5)} lost)")
        P(f"  winners that never fell 5 %: {sum(1 for t in W if t.get('dip', 0) > -5)}; losers that never fell 5 %: {sum(1 for t in L if t.get('dip', 0) > -5)}")
        Q = [t for t in T if "nifty_60" in t]
        P("  what NIFTY did after the entry, in the trade's direction (points; middle value):")
        P("      group                     trades   after 60 s   after 5 min   at the option's worst point   at exit")
        for name, G in (("winners", [t for t in Q if t["win"]]), ("losers", [t for t in Q if not t["win"]]),
                        ("fell > 5 %, then won", [t for t in Q if t["dip"] <= -5 and t["win"]]),
                        ("fell > 5 %, then lost", [t for t in Q if t["dip"] <= -5 and not t["win"]])):
            if len(G) >= 3:
                P(f"      {name:24s} {len(G):5d}    {med([t['nifty_60'] for t in G]):+7.1f}     {med([t['nifty_300'] for t in G]):+7.1f}"
                  f"          {med([t['nifty_at_dip'] for t in G]):+7.1f}              {med([t['nifty_exit'] for t in G]):+7.1f}")
        LQ = [t for t in Q if not t["win"]]
        if LQ:
            against = [t for t in LQ if t["nifty_exit"] <= -10]; flat = [t for t in LQ if abs(t["nifty_exit"]) < 10]
            withm = [t for t in LQ if t["nifty_exit"] >= 10]
            P(f"  the {len(LQ)} losers by what Nifty had done by the exit: moved 10+ points AGAINST the trade {len(against)}; "
              f"within 10 points either way {len(flat)}; moved 10+ points WITH the trade and the option still lost {len(withm)}")
            sh = [t["fall_nifty"] / t["fall_pts"] for t in LQ if t["fall_pts"] < -0.5]
            P(f"  at the option's worst point, share of the fall that Nifty's move explains (through the option's delta): middle "
              f"{100 * med(sh):.0f} %; the rest is the spread, time decay and the option's own pricing (IV)")
            P(f"  losers' fall, middle: {med([t['fall_pts'] for t in LQ]):+.1f} premium points = Nifty {med([t['fall_nifty'] for t in LQ]):+.1f} "
              f"+ the rest {med([t['fall_rest'] for t in LQ]):+.1f}; spread paid at entry (middle) {med([t['spread_pct'] for t in LQ]):.2f} % of premium")
            fast = sum(1 for t in LQ if t["dip_s"] <= 120); never = sum(1 for t in LQ if t["peak_before_dip"] < 2.0)
            P(f"  of the losers: the worst point came inside 2 minutes for {fast}; {never} were never 2 % in profit before it; "
              f"{sum(1 for t in LQ if t['peak_before_dip'] >= 10)} had been +10 % or more first (given back)")
            P(f"  how fast the losers went wrong: middle {med([t['dip_s'] for t in LQ]) / 60:.1f} min to the worst point; winners' worst dip, "
              f"middle {med([t['dip'] for t in Q if t['win']]):+.1f} % at {med([t['dip_s'] for t in Q if t['win']]) / 60:.1f} min")
        # the entry itself: was the option already run up when it was bought
        P("  the run-up INTO the entry (middle; option = change of its ask, Nifty = points in the trade's direction):")
        P("      group     option last 30 s   option last 60 s   option last 5 min   Nifty last 60 s   Nifty last 5 min")
        for name, G in (("winners", [t for t in Q if t["win"]]), ("losers", [t for t in Q if not t["win"]])):
            P(f"      {name:8s}    {med([t['opt_run30'] for t in G]):+6.1f} %          {med([t['opt_run60'] for t in G]):+6.1f} %          "
              f"{med([t['opt_run300'] for t in G]):+6.1f} %          {med([t['nifty_run60'] for t in G]):+6.1f}           {med([t['nifty_run300'] for t in G]):+6.1f}")


# ── 2. cheaper ──────────────────────────────────────────────────────────────────────────────────────────────────────────
def limit_try(t, x, wait):
    """a bid x % under the entry price, left for `wait` seconds from the entry second. -> (filled, ret % or None).
    The exit is the book's own exit (same second, same price). Not filled, or the book was already out: no trade."""
    q = t["q"]; i0 = q["i0"]; n = int(round(t["hold_s"]))
    L = t["entry"] * (1.0 - x / 100.0)
    w = min(wait, n - 1)
    if w < 1:
        return False, None
    hit = np.nonzero(q["ask"][i0 + 1: i0 + w + 1] <= L)[0]
    if not len(hit):
        return False, None
    return True, 100.0 * (t["exit"] / L - 1.0)


def confirm_try(t, n_s, level):
    """wait n_s seconds; buy at the ask then, only if the option's bid is at or above `level` % over the entry price."""
    q = t["q"]; i0 = q["i0"]; n = int(round(t["hold_s"]))
    if n_s >= n - 1:
        return False, None
    if 100.0 * (q["bid"][i0 + n_s] / t["entry"] - 1.0) < level:
        return False, None
    px = float(q["ask"][i0 + n_s])
    return True, 100.0 * (t["exit"] / px - 1.0)


def tally(T, fn):
    took = [(t, fn(t)) for t in T]
    r = [x[1][1] for x in took if x[1][0]]
    w = sum(1 for t, x in took if x[0] and t["win"]); l = sum(1 for t, x in took if x[0] and not t["win"])
    return r, w, l


def part2(B):
    P(""); P("=" * 110); P("2. BUYING CHEAPER"); P("=" * 110)
    P("A bid under the entry price fills only if the option comes down to it. 'kept' = trades still taken. The exit is the")
    P("book's own. Sum = the trades' % results added (not compounded). First / second = the two halves of the days.")
    for b, T0 in B.items():
        T = [t for t in T0 if t["q"] is not None]
        W = sum(t["win"] for t in T); L = len(T) - W
        base = sum(t["ret"] for t in T); h1, h2 = halves(T)
        P(f"\n{NAMES[b]}: as it is: {len(T)} trades, {W} winners, {L} losers, sum {base:+.1f} (first half {sum(t['ret'] for t in h1):+.1f}, "
          f"second {sum(t['ret'] for t in h2):+.1f})")
        P("    rule                                         winners kept   losers kept   sum        change    first half   second half")
        rules = []
        for x in (1.0, 2.0, 3.0, 5.0):
            for wait in (30, 120, 600):
                rules.append((f"bid {x:.0f} % lower, wait {wait:3d} s, else no trade", lambda t, x=x, wait=wait: limit_try(t, x, wait)))
        for n_s, lv in ((30, 0.0), (60, 0.0), (120, 0.0), (60, 2.0), (120, 2.0), (120, -2.0)):
            rules.append((f"buy {n_s:3d} s later only if the option is {lv:+.0f} % or better", lambda t, n_s=n_s, lv=lv: confirm_try(t, n_s, lv)))
        for name, fn in rules:
            r, w, l = tally(T, fn)
            a = sum(tally(h1, fn)[0]) - sum(t["ret"] for t in h1); c = sum(tally(h2, fn)[0]) - sum(t["ret"] for t in h2)
            P(f"    {name:46s} {w:3d} of {W:3d}    {l:3d} of {L:3d}   {sum(r):+8.1f}  {sum(r) - base:+8.1f}    {a:+8.1f}     {c:+8.1f}"
              + ("   <- better in both halves" if a > 0 and c > 0 else ""))
        # how far under the entry price the option traded soon after, winners against losers
        P("    how far under the entry price the option's ask went in the first 2 minutes (middle): winners "
          f"{med([100 * (np.min(t['q']['ask'][t['q']['i0'] + 1: t['q']['i0'] + 121]) / t['entry'] - 1) for t in T if t['win']]):+.1f} %, losers "
          f"{med([100 * (np.min(t['q']['ask'][t['q']['i0'] + 1: t['q']['i0'] + 121]) / t['entry'] - 1) for t in T if not t['win']]):+.1f} %")
        sl = [t.get("fill_slip") for t in T if t.get("fill_slip") is not None]
        if sl:
            P(f"    the fill against the price at the trigger (premium points, + = paid more): middle {med(sl):+.2f}; winners "
              f"{med([t['fill_slip'] for t in T if t['win'] and t.get('fill_slip') is not None]):+.2f}, losers "
              f"{med([t['fill_slip'] for t in T if not t['win'] and t.get('fill_slip') is not None]):+.2f}")


# ── 3. avoid ────────────────────────────────────────────────────────────────────────────────────────────────────────────
def fact_matrix(T, min_cov=0.85):
    names = sorted({k for t in T for k in t["facts"]})
    drop = ("pbx", "origin", "ext_px", "fut_ltp", "fut_mid", "px", "res", "sup", "entry", "premium", "or_hi", "or_lo", "stop", "hi", "lo")
    X, keep = [], []
    for k in names:
        if k.split(".")[-1] in drop or "wall_" in k or k.startswith(("c.", "r.")):
            continue
        v = np.array([t["facts"].get(k, np.nan) for t in T], float)
        if k.startswith("adv.") or "=" in k:
            v = np.where(np.isfinite(v), v, 0.0)
        if np.isfinite(v).mean() < min_cov or np.nanstd(v) == 0:
            continue
        X.append(np.where(np.isfinite(v), v, np.nanmedian(v))); keep.append(k)
    for k in ("opt_run30", "opt_run60", "opt_run300", "nifty_run30", "nifty_run60", "nifty_run300", "spread_pct"):
        v = np.array([t.get(k, np.nan) for t in T], float)
        if np.isfinite(v).mean() >= min_cov:
            X.append(np.where(np.isfinite(v), v, np.nanmedian(v))); keep.append("run." + k)
    return np.array(X), keep


def part3(B):
    P(""); P("=" * 110); P("3. AVOIDING A TRADE THE MARKET WAS ALREADY AGAINST"); P("=" * 110)
    P("separation: 0.50 = the fact says nothing; above = higher in winners; below = higher in losers.")
    for b, T in B.items():
        y = np.array([t["win"] for t in T])
        X, keep = fact_matrix(T)
        a = np.array([auc(x, y) for x in X])
        best = []
        for _ in range(300):
            yy = y[RNG.permutation(len(y))]
            best.append(np.nanmax(np.abs(np.array([auc(x, yy) for x in X]) - 0.5)))
        thr = float(np.quantile(best, 0.95))
        h1, h2 = halves(T)
        i1 = np.array([t in h1 for t in T]) if False else np.array([t["day"] in {u["day"] for u in h1} for t in T])
        P(f"\n{NAMES[b]}: {len(T)} trades, {int(y.sum())} winners, {int((~y).sum())} losers; {len(keep)} facts at the trigger. "
          f"Luck alone gives a best fact of {0.5 + thr:.3f} one time in 20.")
        P("    fact                               all days   first half   second half   winners' middle   losers' middle   verdict")
        for i in np.argsort(-np.abs(a - 0.5))[:12]:
            a1 = auc(X[i][i1], y[i1]); a2 = auc(X[i][~i1], y[~i1])
            same = np.isfinite(a1) and np.isfinite(a2) and (a1 - 0.5) * (a2 - 0.5) > 0 and min(abs(a1 - 0.5), abs(a2 - 0.5)) >= 0.08
            v = "beyond luck and in both halves" if abs(a[i] - 0.5) > thr and same else ("both halves agree, but within luck" if same else "one half only")
            P(f"    {keep[i]:34s} {a[i]:.3f}      {a1:.3f}        {a2:.3f}      {np.median(X[i][y]):>12.3f}     {np.median(X[i][~y]):>12.3f}   {v}")
        # the advisors' own votes at the trigger
        advs = sorted({k for t in T for k in t["advisors"]})
        if advs:
            P("    the advisors' votes at the trigger (a 'no' vote did not stop the trade; this is what followed):")
            P("        advisor      said NO on   of those won / lost   mean result   | said yes on   won / lost   mean result")
            for k in advs:
                no = [t for t in T if (t["advisors"].get(k) or {}).get("veto")]; yes = [t for t in T if t not in no]
                if len(no) >= 5 and len(yes) >= 5:
                    P(f"        {k:11s} {len(no):5d}        {sum(t['win'] for t in no):3d} / {sum(not t['win'] for t in no):3d}        "
                      f"{np.mean([t['ret'] for t in no]):+6.2f} %     | {len(yes):5d}       {sum(t['win'] for t in yes):3d} / {sum(not t['win'] for t in yes):3d}     "
                      f"{np.mean([t['ret'] for t in yes]):+6.2f} %")
            nv = np.array([sum(1 for v in t["advisors"].values() if (v or {}).get("veto")) for t in T])
            for lo, hi in ((0, 2), (3, 4), (5, 20)):
                m = (nv >= lo) & (nv <= hi)
                if m.sum() >= 5:
                    P(f"        {lo}-{hi} advisors said no: {int(m.sum())} trades, won {int(y[m].sum())}, lost {int((~y[m]).sum())}, "
                      f"mean {np.mean([t['ret'] for t, k in zip(T, m) if k]):+.2f} %")
        # by expiry day, by side, by hour
        for name, key in (("expiry day", lambda t: "expiry" if t["expiry_day"] else "other"), ("side", lambda t: t["rr"]),
                          ("hour", lambda t: t["time_in"][:2] + "h")):
            parts = {}
            for t in T:
                parts.setdefault(key(t), []).append(t)
            P(f"    by {name}: " + "; ".join(f"{k}: {sum(t['win'] for t in v)} won, {sum(not t['win'] for t in v)} lost, mean "
                                             f"{np.mean([t['ret'] for t in v]):+.1f} %" for k, v in sorted(parts.items())))


def main():
    rows = pickle.load(open(os.path.join(OUT, "trades.pkl"), "rb"))
    enrich(rows)
    B = {b: [t for t in rows if t["book"] == b] for b in NAMES}
    P(f"{len(rows)} trades of the three books on {len(set(t['day'] for t in rows))} days "
      f"({min(t['day'] for t in rows)} to {max(t['day'] for t in rows)}); replay to 27 Nov, live record after")
    part1(B); part2(B); part3(B)
    open(os.path.join(OUT, "report.txt"), "w", encoding="utf-8").write("\n".join(LINES))


if __name__ == "__main__":
    main()
