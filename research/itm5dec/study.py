"""5 Dec: the ITM / VWAP / AVWAP readings of feats.py against (1) the trades the system took on the recorded days,
(2) the moves it missed, (3) the same readings as entries of their own. Rules written here BEFORE any table.

1. LOSERS AGAINST WINNERS. Two sets: A = the account as it stands (4 books, same-side rule); B = every trade of the
   four books taken alone (more trades). Each reading is signed to the trade (WITH / AGAINST / neutral) at the trigger
   second. itm_score = readings WITH minus AGAINST among the six ITM readings.
   Rules:  X1 refuse if itm_vwap AGAINST            X2 refuse if itm_avwap AGAINST
           X3 refuse if itm_vwap and fut_vwap both AGAINST
           X4 take only if itm_vwap and fut_vwap both WITH
           X5 take only if itm_vwap, itm_avwap, fut_vwap all WITH ("the triple")
           X6 refuse if itm_score <= -2             X7 take only if itm_score >= +2
           X8 X4 and not on the wrong side of the supportive five-day AVWAP
   A rule counts only if the share of losing trades falls by 10 points or more AND the kept trades' sum is not lower
   than all trades' sum in BOTH halves of the days. "Sum" is the sum of trade returns, not the account's compounding.
2. MISSED MOVES. A move = a leg of the future of 60 points or more, legs cut where price turns back 25 points.
   (Found with hindsight: this part says what was missed, not what could be traded.) A leg is CAUGHT if account trades
   on its side were open over a third or more of its points, WRONG if a trade on the other side was open over a third
   of its time, else MISSED. For every leg: the first second from its start that the triple pointed its way, and how
   many of the leg's points were still to come then.
3. AS ENTRIES (fastlab: ask a second after, the leader's exits, one position, all-in, fresh capital each day). A signal
   is the first second a condition holds after 60 seconds of not holding. The mirror (other side, same seconds) is the check.
           E1 the triple                         E2 the triple and av5 the same way
           E3 the triple and the entry 0-40 points beside the supportive five-day AVWAP
           E4 itm_score >= +3                    E5 itm_avwap alone       E6 itm_vwap and fut_vwap
   A book counts only if it is up in both halves and ahead of its mirror in both.

    py -3.13 research/itm5dec/study.py <noise_brk fastlab pkl>"""
import os, pickle, sys
ROOT = r"D:\ApexOptions"
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "research", "winners")); sys.path.insert(0, os.path.join(ROOT, "research", "itm5dec"))
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from apex import fastlab as FL
import feats as FT
OUT = FT.OUT
ITM = FT.NAMES[:6]
LEG, TURN = 60.0, 25.0
_F = {}


def feat(day):
    if day not in _F:
        p = os.path.join(OUT, f"feat_{day}.npz")
        _F[day] = dict(np.load(p)) if os.path.exists(p) else None
    return _F[day]


def triple(z):
    a = z["itm_vwap"] + z["itm_avwap"] + z["fut_vwap"]
    return np.where(a == 3, 1.0, np.where(a == -3, -1.0, 0.0))


def score(z):
    return np.nansum(np.stack([z[k] for k in ITM]), 0)


def gap5(z, i, d):
    ref = z["lo5"][i] if d > 0 else z["hi5"][i]
    return (z["fm"][i] - ref) * d if np.isfinite(ref) else np.nan


def tag(T):
    rows = []
    for t in T:
        z = feat(t["day"])
        if z is None:
            continue
        i = int(t["i"]); d = 1.0 if t["side"] == "CE" else -1.0
        if not (0 <= i < FL.N):
            continue
        r = dict(t)
        for k in FT.NAMES:
            r[k] = float(z[k][i]) * d
        r["itm_score"] = float(score(z)[i]) * d
        r["gap5"] = gap5(z, i, d)
        rows.append(r)
    return pd.DataFrame(rows)


RULES = [("all trades", lambda x: x.ret == x.ret),
         ("X1 refuse if itm_vwap against", lambda x: ~(x.itm_vwap < 0)), ("X2 refuse if itm_avwap against", lambda x: ~(x.itm_avwap < 0)),
         ("X3 refuse if itm_vwap+fut_vwap against", lambda x: ~((x.itm_vwap < 0) & (x.fut_vwap < 0))),
         ("X4 only itm_vwap+fut_vwap with", lambda x: (x.itm_vwap > 0) & (x.fut_vwap > 0)),
         ("X5 only the triple with", lambda x: (x.itm_vwap > 0) & (x.itm_avwap > 0) & (x.fut_vwap > 0)),
         ("X6 refuse if itm_score <= -2", lambda x: ~(x.itm_score <= -2)), ("X7 only itm_score >= +2", lambda x: x.itm_score >= 2),
         ("X8 X4 and not wrong side of 5-day", lambda x: (x.itm_vwap > 0) & (x.fut_vwap > 0) & ~(x.gap5 < 0))]


def line(name, x, A):
    if not len(x):
        return f"{name:40s} {0:6d}"
    a, b = x[x.day.isin(A)], x[~x.day.isin(A)]
    lost = lambda q: 100 * (q.ret <= 0).mean() if len(q) else float("nan")
    return (f"{name:40s} {len(x):6d} {int((x.ret <= 0).sum()):6d} {lost(x):4.0f}% {x.ret.mean():+7.2f}% {x.ret.sum():+9.1f} "
            f"{a.ret.sum():+9.1f} {b.ret.sum():+9.1f} {lost(a):6.0f}% {lost(b):6.0f}%")


HEAD = f"{'':40s} {'trades':>6s} {'losing':>6s} {'lost':>5s} {'a trade':>8s} {'sum':>9s} {'1st half':>9s} {'2nd half':>9s} {'lost 1':>7s} {'lost 2':>7s}"


def part1(X, title, A):
    L = ["", title, HEAD]
    for k in FT.NAMES:
        for nm, f in (("WITH", lambda x: x[k] > 0), ("neutral", lambda x: x[k] == 0), ("AGAINST", lambda x: x[k] < 0)):
            L.append(line(f"{k:10s} {nm}", X[f(X)], A))
    for s in sorted(X.itm_score.dropna().unique()):
        L.append(line(f"itm_score {s:+.0f}", X[X.itm_score == s], A))
    L += ["", "rules (the trades KEPT)", HEAD]
    for nm, f in RULES:
        L.append(line(nm, X[f(X)], A))
    return L


def legs(fm):
    """zigzag legs of at least LEG points; a leg ends where price turns back TURN points. -> [(i0, i1, dir, points)]"""
    out = []
    ok = np.where(np.isfinite(fm))[0]
    if len(ok) < 100:
        return out
    i0 = ok[0]; hi = lo = i0; d = 0
    for i in ok:
        p = fm[i]
        if p > fm[hi]: hi = i
        if p < fm[lo]: lo = i
        if d >= 0 and fm[hi] - p >= TURN and hi != i0 or d == 0 and fm[hi] - p >= TURN:
            if d >= 0:
                if fm[hi] - fm[i0] >= LEG: out.append((int(i0), int(hi), 1, float(fm[hi] - fm[i0])))
                i0 = hi; lo = i; d = -1
        if d <= 0 and p - fm[lo] >= TURN:
            if fm[i0] - fm[lo] >= LEG: out.append((int(i0), int(lo), -1, float(fm[i0] - fm[lo])))
            i0 = lo; hi = i; d = 1
    end = ok[-1]
    if d >= 0 and fm[hi] - fm[i0] >= LEG: out.append((int(i0), int(hi), 1, float(fm[hi] - fm[i0])))
    if d <= 0 and fm[i0] - fm[lo] >= LEG: out.append((int(i0), int(lo), -1, float(fm[i0] - fm[lo])))
    return out


def part2(acct, days):
    rows = []
    for day in days:
        z = feat(day)
        if z is None:
            continue
        fm = z["fm"]; tr = triple(z)
        for i0, i1, d, pts in legs(fm):
            got, wrong_s = 0.0, 0
            for t in acct.get(day, []):
                a, b = max(i0, t["i"]), min(i1, t["i_out"])
                if b <= a:
                    continue
                if (1 if t["side"] == "CE" else -1) == d:
                    got += (fm[b] - fm[a]) * d
                else:
                    wrong_s += b - a
            kind = "caught" if got >= pts / 3 else "wrong" if wrong_s >= (i1 - i0) / 3 else "missed"
            w = np.where(tr[i0:i1 + 1] == d)[0]
            first = int(w[0]) if len(w) else None
            left = None if first is None else float((fm[i1] - fm[i0 + first]) * d)
            r = dict(day=day, i0=i0, i1=i1, dir=d, pts=pts, mins=(i1 - i0) / 60.0, kind=kind, got=got, first=first, left=left,
                     t0=f"{9 + (15 * 60 + i0) // 3600:02d}:{((15 * 60 + i0) % 3600) // 60:02d}")
            for k in FT.NAMES:
                r[k + "_0"] = float(z[k][i0]) * d
                j = np.where((fm[i0:i1 + 1] - fm[i0]) * d >= 15)[0]
                r[k + "_15"] = float(z[k][i0 + int(j[0])]) * d if len(j) else np.nan
            rows.append(r)
    return pd.DataFrame(rows)


def on(c):
    """first second c holds after 60 seconds of not holding"""
    c = np.nan_to_num(c.astype(float)) > 0
    prev = pd.Series(c.astype(float)).rolling(60, min_periods=1).max().shift(1).fillna(0).to_numpy() > 0
    return np.where(c & ~prev)[0]


def books(z):
    tr, sc = triple(z), score(z)
    out = {}
    for s, side in ((1.0, "CE"), (-1.0, "PE")):
        g = np.where(s > 0, z["fm"] - z["lo5"], z["hi5"] - z["fm"])
        C = {"E1 triple": tr == s, "E2 triple + av5": (tr == s) & (z["av5"] == s), "E3 triple + near 5-day": (tr == s) & (g >= 0) & (g <= 40),
             "E4 itm_score >= 3": sc * s >= 3, "E5 itm_avwap": z["itm_avwap"] == s, "E6 itm_vwap + fut_vwap": (z["itm_vwap"] == s) & (z["fut_vwap"] == s)}
        for k, c in C.items():
            out.setdefault(k, []).extend((int(i), side) for i in on(c))
    return out


def bench_day(day):
    z = feat(day); D = FL.load_day(day)
    if z is None or D is None:
        return day, None
    res = {}
    for k, sig in books(z).items():
        for nm, flip in ((k, False), (k + " MIRROR", True)):
            s = sorted((i, ("PE" if sd == "CE" else "CE") if flip else sd, nm) for i, sd in sig)
            res[nm] = [dict(day=day, ret=float(t["ret"]), side=t["side"], i=int(t["i_in"]), i_out=int(t["i_out"])) for t in FL.run(D, s)]
    L = FL.live_day(D)
    res["leader c20_9y"] = [dict(day=day, ret=float(t["ret"]), side=t["side"], i=int(t["i_in"]), i_out=int(t["i_out"])) for t in FL.play(D, L, "c20_9y")]
    return day, res


def day_pct(tr):
    c = 1.0
    for t in tr:
        c *= 1.0 + t["ret"] / 100.0
    return 100.0 * (c - 1.0)


def main():
    import system_report as SR
    from apex.engine import conductor as cond
    from concurrent.futures import ProcessPoolExecutor
    SR.LIVE_EXTRA = ("2026-11-30", "2026-12-01", "2026-12-02", "2026-12-03", "2026-12-04")
    cond.REGIME_NOISE_FROM = cond.SAME_SIDE_FROM = "2026-10-01"
    days = SR.load(pickle.load(open(sys.argv[1], "rb")))
    A_T, B_T, acct = [], [], {}
    for d, (_src, bk) in days.items():
        if feat(d) is None:
            continue
        t_open = float(FL.load_day(d)["t_open"])
        row = lambda t, src: dict(day=d, i=int(float(t["trigger_t"]) - t_open), i_out=int(float(t["t_out"]) - t_open), side=t["rr"],
                                  ret=100.0 * (float(t["exit"]) / float(t["entry"]) - 1.0), src=src)
        at = [row(t, t["src"]) for t in SR.account(d, bk, SR.FOUR)["trades"]]
        A_T += at; acct[d] = at
        for n in SR.FOUR:
            B_T += [row(t, n) for t in (bk.get(n) or {}).get("trades") or [] if t.get("trigger_t") and t.get("t_out") and t.get("entry")]
    XA, XB = tag(A_T), tag(B_T)
    dl = sorted(set(XA.day) | set(XB.day)); H = set(dl[:len(dl) // 2])
    L = [f"{len(dl)} recorded days with option facts, {dl[0]} to {dl[-1]}; first half = the first {len(H)} days. In-sample throughout."]
    L += part1(XA, f"1A. THE ACCOUNT'S TRADES ({len(XA)})", H)
    L += part1(XB, f"1B. EVERY TRADE OF THE FOUR BOOKS, EACH ALONE ({len(XB)})", H)
    for n in SR.FOUR:
        x = XB[XB.src == n]
        L += ["", f"   {n} alone", HEAD] + [line(nm, x[f(x)], H) for nm, f in RULES]
    XA.to_parquet(os.path.join(OUT, "tr_account.parquet")); XB.to_parquet(os.path.join(OUT, "tr_books.parquet"))
    G = part2(acct, dl)
    G.to_parquet(os.path.join(OUT, "legs.parquet"))
    L += ["", f"2. MOVES OF {LEG:.0f} POINTS OR MORE ({len(G)} legs on {G.day.nunique()} days, {G.pts.sum():.0f} points)"]
    for k in ("caught", "missed", "wrong"):
        g = G[G.kind == k]
        L.append(f"   {k:7s} {len(g):4d} legs  {g.pts.sum():7.0f} points  median {g.pts.median() if len(g) else 0:5.0f} points, {g.mins.median() if len(g) else 0:4.0f} min")
    for nm, g in (("all legs", G), ("missed legs", G[G.kind == "missed"])):
        s = g[g["first"].notna()]
        L.append(f"   {nm}: the triple pointed the leg's way at some second in {len(s)} of {len(g)}; first after a median {s['first'].median() / 60 if len(s) else 0:.1f} min, "
                 f"with a median {s['left'].median() if len(s) else 0:.0f} points of the leg still to come (of {s.pts.median() if len(s) else 0:.0f})")
        L.append(f"   {'reading':10s} {'with at start':>14s} {'against':>8s} {'with 15 pts in':>15s} {'against':>8s}")
        for k in FT.NAMES:
            L.append(f"   {k:10s} {100 * (g[k + '_0'] > 0).mean():13.0f}% {100 * (g[k + '_0'] < 0).mean():7.0f}% {100 * (g[k + '_15'] > 0).mean():14.0f}% {100 * (g[k + '_15'] < 0).mean():7.0f}%")
    with ProcessPoolExecutor(max_workers=5) as ex:
        R = {d: r for d, r in ex.map(bench_day, dl) if r is not None}
    pickle.dump(R, open(os.path.join(OUT, "bench.pkl"), "wb"))
    names = list(next(iter(R.values())))
    L += ["", "3. THE READINGS AS ENTRIES (sum of day %, each day from fresh capital)",
          f"   {'book':28s} {'trades':>6s} {'losing':>6s} {'lost':>5s} {'sum':>8s} {'1st half':>9s} {'2nd half':>9s} {'up days':>7s} {'down':>5s} {'best day':>8s}"]
    for n in names:
        tr = [t for d in R for t in R[d][n]]
        dp = {d: day_pct(R[d][n]) for d in R}
        if not tr:
            L.append(f"   {n:28s} {0:6d}"); continue
        L.append(f"   {n:28s} {len(tr):6d} {sum(t['ret'] <= 0 for t in tr):6d} {100 * np.mean([t['ret'] <= 0 for t in tr]):4.0f}% {sum(dp.values()):+8.1f} "
                 f"{sum(v for d, v in dp.items() if d in H):+9.1f} {sum(v for d, v in dp.items() if d not in H):+9.1f} {sum(v > 0 for v in dp.values()):7d} {sum(v < 0 for v in dp.values()):5d} {max(dp.values()):+8.1f}")
    open(os.path.join(OUT, "study.txt"), "w", encoding="utf-8").write("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
