"""s10: the one condition from s08 that helped the whole family: admit a t28-type filler only when the futures are on the
trade's side of their VWAP (photograph item vwap_side_with is True). Checked the hard way:
 (a) lab.veto_test (shuffle inside each day) on each family book's OWN trades: block when vwap_side_with is not True
 (b) the same split on halves of the data: expiry / normal days, first 7 / last 6 sessions
 (c) does the same item separate other trend-following books (c20_9y, spot_dc12_t12, spot_dual_lvl)?  (mechanism check)
 (d) the account, day by day, for representative books: pool and preempt, with and without the condition
 (e) two more clock variants counted in the tally: "trigger before 13:30" alone, and vwap_side_with AND before 13:30

    py -3.13 -B data/research/16nov/agents/a10_idle/s10_vwap_side.py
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
FAMILY = ["lvl_trail_re", "t28_gap", "t28_dur20", "t28_tt8", "t28_mh15", "t28_fill", "lvl_trail_rx_be", "t28_ts", "lvl_trail", "t28_bidpile"]


def delta_ok(w, t):
    d = w.get("delta")
    if d is None:
        d = t.get("delta_in")
    return d is None or abs(float(d)) >= 0.52 - 1e-9


def sodm(trig):
    return ((trig + 19800) % 86400) / 60.0


def c_always(w, t, m, trig, taken):
    return delta_ok(w, t)


def c_vwap(w, t, m, trig, taken):
    return delta_ok(w, t) and w["vwap_side_with"] is True


def c_1330(w, t, m, trig, taken):
    return delta_ok(w, t) and sodm(trig) < 810


def c_vwap_1330(w, t, m, trig, taken):
    return delta_ok(w, t) and w["vwap_side_with"] is True and sodm(trig) < 810


def not_with(r):
    v = r["w_vwap_side_with"]
    return not (v is True or v == True)  # noqa: E712  (pandas boolean / NA: anything but a clear True is blocked)


def main():
    t0 = time.time()
    base = IL.base()
    df = lab.trades()
    print("(a) veto_test on each book's OWN trades: block when vwap_side_with is not True (shuffle inside each day, 5,000 times)")
    for b in FAMILY:
        lab.veto_test(not_with, books=[b])
    print("\n   the same on the family's two entry types and on halves of the sessions (book lvl_trail_re, the family base; and t28_fill)")
    for b in ("lvl_trail_re", "t28_fill"):
        x = df[df.book == b].copy()
        x["with"] = x["w_vwap_side_with"].map(lambda v: v is True or v == True)  # noqa: E712
        x["half"] = np.where(x.day <= "2026-11-04", "first 7 sessions", "last 6 sessions")
        for col in ("expiry_day", "half", "ep_type", "rr"):
            g = x.groupby([col, "with"]).agg(n=("ret_pct", "size"), days=("day", "nunique"), win=("win", "mean"), mean=("ret_pct", "mean"),
                                             sum=("ret_pct", "sum"))
            print(f"   {b} by {col}:")
            print("   " + g.round(2).to_string().replace("\n", "\n   "))
        gd = x.groupby(["day", "with"]).ret_pct.agg(["size", "sum"]).unstack().round(1)
        print(f"   {b} by day (size / sum; False = against the VWAP side):")
        print("   " + gd.to_string().replace("\n", "\n   "))

    print("\n(c) the same item on other trend-following books (mechanism check; not a proposal)")
    for b in ("c20_9y", "spot_dc12_t12", "spot_dual_lvl", "edge_gate_only", "spot_pb45"):
        lab.veto_test(not_with, books=[b])

    print("\n(d, e) the account, day by day")
    rows = []
    for b in ("lvl_trail_re", "t28_gap", "t28_dur20", "t28_fill", "t28_tt8", "lvl_trail_rx_be"):
        for cn, cond in (("always", c_always), ("vwap_side_with", c_vwap), ("before 13:30", c_1330), ("vwap_side_with and before 13:30", c_vwap_1330)):
            adm = IL.filler_admit(cond)
            for mode in ("pool", "pre"):
                r = lab.account(members=lab.LIVE_POOL + [b], admit=adm) if mode == "pool" else IL.sim_preempt([b], admit=adm)
                e = IL.effect(r, base, [b], n_perm=20000 if cn != "before 13:30" else 2000)
                rows.append({"book": b, "cond": cn, "mode": mode, "sum": e["sum"], "diff": e["diff"], "bw": f"{e['better']}/{e['worse']}/{e['same']}",
                             "p": e["p"], "wo_best": e["diff_wo_best"], "last5": e["last5_diff"], "f_n": e["f_n"], "f_days": e["f_days"],
                             "f_win": e["f_win"], "f_sum": e["f_sum_ret"], "f_days_pos": e["f_days_pos"], "disp_n": e["disp_n"],
                             "disp_sum": e["disp_sum_ret"], "trades": e["trades"], "winners": e["winners"], "losers": e["losers"],
                             "worst_day": e["worst_day"], "days_up": e["days_up"],
                             "by_day": " ".join(f"{d[5:]} {v:+.0f}" for d, v in e["by_day"].items())})
    out = pd.DataFrame(rows)
    out.to_csv(os.path.join(HERE, "vwap_side_account.csv"), index=False)
    print(out.drop(columns=["by_day"]).to_string(index=False))
    print()
    for r in out.itertuples():
        if r.cond in ("always", "vwap_side_with"):
            print(f"   {r.book:16} {r.cond:15} {r.mode:4} {r.by_day}")
    print("t", round(time.time() - t0, 1))


if __name__ == "__main__":
    main()
