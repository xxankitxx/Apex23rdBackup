"""3 Dec night (owner: "when already in a trade, if market conditions go against it, it does not tighten the trailing
stop ... and does not scream that this is a very bad trade; if conditions are in favour it does not scream that this
is a very good trade").

The leader's own trades on every taped day (fast bench). While a trade is held, seven readings of the market are
taken each second and signed to the trade's side. RULES AND LEVELS WRITTEN BEFORE ANY RESULT (round numbers, none tuned):
    heavyweight stocks, 5 minutes      at least 5 Nifty points            (hw300)
    Bank Nifty future, 5 minutes       at least 5 Nifty points            (bn300)
    breadth of the heavyweights, 5 min at least half of them by weight    (brd300)
    order book of the future, 60 s     bid/offer imbalance at least 0.3   (imb60)
    Nifty itself, 5 minutes            at least 10 points                 (mom300)
    side of the day's average price    at least 5 points                  (vwap_d)
    open interest, 15 minutes          put writing minus call writing at least 5 % of the OI near the money (oi15)
  score = readings with the trade minus readings against it (-7 .. +7), from 60 seconds after entry.
  AGAINST = score <= -4 (also -5).  IN FAVOUR = score >= +4 (also +5).
Decisions tested, each against the trade's own exit:
    out      sell at the first AGAINST second
    tight    from the first AGAINST second, a 3 % premium trail from the best bid since then (else the own exit)
    under    sell at the first AGAINST second only if the bid is under the entry
  and the SAME three at the first IN FAVOUR second: the check. If selling "in favour" helps as much as selling
  "against", the reading says nothing and any gain is just from leaving early.
A decision counts only if it beats the own exit in both halves AND its in-favour twin does not.
For the screen: what the option did from the first AGAINST / IN FAVOUR second to the trade's own exit.

    py -3.13 research/tapes3dec/intrade.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bench as B
from bench import FL, np
from concurrent.futures import ProcessPoolExecutor
LV = dict(hw300=5.0, bn300=5.0, brd300=0.5, imb60=0.3, mom300=10.0, vwap_d=5.0, oi15=0.05)


def score(X):
    s = np.zeros(FL.N)
    for k, a in LV.items():
        x = np.nan_to_num(X[k])
        s += np.where(x >= a, 1, np.where(x <= -a, -1, 0))
    return s


def one(day):
    r = B.feats(day)
    if r is None:
        return day, None
    D, X = r
    sc = score(X)
    out = []
    for t in FL.play(D, FL.live_day(D), "c20_9y"):
        j = int(np.flatnonzero(D["K"] == int(t["K"]))[0]); c = 0 if t["side"] == "CE" else 1
        bid = D["opt"][:, j, c, 0].astype(float)
        i0, i1, e = int(t["i_in"]), int(t["i_out"]), float(t["e"])
        d = 1 if t["side"] == "CE" else -1
        s = sc[i0:i1 + 1] * d
        rec = dict(day=day, ret=float(t["ret"]), dte0=bool(D["dte0"]), hold=i1 - i0)
        for name, hit in (("A4", s <= -4), ("A5", s <= -5), ("F4", s >= 4), ("F5", s >= 5)):
            hit = hit.copy(); hit[:60] = False
            k = np.flatnonzero(hit)
            if not len(k) or i0 + k[0] + 1 >= i1:
                continue
            a = i0 + int(k[0]) + 1                                   # the sale fills a second later
            ba = bid[a] if np.isfinite(bid[a]) else np.nan
            if not np.isfinite(ba):
                continue
            rec[name] = dict(at=a - i0, now=100 * (ba / e - 1), out=100 * (ba / e - 1))
            seg = bid[a:i1 + 1]; pk = np.fmax.accumulate(np.where(np.isfinite(seg), seg, -np.inf))
            cut = np.flatnonzero(np.isfinite(seg) & (seg <= pk * 0.97) & (np.arange(len(seg)) > 0))
            x = seg[min(cut[0] + 1, len(seg) - 1)] if len(cut) and cut[0] + 1 < len(seg) else np.nan
            rec[name]["tight"] = 100 * (x / e - 1) if np.isfinite(x) else float(t["ret"])
            rec[name]["under"] = rec[name]["out"] if ba < e else float(t["ret"])
            rec[name]["after"] = float(t["ret"]) - rec[name]["now"]     # what the option still did to its own exit, % of entry
        out.append(rec)
    return day, out


if __name__ == "__main__":
    days = FL.days(); h = (len(days) + 1) // 2; A, Bh = set(days[:h]), set(days[h:])
    with ProcessPoolExecutor(max_workers=max(1, min(8, (os.cpu_count() or 4) - 2))) as ex:
        R = {d: v for d, v in ex.map(one, days) if v is not None}
    T = [t for d in sorted(R) for t in R[d]]
    def tot(f):
        by = {}
        for t in T:
            by.setdefault(t["day"], []).append(f(t))
        dp = {d: 100 * (np.prod(1 + np.array(v) / 100) - 1) for d, v in by.items()}
        s = lambda S: sum(v for d, v in dp.items() if d in S)
        return s(set(days)), s(A), s(Bh), s(set(days)) - max(dp.values()), min(dp.values())
    L = [f"{len(R)} taped days, the leader's {len(T)} trades ({sum(t['ret'] <= 0 for t in T)} losing); own exit = today's behaviour", "",
         f"{'decision':34s} {'acted':>5s} {'losing':>6s} {'total':>8s} {'1st half':>9s} {'2nd half':>9s} {'no best day':>11s} {'worst day':>9s} {'helped':>6s} {'hurt':>5s}"]
    b = tot(lambda t: t["ret"])
    L.append(f"{'own exit (today)':34s} {'':5s} {sum(t['ret'] <= 0 for t in T):6d} {b[0]:+8.1f} {b[1]:+9.1f} {b[2]:+9.1f} {b[3]:+11.1f} {b[4]:+9.1f}")
    names = dict(A4="AGAINST (-4)", A5="AGAINST (-5)", F4="IN FAVOUR (+4)", F5="IN FAVOUR (+5)")
    for k in ("A4", "A5", "F4", "F5"):
        for mode, lab in (("out", "sell"), ("tight", "3 % trail from then"), ("under", "sell if under entry")):
            f = lambda t: t[k][mode] if k in t else t["ret"]
            x = tot(f); hit = [t for t in T if k in t and abs(t[k][mode] - t["ret"]) > 1e-9]
            L.append(f"{names[k] + ': ' + lab:34s} {len(hit):5d} {sum(f(t) <= 0 for t in T):6d} {x[0]:+8.1f} {x[1]:+9.1f} {x[2]:+9.1f} {x[3]:+11.1f} {x[4]:+9.1f} "
                     f"{sum(t[k][mode] > t['ret'] for t in hit):6d} {sum(t[k][mode] < t['ret'] for t in hit):5d}")
    L += ["", "FOR THE SCREEN: after the first such second, what the option still did up to the trade's own exit (% of the entry price)",
          f"{'reading':16s} {'trades':>6s} {'of them lost':>12s} {'at that second':>14s} {'still to come':>13s} {'fell further':>12s} {'1st half':>9s} {'2nd half':>9s} {'median s into trade':>19s}"]
    for k in ("A4", "A5", "F4", "F5"):
        S = [t for t in T if k in t]
        if not S:
            continue
        af = np.array([t[k]["after"] for t in S]); hA = np.array([t["day"] in A for t in S])
        L.append(f"{names[k]:16s} {len(S):6d} {100 * np.mean([t['ret'] <= 0 for t in S]):11.0f}% {np.mean([t[k]['now'] for t in S]):+13.1f}% {af.mean():+12.1f}% {100 * (af < 0).mean():11.0f}% "
                 f"{af[hA].mean() if hA.any() else 0:+8.1f}% {af[~hA].mean() if (~hA).any() else 0:+8.1f}% {np.median([t[k]['at'] for t in S]):19.0f}")
    N_ = [t for t in T if "A4" not in t and "F4" not in t]
    L.append(f"neither reading: {len(N_)} trades, {100 * np.mean([t['ret'] <= 0 for t in N_]):.0f} % lost, mean {np.mean([t['ret'] for t in N_]):+.1f} %;   "
             f"all trades: {100 * np.mean([t['ret'] <= 0 for t in T]):.0f} % lost, mean {np.mean([t['ret'] for t in T]):+.1f} %")
    txt = "\n".join(L); print(txt)
    open(os.path.join(B.OUT, "intrade.txt"), "w", encoding="utf-8").write(txt + "\n")
