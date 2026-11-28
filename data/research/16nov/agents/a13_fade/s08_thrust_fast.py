"""s08: the thrust entries on EVERY fastlab discovery session, vectorised (no engine class stepping).

The thrust rule is copied from apex/engine/council/thr_d1.py (T: L=60 s, SIS=8, HW=8, BRD=0.5, GAP=600 s, COVER=0.7):
  sis: BANKNIFTY futures AND FINNIFTY both moved >= 8 Nifty-equivalent points in 60 s (first second of the stretch,
       at most one per side per 600 s, counted whether or not the book can take it)
  hw : the Nifty-weighted heavyweight basket moved >= 8 Nifty points in 60 s with weighted breadth >= 0.5
Exits and strike: fastlab's vectorised champion ladder (FL.run: one position at a time, ask one second after the
signal, bid one second after the exit decision). The ONLY difference from the engine books: no day-type switch.
Saves thr_fast.pkl = {day: {"sis": [trades], "hw": [trades], "sis_sig": n, "hw_sig": n}}.
Usage: py -3.13 -B s08_thrust_fast.py <first day index> <last day index, exclusive>"""
import os
import pickle
import sys
import time

import numpy as np

import common as C
from common import lab
from apex import fastlab as FL

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "thr_fast.pkl")
T = dict(L=60, SIS=8.0, HW=8.0, BRD=0.5, GAP=600, COVER=0.7)


def edges(on_up, on_dn):
    """(row, side) at the first second of each stretch, one per side per GAP seconds."""
    out = []
    for side, on in (("CE", on_up), ("PE", on_dn)):
        st = np.flatnonzero(on & ~np.r_[False, on[:-1]])
        last = -10 ** 9
        for i in st:
            if i - last >= T["GAP"]:
                last = int(i)
                out.append((int(i), side))
    return sorted(out)


def signals(D):
    F = D["fwd"].astype(float)
    L = T["L"]
    sis = FL._ffill0(D["sis"].astype(float))
    with np.errstate(all="ignore"):
        lb, lf = np.log(sis[:, 0]), np.log(sis[:, 1])
        bn = F * FL.lagdiff(lb, L)
        fn = F * FL.lagdiff(lf, L)
        up = np.nan_to_num(bn, nan=0.0) >= T["SIS"]
        up &= np.nan_to_num(fn, nan=0.0) >= T["SIS"]
        dn = (np.nan_to_num(bn, nan=0.0) <= -T["SIS"]) & (np.nan_to_num(fn, nan=0.0) <= -T["SIS"])
        s_sis = [(i, s, f"THR sisters BN {bn[i]:+.0f} FIN {fn[i]:+.0f}") for i, s in edges(up, dn)]
        w = D["w"].astype(float)
        lc = np.log(FL._ffill0(D["hw"].astype(float)))
        d = np.full(lc.shape, np.nan)
        d[L:] = lc[L:] - lc[:-L]
        ok = np.isfinite(d)
        den = np.where(ok, w, 0.0).sum(1)
        good = (den > 0) & (den >= T["COVER"] * w.sum()) & np.isfinite(F)
        mv = F * np.where(ok, d * w, 0.0).sum(1) / np.where(den > 0, den, 1.0)
        b = (np.sign(np.where(ok, d, 0.0)) * w).sum(1) / np.where(den > 0, den, 1.0)
        hup = good & (mv >= T["HW"]) & (b >= T["BRD"])
        hdn = good & (mv <= -T["HW"]) & (b <= -T["BRD"])
        s_hw = [(i, s, f"THR heavyweights {mv[i]:+.0f} breadth {b[i]:+.2f}") for i, s in edges(hup, hdn)]
    return s_sis, s_hw


days = lab.fast_days()
a, b_ = int(sys.argv[1]), int(sys.argv[2])
store = pickle.load(open(OUT, "rb")) if os.path.exists(OUT) else {}
for day in days[a:b_]:
    assert day in lab.DISCOVERY and day not in lab.SEALED
    if day in store:
        print(day, "cached")
        continue
    t0 = time.time()
    D = FL.load_day(day)
    if D is None:
        print(day, "no fastlab day")
        continue
    s_sis, s_hw = signals(D)
    with np.errstate(all="ignore"):
        tr_s = FL.run(D, s_sis)
        tr_h = FL.run(D, s_hw)
    for t in tr_s + tr_h:
        t["t_in"], t["t_out"] = FL.hm(t["i_in"]), FL.hm(t["i_out"])
    store[day] = {"sis": tr_s, "hw": tr_h, "sis_sig": len(s_sis), "hw_sig": len(s_hw), "dte0": bool(D["dte0"])}
    pickle.dump(store, open(OUT, "wb"))
    print(f"{day} dte0 {D['dte0']}: sis {len(s_sis)} signals -> {len(tr_s)} trades sum {sum(t['ret'] for t in tr_s):+7.1f} | "
          f"hw {len(s_hw)} signals -> {len(tr_h)} trades sum {sum(t['ret'] for t in tr_h):+7.1f}  ({time.time() - t0:.0f} s)", flush=True)
