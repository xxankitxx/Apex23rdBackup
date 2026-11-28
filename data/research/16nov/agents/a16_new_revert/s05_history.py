"""s05: the same four event detectors on OLDER sessions (a check of the mechanism, not a proposal test).

Data: the broker's 1-second Nifty future, data/research/hist1s/fut_*.parquet, sessions 14 Nov 2024 to 16 Oct 2026 only.
Nothing on or after 19 Oct 2026 is opened, so the recorded window and its six sealed sessions are not touched.
Normal days only (weekly expiry = Thursday to Aug 2025, Tuesday from Sep 2025, moved back to the last session).

What is the same as in the lab: the classes' own state machines (rev_ideas), entries 10:00-14:30.
What is a model: the price is the future smoothed 5 s and read every 5th second; the day's sigma is 1.27 x the mean
intraday range of the last 20 sessions / 1.6 (no option chain here); previous-day levels are the future's own; the
option is Black-76 at that constant volatility, strike = the first with |delta| >= 0.52, half-spread 0.11 %.
Scores per event: points in the trade's direction after 15 / 30 / 45 min, and the model option's first touch
(-13 % / +20 % / 40 min). The blind baseline is a buy every 5 minutes, both sides.

usage: py -3.13 -B s05_history.py run     (resumable: stops after ~150 s, run again until it says done)
       py -3.13 -B s05_history.py report
"""
import datetime as dt
import math
import os
import pickle
import re
import sys
import time
import types

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import revlib as R  # noqa: E402
import rev_ideas as I  # noqa: E402
from apex import fastlab as FL  # noqa: E402

HIST = r"D:\ApexOptions\data\research\hist1s"
LAST = "2026-10-16"
N = 22501
HALF = 0.0011
V = I.variant
BATCH = sys.argv[2] if len(sys.argv) > 2 else "1"
OUT = os.path.join(R.HERE, "out_s05_hist.pkl" if BATCH == "1" else f"out_s05_hist{BATCH}.pkl")
BATCHES = {
    "1": {
        "A0_day_extreme": V(I.FailedBreak, TAU=1.0),
        "A8_win30":       V(I.FailedBreak, TAU=1.0, WIN=30 * 60, MATURE=10 * 60),
        "B_stall":        V(I.VwapStall, TAU=1.0, ER_MAX=None),
        "C_prevday":      V(I.PrevDayReject, TAU=1.0),
        "D_exhaust":      V(I.Exhaustion, TAU=1.0),
    },
    "2": {                               # which loosening of the failed break keeps its edge (chosen on OLD sessions only)
        "A_m10":          V(I.FailedBreak, TAU=1.0, MATURE=10 * 60),
        "A_m45":          V(I.FailedBreak, TAU=1.0, MATURE=45 * 60),
        "A_n30":          V(I.FailedBreak, TAU=1.0, NMAX=30 * 60),
        "A_x60":          V(I.FailedBreak, TAU=1.0, MAXX=60.0),
        "A_loose":        V(I.FailedBreak, TAU=1.0, MATURE=10 * 60, MAXX=60.0, NMAX=30 * 60),
        "A_or_only":      V(I.FailedBreak, TAU=1.0, OR_ONLY=True),
    },
}
IDEAS = BATCHES[BATCH]


def files():
    out = {}
    for fn in sorted(os.listdir(HIST)):
        m = re.match(r"fut_(\d{4}-\d{2}-\d{2})_x_0_(\d{4}-\d{2}-\d{2})\.parquet$", fn)
        if m and m.group(2) <= LAST and (m.group(2) not in out or m.group(1) < out[m.group(2)][0]):
            out[m.group(2)] = (m.group(1), fn)
    return dict(sorted(out.items()))


def weekly_expiry(days):
    ds = [dt.date.fromisoformat(d) for d in days]
    sset = set(ds)
    out = {}
    for d in ds:
        wd = 3 if d < dt.date(2025, 9, 1) else 1
        e = d + dt.timedelta(days=(wd - d.weekday()) % 7)
        if e <= ds[-1]:
            while e not in sset and e > d:
                e -= dt.timedelta(days=1)
        out[d.isoformat()] = e.isoformat()
    return out


def grid(df, day):
    out = np.full(N, np.nan)
    t = pd.to_datetime(df.datetime)
    i = ((t - pd.Timestamp(day + " 09:15:00")).dt.total_seconds()).to_numpy().astype(int)
    ok = (i >= 0) & (i < N)
    out[i[ok]] = df["close"].to_numpy(float)[ok]
    return FL._ffill0(out)


def model_score(fs, i, side, sig, texp_s):
    """first touch of a Black-76 option at constant volatility; texp_s = seconds from row 0 to the weekly expiry."""
    a = i + 1
    F = fs[a]
    iv = sig / F * math.sqrt(252.0)
    call = side == "CE"
    T = np.maximum(texp_s - np.arange(a, a + 2402), 60.0) / FL.YEAR_S
    Ks = (np.floor(F / 50.0) * 50.0 + 50.0 * np.arange(-4, 5)).astype(float)
    dl, _, _ = FL.greeks(F, Ks, T[0], iv, call)
    ad = np.abs(dl)
    ok = ad >= 0.52
    if not ok.any():
        return None
    K = float(Ks[int(np.argmin(np.where(ok, np.abs(ad - 0.52), 9.0)))])
    with np.errstate(all="ignore"):
        px = FL.b76(fs[a:a + 2402], K, T, iv, call)
    e = float(px[0]) * (1 + HALF)
    bid = px * (1 - HALF)
    sl = np.flatnonzero(bid <= e * 0.87)
    tp = np.flatnonzero(bid >= e * 1.20)
    ks, kt = (sl[0] if len(sl) else 10 ** 9), (tp[0] if len(tp) else 10 ** 9)
    kk = min(ks, kt, 2400)
    return 100.0 * (float(bid[min(kk + 1, len(bid) - 1)]) / e - 1.0)


def score(fs, i, side, sig, texp_s):
    sg = 1.0 if side == "CE" else -1.0
    o = {"i": int(i), "side": side}
    for h in (900, 1800, 2700):
        o[f"pts{h // 60}"] = sg * float(fs[i + h] - fs[i])
    o["ft"] = model_score(fs, i, side, sig, texp_s)
    return o


def one(day, fs, sig, prev, texp_s):
    Dh = types.SimpleNamespace(day=day, dte0=False, fwd=fs, spot=fs, fut=fs, expiry=None)
    Dh.atm = lambda i: float("nan")
    inst = {}
    for n, cls in IDEAS.items():
        if n == "C_prevday":
            if prev is None:
                continue
            cls = V(cls, LEVELS=prev)
        s = cls()
        s._reset(Dh)
        s.sig = sig
        inst[n] = s
    ev = {n: [] for n in inst}
    T0, T1 = I.RevBase.T0, I.RevBase.T1
    for r in range(4, T1 + 1, 5):
        for n, s in inst.items():
            s._row(r, Dh)
            e = s.ev
            if e is not None:
                s.ev = None
                if e[0] == r and T0 <= r <= T1:
                    x = score(fs, r, e[1], sig, texp_s)
                    x["er"] = s.er_day()
                    x["disp"] = (float(fs[r]) - s.f0) / sig
                    x["z"] = (e[3] or {}).get("z")
                    ev[n].append(x)
    blind = []
    for r in range(T0, T1 + 1, 300):
        for side in ("CE", "PE"):
            blind.append(score(fs, r, side, sig, texp_s))
    return ev, blind


def run():
    F = files()
    days = list(F)
    exp = weekly_expiry(days)
    st = pickle.load(open(OUT, "rb")) if os.path.exists(OUT) else {"done": {}, "rng": {}, "hlc": {}}
    t0 = time.time()
    for k, day in enumerate(days):
        if day in st["done"]:
            continue
        if time.time() - t0 > 150:
            break
        df = pd.read_parquet(os.path.join(HIST, F[day][1]))
        if len(df) < 3000:
            st["done"][day] = None
            continue
        fut = grid(df, day)
        fs = FL.ema(fut, 5.0)
        ok = np.isfinite(fs)
        if ok.sum() < 20000:
            st["done"][day] = None
            continue
        st["rng"][day] = float(np.nanmax(fs) - np.nanmin(fs))
        st["hlc"][day] = (float(np.nanmax(fs)), float(np.nanmin(fs)), float(fs[ok][-1]), F[day][0])
        prior = [d for d in days[:k] if d in st["rng"]][-20:]
        if len(prior) < 10 or exp[day] == day:
            st["done"][day] = None                       # no sigma yet, or an expiry day
            continue
        sig = 1.27 * float(np.mean([st["rng"][d] for d in prior])) / 1.6
        pd_ = days[k - 1]
        prev = st["hlc"][pd_][:3] if pd_ in st["hlc"] and st["hlc"][pd_][3] == F[day][0] else None   # same contract only
        e = dt.date.fromisoformat(exp[day])
        texp_s = (e - dt.date.fromisoformat(day)).days * 86400 + (N - 1)
        ev, blind = one(day, fs, sig, prev, texp_s)
        st["done"][day] = {"ev": ev, "blind": blind, "sig": sig, "dte_cal": (e - dt.date.fromisoformat(day)).days}
    pickle.dump(st, open(OUT, "wb"))
    left = sum(1 for d in days if d not in st["done"])
    print(f"sessions {len(days)}, scored {sum(v is not None for v in st['done'].values())}, skipped {sum(v is None for v in st['done'].values())}, "
          f"left {left}  ({time.time() - t0:.0f} s)" + ("  DONE" if not left else "  run again"))


def tstat(byday):
    v = np.array(list(byday.values()), float)
    return (float(v.mean()), float(v.mean() / (v.std(ddof=1) / math.sqrt(len(v)))) if len(v) > 2 and v.std() > 0 else float("nan"))


def report():
    st = pickle.load(open(OUT, "rb"))
    S = {d: v for d, v in st["done"].items() if v is not None}
    days = sorted(S)
    print(f"{len(days)} normal sessions scored, {days[0]} to {days[-1]}; median day sigma {np.median([S[d]['sig'] for d in days]):.0f} points")
    bl = [x for d in days for x in S[d]["blind"] if x["ft"] is not None]
    print(f"blind buy (every 5 min, both sides): n {len(bl)}  pts30 {np.mean([x['pts30'] for x in bl]):+.2f}  model ft {np.mean([x['ft'] for x in bl]):+.2f} %")
    halves = {"2024-11..2025-10": [d for d in days if d < "2025-11-01"], "2025-11..2026-10": [d for d in days if d >= "2025-11-01"]}
    er = lambda lo, hi: (lambda x: x["er"] is not None and lo <= x["er"] < hi)  # noqa: E731
    if BATCH != "1":
        subsets = {n: [("all", lambda x: True), ("er_day < 0.10", er(0, 0.10)), ("er_day >= 0.10", er(0.10, 9))] for n in IDEAS}
    else:
      subsets = {
        "A0_day_extreme": [("all", lambda x: True), ("er_day < 0.10", er(0, 0.10)), ("er_day >= 0.10", er(0.10, 9)),
                           ("calls", lambda x: x["side"] == "CE"), ("puts", lambda x: x["side"] == "PE"),
                           ("10:00-12:00", lambda x: x["i"] < 9900), ("12:00-14:30", lambda x: x["i"] >= 9900)],
        "A8_win30": [("all", lambda x: True)],
        "B_stall": [("all (no gate)", lambda x: True), ("er_day < 0.25", lambda x: x["er"] is not None and x["er"] < 0.25),
                    ("er_day < 0.10", lambda x: x["er"] is not None and x["er"] < 0.10)],
        "C_prevday": [("all", lambda x: True)],
        "D_exhaust": [("all (V 0.20)", lambda x: True), ("V >= 0.30", lambda x: (x["z"] or 0) >= 0.30),
                      ("er_day < 0.10", lambda x: x["er"] is not None and x["er"] < 0.10),
                      ("er 0.00-0.05", er(0, 0.05)), ("er 0.05-0.10", er(0.05, 0.10)), ("er 0.10-0.20", er(0.10, 0.20)),
                      ("er >= 0.20", er(0.20, 9)),
                      ("er<0.10 calls", lambda x: x["er"] is not None and x["er"] < 0.10 and x["side"] == "CE"),
                      ("er<0.10 puts", lambda x: x["er"] is not None and x["er"] < 0.10 and x["side"] == "PE"),
                      ("er<0.10 <12:00", lambda x: x["er"] is not None and x["er"] < 0.10 and x["i"] < 9900),
                      ("er<0.10 >=12:00", lambda x: x["er"] is not None and x["er"] < 0.10 and x["i"] >= 9900)],
    }
    print(f"\n{'idea':16s} {'subset':16s} {'n':>5s} {'days':>4s} | {'pts15':>6s} {'pts30':>6s} {'pts45':>6s} {'t30(day)':>8s} | {'ft %':>6s} {'t(day)':>6s} {'ft>0':>5s} | first half / second half: n, pts30, ft")
    for n, subs in subsets.items():
        for label, f in subs:
            ev = [(d, x) for d in days for x in S[d]["ev"].get(n, []) if f(x) and x["ft"] is not None]
            if not ev:
                print(f"{n:16s} {label:16s}     0")
                continue
            by30, byft = {}, {}
            for d, x in ev:
                by30.setdefault(d, []).append(x["pts30"])
                byft.setdefault(d, []).append(x["ft"])
            m30, t30 = tstat({d: np.mean(v) for d, v in by30.items()})
            mft, tft = tstat({d: np.mean(v) for d, v in byft.items()})
            hs = []
            for hn, hd in halves.items():
                hset = set(hd)
                e2 = [x for d, x in ev if d in hset]
                hs.append(f"{len(e2)}, {np.mean([x['pts30'] for x in e2]):+.1f}, {np.mean([x['ft'] for x in e2]):+.2f}" if e2 else "0")
            print(f"{n:16s} {label:16s} {len(ev):5d} {len(by30):4d} | {np.mean([x['pts15'] for _, x in ev]):+6.1f} {np.mean([x['pts30'] for _, x in ev]):+6.1f} "
                  f"{np.mean([x['pts45'] for _, x in ev]):+6.1f} {t30:+8.2f} | {np.mean([x['ft'] for _, x in ev]):+6.2f} {tft:+6.2f} "
                  f"{100 * np.mean([x['ft'] > 0 for _, x in ev]):4.0f}% | " + "  /  ".join(hs))


if __name__ == "__main__":
    (run if sys.argv[1] == "run" else report)()
