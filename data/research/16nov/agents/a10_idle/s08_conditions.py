"""s08: ONE yes/no condition on the t28 / lvl filler, tested on the whole family at once (so no single lucky book decides).
For each condition: every delta-compliant t28 / lvl book as the single filler behind the five c20 books,
 pre  = with the c20-preempt arbitration (20 books),  pool = the engine's rule today (8 representative books).
Reported per condition: the family median of the account difference, books positive, books that clear the README bar,
the median book's days better / worse, and the family-median filler trades.
The delta floor (|delta| >= 0.52, the engine's account rule) is applied to every filler trade in every line.

    py -3.13 -B data/research/16nov/agents/a10_idle/s08_conditions.py
"""
import os
import sys
import time

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import idle_lib as IL  # noqa: E402
from idle_lib import lab  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
pd.set_option("display.width", 260)
REP = ["lvl_trail_re", "t28_gap", "t28_dur20", "t28_tt8", "t28_mh15", "t28_fill", "lvl_trail_rx_be", "t28_ts"]


def delta_ok(w, t):
    d = w.get("delta")
    if d is None:
        d = t.get("delta_in")
    return d is None or abs(float(d)) >= 0.52 - 1e-9


def sodm(trig):
    return ((trig + 19800) % 86400) / 60.0


def idle_min(trig, taken):
    if not taken:
        return 1e9
    return (trig - max(x["t_out"] for x in taken)) / 60.0


def last_same_side_lost(t, taken):
    if not taken:
        return False
    last = max(taken, key=lambda x: x["t_out"])
    return last.get("rr") == t.get("rr") and (last.get("pnl_rs") if last.get("pnl_rs") is not None else last.get("ret_pct", 0)) < 0


def is_exp(trig):
    import datetime as dt
    d = dt.datetime.fromtimestamp(trig, dt.timezone(dt.timedelta(hours=5, minutes=30))).strftime("%Y-%m-%d")
    return d in lab.EXPIRY


CONDS = {
    "C0 always": lambda w, t, m, trig, taken: True,
    "C1 expiry days only": lambda w, t, m, trig, taken: is_exp(trig),
    "C2 normal days only": lambda w, t, m, trig, taken: not is_exp(trig),
    "C3 trigger before 11:30": lambda w, t, m, trig, taken: sodm(trig) < 690,
    "C4 trigger 11:30-13:30": lambda w, t, m, trig, taken: 690 <= sodm(trig) < 810,
    "C5 trigger from 13:30": lambda w, t, m, trig, taken: sodm(trig) >= 810,
    "C6 trigger 09:45-14:30": lambda w, t, m, trig, taken: 585 <= sodm(trig) < 870,
    "C7 account idle >= 15 min": lambda w, t, m, trig, taken: idle_min(trig, taken) >= 15,
    "C8 account idle >= 30 min": lambda w, t, m, trig, taken: idle_min(trig, taken) >= 30,
    "C9 last trade not a same-side loss": lambda w, t, m, trig, taken: not last_same_side_lost(t, taken),
    "C10 regime_with is True": lambda w, t, m, trig, taken: w["regime_with"] is True,
    "C11 er_day >= 0.20": lambda w, t, m, trig, taken: w["er_day"] >= 0.20,
    "C12 vwap_side_with is True": lambda w, t, m, trig, taken: w["vwap_side_with"] is True,
    "C13 normal days or expiry before 13:30": lambda w, t, m, trig, taken: (not is_exp(trig)) or sodm(trig) < 810,
    "C14 theta_be15 <= 3 (pts of spot to pay 15 min of theta)": lambda w, t, m, trig, taken: w["theta_be15"] <= 3.0,
}


def wrap(cond):
    return lambda w, t, m, trig, taken: delta_ok(w, t) and cond(w, t, m, trig, taken)


def stats(diffs):
    v = np.array(diffs)
    return v.sum(), int((v > 1e-9).sum()), int((v < -1e-9).sum()), v.sum() - v.max()


def main():
    t0 = time.time()
    base = IL.base()
    dl = pd.read_csv(os.path.join(HERE, "delta_floor.csv"), index_col=0)
    fam = dl["family"].to_dict()
    books = [b for b in dl.index if fam[b] in ("t28", "lvl") and dl.loc[b, "lt52"] <= 0.02]
    print("family books:", len(books))
    # how often each photograph item used here is present on the family's trades
    B = lab.books_by_day()
    for k in ("regime_with", "er_day", "vwap_side_with", "theta_be15", "delta"):
        n = h = 0
        for d in lab.DISCOVERY:
            for t in B[d]["lvl_trail_re"]["trades"]:
                n += 1
                h += (t.get("weather_trig") or {}).get(k) is not None
        print(f"   item {k}: present on {h} of {n} lvl_trail_re trades")
    rows = []
    for cn, cond in CONDS.items():
        adm = IL.filler_admit(wrap(cond))
        pre, pool = [], []
        for b in books:
            r = IL.sim_preempt([b], admit=adm)
            e = IL.effect(r, base, [b], n_perm=10)
            pre.append((b, e))
        for b in REP:
            r = lab.account(members=lab.LIVE_POOL + [b], admit=adm)
            e = IL.effect(r, base, [b], n_perm=10)
            pool.append((b, e))
        for nm, L in (("pre", pre), ("pool", pool)):
            d = np.array([e["diff"] for _, e in L])
            ok = [b for b, e in L if e["f_n"] >= 10 and e["f_days"] >= 5 and e["diff"] > 0 and e["better"] >= e["worse"] and e["diff_wo_best"] > 0]
            med = sorted(L, key=lambda x: x[1]["diff"])[len(L) // 2]
            rows.append({"cond": cn, "mode": nm, "books": len(L), "median_diff": round(float(np.median(d)), 1), "min": round(float(d.min()), 1),
                         "max": round(float(d.max()), 1), "pos": int((d > 0).sum()), "clear_bar": len(ok),
                         "med_book": med[0], "med_bw": f"{med[1]['better']}/{med[1]['worse']}", "med_wo_best": med[1]["diff_wo_best"],
                         "med_fn": int(np.median([e["f_n"] for _, e in L])), "med_fdays": int(np.median([e["f_days"] for _, e in L])),
                         "med_fsum": round(float(np.median([e["f_sum_ret"] for _, e in L])), 1),
                         "med_disp": round(float(np.median([e["disp_sum_ret"] for _, e in L])), 1),
                         "med_last5": round(float(np.median([e["last5_diff"] for _, e in L])), 1)})
        print(cn, "done", round(time.time() - t0, 1), flush=True)
    out = pd.DataFrame(rows)
    out.to_csv(os.path.join(HERE, "conditions_family.csv"), index=False)
    print(out.sort_values(["mode", "cond"]).to_string(index=False))


if __name__ == "__main__":
    main()
