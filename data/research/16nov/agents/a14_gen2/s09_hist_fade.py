"""s09: an OUT-OF-SAMPLE look at the one scenario that survived s05-s07: the plain mean-reversion control (gen2
ctl_mr: an 8-point 30-second move of the Nifty future, then a 1-point turn; fade it; +8 / -8 futures points or 180 s)
taken only while the engine's RANGE MODE is on (daystate.py: a day leg of 100+ points with 61.8 % given back, off
again at a new session extreme).

Data: the broker's per-second Nifty-future bars in data/research/hist1s (read-only), sessions BEFORE 2026-10-19 only.
No discovery session and no sealed session is opened: the loader refuses every date from 2026-10-19 on.
What is scored: FUTURES points per trade with the book's own rules (one position at a time, 60-s cool-down, entry at
the next second's price, the signal's bracket on the future). No option is priced. Nothing here was tuned: every number
is the engine's frozen one (gen2.P: mr_disp 8, mr_rev 1, mr_rearm 3, mr_tp 8, mr_sl 8, mr_hold 180; WARM_S 600;
config.RANGE_MIN_LEG_PTS 100, RANGE_GIVEBACK 0.618).
Differences from the engine, stated: last traded price each second instead of the quote mid (bid-ask bounce can fake
the 1-point turn); range mode on the future instead of spot; the same 09:25-15:00 window every day.

usage: py -3.13 -B s09_hist_fade.py <first index> <last index> [smooth seconds] [step] [close|hl2]
       (sessions are cached per chunk in o_hist_*.parquet; the hl2 price in o_hist_hl2_*.parquet)"""
import glob
import os
import sys
import time

import numpy as np
import pandas as pd

H = r"D:\ApexOptions\data\research\hist1s"
OUT = r"D:\ApexOptions\data\research\16nov\agents\a14_gen2"
CUT = "2026-10-19"
SEALED = {"2026-10-22", "2026-10-23", "2026-10-28", "2026-10-30", "2026-11-02", "2026-11-05"}
DISP, REV, REARM, TP, SL, HOLD, WARM, COOL = 8.0, 1.0, 3.0, 8.0, 8.0, 180, 600, 60
LEG, GIVE = 100.0, 0.618
HOLE = 60      # seconds without a print that count as an outage. (The first version used the engine's 5 s; but that is a
               # rule about QUOTE updates, and a future that simply did not trade for 6 s is not a data gap: with 5 s the
               # replica kept re-warming and took half the engine's trades on the calibration day, s12)
T0, T_FIRST, T_LAST, T_FLAT = 9 * 3600 + 15 * 60, 9 * 3600 + 25 * 60, 15 * 3600, 15 * 3600 + 20 * 60


def files():
    out = []
    for f in sorted(glob.glob(os.path.join(H, "fut_*.parquet"))):
        day = os.path.basename(f)[:-8].split("_")[-1]
        if day >= CUT or day in SEALED:
            continue                                   # never a discovery or a sealed session
        out.append((day, f))
    # one file per day (the nearest contract comes first in the sort); keep the first
    seen, res = set(), []
    for day, f in out:
        if day not in seen:
            seen.add(day); res.append((day, f))
    return res


DISCOVERY_IN_HISTORY = {"2026-11-06"}     # a DISCOVERY session that also exists in the history: s12 uses it to calibrate


def run_day(day, f, smooth=0, proxy="close"):
    """smooth=k: the price is the trailing k-second mean of the forward-filled last prices (a stand-in for the quote
    mid, to take the bid-ask bounce out of the 1-point turn). 0 = the last traded price itself."""
    assert day not in SEALED and (day < CUT or day in DISCOVERY_IN_HISTORY)
    df = pd.read_parquet(f, columns=["datetime", "close", "high", "low"])
    hh = df["datetime"].str.slice(11, 13).astype(int).to_numpy()
    mm = df["datetime"].str.slice(14, 16).astype(int).to_numpy()
    ss = df["datetime"].str.slice(17, 19).astype(int).to_numpy()
    sod = hh * 3600 + mm * 60 + ss
    # proxy "hl2": the middle of each second's high and low. When both sides traded inside the second that is close to
    # the quote mid, with no lag (a stand-in for the engine's mid that a trailing mean cannot be)
    px = df["close"].to_numpy(float) if proxy == "close" else 0.5 * (df["high"].to_numpy(float) + df["low"].to_numpy(float))
    n = T_FLAT - T0 + 1
    p = np.full(n, np.nan); age = np.full(n, 1e9)
    ok = (sod >= T0) & (sod <= T_FLAT)
    p[sod[ok] - T0] = px[ok]
    # forward fill, remembering how old each value is
    last, lt = np.nan, -10 ** 9
    P = p.tolist(); A = [0] * n
    for i in range(n):
        v = P[i]
        if v == v:
            last, lt = v, i
        P[i] = last; A[i] = i - lt
    R = list(P)                                        # the raw last price: every FILL and the bracket use this
    if smooth and smooth > 1:
        arr = np.array(P, float)
        cs = np.nancumsum(np.where(np.isnan(arr), 0.0, arr))
        sm = arr.copy()
        sm[smooth - 1:] = (cs[smooth - 1:] - np.concatenate(([0.0], cs[:-smooth]))) / smooth
        sm[np.isnan(arr)] = np.nan
        first = int(np.argmax(~np.isnan(arr)))
        sm[first:first + smooth - 1] = arr[first:first + smooth - 1]
        P = sm.tolist()
    return core(day, P, A, HOLE, RP=R, F=R)


def core(day, P, A, HOLE, RP=None, F=None, delay=1):
    """The fade and the day state on one session. P = the price the SIGNAL reads each second from 09:15:00 (list, NaN
    before the first print), A = how many seconds old each value is. RP = the price the RANGE MODE is kept on (the
    engine uses Nifty spot); None = P. F = the price trades are FILLED and marked at; None = P.
    (The first smoothed runs filled at the smoothed price too. A trailing mean lags, so after a turn it 'bought' at a
    price the market had already left: +1.0 point a trade out of nothing with a 5-second mean. Fills are raw now.)"""
    if F is None:
        F = P
    # delay = seconds between the signal and the fill (1 = the next second, as the engine's replay; s23 raises it)
    n = len(P)
    trades = []
    hi = lo = None; t_hi = t_lo = 0; range_on = False
    clean = 0; m = None; pos = None; free_at = 0; pend = None
    marks = []                                         # 1-minute marks for the day efficiency
    path = 0.0
    for i in range(n):
        v = P[i]
        r = v if RP is None else RP[i]
        if r == r:                                     # day state (every second from the open, as daystate.add)
            new_ext = False
            if hi is None or r > hi:
                new_ext = hi is not None; hi, t_hi = r, i
            if lo is None or r < lo:
                new_ext = new_ext or lo is not None; lo, t_lo = r, i
            if new_ext and range_on:
                range_on = False
            leg = hi - lo
            give = ((hi - r) / leg if t_hi > t_lo else (r - lo) / leg) if leg > 0 else None
            if not range_on and leg >= LEG and give >= GIVE:
                range_on = True
        if v != v:
            continue
        if hi is None:
            continue
        if i % 60 == 0:
            if marks:
                path += abs(v - marks[-1])
            marks.append(v)
        if A[i] > HOLE:                                # a real outage (no print for HOLE s): windows and the episode
            if clean >= WARM:                          # are dropped; as gen2._reset the fits are kept, 300 s to refill
                clean = WARM - 300
            elif clean > 0 and A[i] == HOLE + 1:
                clean = 0
            m = None
            continue
        clean += 1
        # exit first (the bracket on the future from the entry price)
        fv = F[i]
        if pos is not None:
            mv = (fv - pos[1]) * pos[2]
            why = "TARGET" if mv >= TP else "STOP" if mv <= -SL else "HOLD" if i - pos[0] >= HOLD else "FLAT" if i + T0 >= T_FLAT else None
            if why:
                trades.append({"day": day, "i_in": pos[0], "i_out": i, "dir": pos[2], "pts": mv, "why": why, "rm": pos[3], "er_day": pos[4],
                               "give": pos[5], "pir": pos[6], "leg": pos[7]})
                pos = None; free_at = i + COOL
        if pend is not None and i >= pend[0]:          # the fill: `delay` seconds after the signal
            if pos is None and i >= free_at:
                pos = (i, fv) + pend[1:]
            pend = None
        if clean < WARM or i < 30:
            continue
        j = i - 30
        if A[j] > HOLE or P[j] != P[j]:
            continue
        disp = v - P[j]
        if m is None:
            if abs(disp) >= DISP:
                m = [1 if disp > 0 else -1, v, False]
            continue
        s = m[0]
        m[1] = max(m[1], v) if s > 0 else min(m[1], v)
        if abs(disp) < REARM:
            m = None
            continue
        if not m[2] and (m[1] - v) * s >= REV:
            m[2] = True
            if pos is None and i >= free_at and T_FIRST <= i + T0 <= T_LAST:
                er = (abs(marks[-1] - marks[0]) / path) if (len(marks) >= 16 and path > 0) else None
                pend = (i + delay, -s, range_on, er, give, None, leg)
    return trades


def main():
    a, b = int(sys.argv[1]), int(sys.argv[2])
    smooth = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    step = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    proxy = sys.argv[5] if len(sys.argv) > 5 else "close"
    fs = files()
    print(len(fs), "sessions before", CUT, "; this chunk", a, "to", b, flush=True)
    t0 = time.time()
    rows = []
    for day, f in fs[a:b:step]:
        rows += run_day(day, f, smooth, proxy)
    tag = ("" if not smooth else f"sm{smooth}_") + ("" if proxy == "close" else proxy + "_")
    pd.DataFrame(rows).to_parquet(os.path.join(OUT, f"o_hist_{tag}{a:03d}_{b:03d}.parquet"), index=False)
    print("trades", len(rows), "seconds", round(time.time() - t0, 1), "first", fs[a][0], "last", fs[min(b, len(fs)) - 1][0])


if __name__ == "__main__":
    main()
