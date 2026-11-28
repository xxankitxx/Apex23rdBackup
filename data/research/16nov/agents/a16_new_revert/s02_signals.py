"""s02: does a reversal SIGNAL have any edge at all, before any exit rule is chosen?

Every entry event of every idea / entry variant on the 8 normal fast days (10:00-14:30), taken whether or not a
position would have been open, scored three ways that do not depend on the idea's own exits:
  pts30    the smoothed forward's move in the trade's direction 30 minutes later (points)
  opt30    buy the picked contract at the ask one second later, sell at the bid 30 minutes later (%)
  ft       first touch within 40 minutes: -13 % (stop) or +20 % (target), else the bid at 40 minutes (%)
and compared with a BLIND buy: every 30th second 10:00-14:30, both sides, same picker, same three scores.
p = share of 5,000 day-matched random draws from the blind grid (same number of entries on each day) whose mean is at
least the idea's mean.

usage: py -3.13 -B s02_signals.py A|B|C|D|grid
"""
import os
import pickle
import random
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import revlib as R  # noqa: E402
import rev_ideas as I  # noqa: E402

V = I.variant
FB, VS, PD, EX = I.FailedBreak, I.VwapStall, I.variant(I.PrevDayReject, LEVELS=R.prior_levels), I.Exhaustion
VARIANTS = {
    "A": {
        "A0_base":      V(FB),
        "A1_mature45":  V(FB, MATURE=45 * 60),
        "A2_nmax5":     V(FB, NMAX=5 * 60),
        "A3_er25":      V(FB, ER_MAX=0.25),
        "A4_or_only":   V(FB, OR_ONLY=True),
        "A5_maxx60":    V(FB, MAXX=60.0),
    },
    "A2": {                                  # second batch (after the first: the day's extremes give too few events)
        "A6_win60":     V(FB, WIN=60 * 60, MATURE=15 * 60),
        "A7_win120":    V(FB, WIN=120 * 60, MATURE=20 * 60),
        "A8_win30":     V(FB, WIN=30 * 60, MATURE=10 * 60),
        "A9_win60_n5":  V(FB, WIN=60 * 60, MATURE=15 * 60, NMAX=5 * 60),
    },
    "A3": {                                  # third batch: the loosenings the OLD sessions support (s05 batch 2), one test here
        "A10_m10":        V(FB, MATURE=10 * 60),
        "A11_loose":      V(FB, MATURE=10 * 60, MAXX=60.0, NMAX=30 * 60),
        "A12_m10_er10":   V(FB, MATURE=10 * 60, ER_MAX=0.10),
        "A13_loose_er10": V(FB, MATURE=10 * 60, MAXX=60.0, NMAX=30 * 60, ER_MAX=0.10),
        "A14_base_er10":  V(FB, ER_MAX=0.10),
        "D6_er10":        V(EX, ER_MAX=0.10),
    },
    "B": {
        "B0_base":      V(VS),
        "B1_z20":       V(VS, Z=0.20),
        "B2_z45":       V(VS, Z=0.45),
        "B3_noER":      V(VS, ER_MAX=None),
        "B4_vwap":      V(VS, USE_VWAP=True),
        "B5_stall10":   V(VS, STALL=10 * 60),
        "B6_er15":      V(VS, ER_MAX=0.15),
    },
    "C": {
        "C0_base":      V(PD),
        "C1_rej8":      V(PD, REJ=8.0),
        "C2_wide":      V(PD, NEAR=10.0, BRK=10.0),
        "C3_er25":      V(PD, ER_MAX=0.25),
        "C4_hl_only":   V(PD, WHICH=("PDH", "PDL")),
    },
    "D": {
        "D0_base":      V(EX),
        "D1_v30":       V(EX, V=0.30),
        "D2_v40":       V(EX, V=0.40),
        "D3_vw5":       V(EX, VW=5, V=0.15),
        "D4_er25":      V(EX, ER_MAX=0.25),
        "D5_v30_er25":  V(EX, V=0.30, ER_MAX=0.25),
    },
}
N = 22501
H = (900, 1800, 2700)


def score(L, fs, i, side, k):
    j = L.col.get((int(k), side))
    a = i + 1
    e = float(L.ask[a, j])
    if not (e == e and e > 0):
        return None
    sg = 1.0 if side == "CE" else -1.0
    out = {"i": i, "side": side, "k": int(k), "e": e}
    for h in H:
        out[f"pts{h // 60}"] = sg * float(fs[a + h] - fs[i])
        out[f"opt{h // 60}"] = 100.0 * (float(L.bid[a + h, j]) / e - 1.0)
    seg = L.bid[a:a + 2401, j].astype(float)
    sl = np.flatnonzero(seg <= e * 0.87)
    tp = np.flatnonzero(seg >= e * 1.20)
    ks, kt = (sl[0] if len(sl) else 10 ** 9), (tp[0] if len(tp) else 10 ** 9)
    kk = min(ks, kt, 2400)
    x = float(L.bid[min(a + kk + 1, N - 1), j])
    out["ft"] = 100.0 * (x / e - 1.0)
    out["ft_why"] = "SL" if ks < kt and ks <= 2400 else ("TP" if kt < ks and kt <= 2400 else "TIME")
    out["mfe"] = 100.0 * (float(np.nanmax(seg)) / e - 1.0)
    out["mae"] = 100.0 * (float(np.nanmin(seg)) / e - 1.0)
    return out


def events(cls, D, L):
    s = V(cls, MAX_TRADES=10 ** 6, COOL=0)()
    ev = []
    for i in range(N - 2):
        L.i = i
        a = s.on_second(i, L, None)
        if a and a[0] == "BUY" and not D["black"][i]:
            ev.append((i, a[2], a[1], a[3]))
    return ev, s.log


def grid(D, L):
    s = I.RevBase()
    s._reset(L)
    out = []
    for i in range(I.RevBase.T0, I.RevBase.T1 + 1, 30):
        if D["black"][i]:
            continue
        for side in ("CE", "PE"):
            k = s._pick(i, L, side)
            if k is None:
                continue
            r = score(L, D["fs"], i, side, k)
            if r:
                out.append(r)
    return out


def main(which):
    days = R.days(normal_only=True)
    gp = os.path.join(R.HERE, "out_s02_grid.pkl")
    if which == "grid":
        G = {}
        for d in days:
            D, L = R.load(d)
            G[d] = grid(D, L)
            g = G[d]
            print(d, len(g), "blind buys: pts30 %+.1f opt30 %+.2f ft %+.2f" % tuple(np.mean([x[k] for x in g]) for k in ("pts30", "opt30", "ft")))
        pickle.dump(G, open(gp, "wb"))
        return
    G = pickle.load(open(gp, "rb"))
    vs = VARIANTS[which]
    E = {n: {} for n in vs}
    t0 = time.time()
    for d in days:
        D, L = R.load(d)
        for n, cls in vs.items():
            ev, log = events(cls, D, L)
            E[n][d] = [dict(r, why=w, day=d) for (i, side, k, w) in ev for r in [score(L, D["fs"], i, side, k)] if r]
        del D, L
    print(f"{which}: {len(vs)} variants x {len(days)} days in {time.time() - t0:.0f} s")
    pickle.dump(E, open(os.path.join(R.HERE, f"out_s02_{which}.pkl"), "wb"))
    rnd = random.Random(7)
    allg = [x for d in days for x in G[d]]
    print("blind grid: n %d  pts30 %+.2f  opt15 %+.2f opt30 %+.2f opt45 %+.2f  ft %+.2f (SL %d%% TP %d%%)" % (
        len(allg), np.mean([x["pts30"] for x in allg]), np.mean([x["opt15"] for x in allg]), np.mean([x["opt30"] for x in allg]),
        np.mean([x["opt45"] for x in allg]), np.mean([x["ft"] for x in allg]),
        100 * np.mean([x["ft_why"] == "SL" for x in allg]), 100 * np.mean([x["ft_why"] == "TP" for x in allg])))
    print(f"{'variant':14s} {'n':>3s} {'days':>4s} {'CE':>3s} | {'pts15':>6s} {'pts30':>6s} {'pts45':>6s} | {'opt15':>6s} {'opt30':>6s} {'opt45':>6s} | "
          f"{'ft':>6s} {'SL':>3s} {'TP':>3s} {'ft>0':>4s} | {'days+':>5s} {'p_opt30':>7s} {'p_ft':>6s} | ft by day")
    for n in vs:
        ev = [x for d in days for x in E[n][d]]
        if not ev:
            print(f"{n:14s}   0")
            continue
        cnt = {d: len(E[n][d]) for d in days}
        obs = {k: float(np.mean([x[k] for x in ev])) for k in ("opt30", "ft")}
        hits = {"opt30": 0, "ft": 0}
        for _ in range(5000):
            dr = [x for d in days if cnt[d] for x in rnd.sample(G[d], min(cnt[d], len(G[d])))]
            for k in hits:
                hits[k] += float(np.mean([x[k] for x in dr])) >= obs[k] - 1e-12
        byd = {d: sum(x["ft"] for x in E[n][d]) for d in days if E[n][d]}
        m = lambda k: float(np.mean([x[k] for x in ev]))  # noqa: E731
        print(f"{n:14s} {len(ev):3d} {len(byd):4d} {sum(x['side'] == 'CE' for x in ev):3d} | {m('pts15'):+6.1f} {m('pts30'):+6.1f} {m('pts45'):+6.1f} | "
              f"{m('opt15'):+6.2f} {m('opt30'):+6.2f} {m('opt45'):+6.2f} | {m('ft'):+6.2f} {sum(x['ft_why'] == 'SL' for x in ev):3d} "
              f"{sum(x['ft_why'] == 'TP' for x in ev):3d} {sum(x['ft'] > 0 for x in ev):4d} | {sum(v > 0 for v in byd.values()):2d}/{len(byd):<2d} "
              f"{hits['opt30'] / 5000:7.3f} {hits['ft'] / 5000:6.3f} | " + " ".join(f"{d[5:]}:{v:+.0f}({cnt[d]})" for d, v in byd.items()))


if __name__ == "__main__":
    main(sys.argv[1])
