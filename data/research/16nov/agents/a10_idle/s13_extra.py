"""s13: (1) per-book table of trades that START in an idle window of the live account (from idle_trades.parquet, s01);
(2) hour x family for the families that pay in idle time;
(3) a third arbitration: "same-side hand-over" = a c20 trigger sells a held filler only when it is on the filler's own
    side (CE/CE or PE/PE); an opposite-side c20 trigger is skipped. Compared with pool (lab.account) and full preempt.
    NOTE the same-side variant uses my own walk (idle_lib.sim_preempt), which drops a skipped c20 trade and does not
    re-walk the other c20 books' later triggers: an approximation, good to a few points.

    py -3.13 -B data/research/16nov/agents/a10_idle/s13_extra.py
"""
import os
import sys

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import idle_lib as IL  # noqa: E402
from idle_lib import lab  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
pd.set_option("display.width", 260)
pd.set_option("display.max_rows", 200)


def delta_ok(w, t):
    d = w.get("delta")
    if d is None:
        d = t.get("delta_in")
    return d is None or abs(float(d)) >= 0.52 - 1e-9


def c_always(w, t, m, trig, taken):
    return delta_ok(w, t)


def c_vwap(w, t, m, trig, taken):
    return delta_ok(w, t) and w["vwap_side_with"] is True


def main():
    it = pd.read_parquet(os.path.join(HERE, "idle_trades.parquet"))
    it = it[~it.book.isin(lab.LIVE_POOL)]
    x = it[it.idle]
    g = x.groupby("book").agg(family=("family", "first"), n=("ret_pct", "size"), days=("day", "nunique"), win=("win", "mean"),
                              mean=("ret_pct", "mean"), sum=("ret_pct", "sum"), still_held_at_c20=("n_overlap_c20", lambda v: (v > 0).mean()),
                              hold_med_min=("hold_s", lambda v: v.median() / 60))
    dd = x.groupby(["book", "day"]).ret_pct.sum().reset_index()
    g["days_pos"] = dd.groupby("book").ret_pct.apply(lambda v: int((v > 0).sum()))
    g.round(3).to_csv(os.path.join(HERE, "idle_by_book.csv"))
    big = g[g.n >= 10]
    print("(1) idle-start trades by book (books with at least 10 such trades):", len(big), "books;",
          int((big["mean"] > 0).sum()), "have a positive mean;", int(((big["mean"] > 0) & (big.days_pos > big.days / 2)).sum()),
          "have a positive mean AND are positive on more than half their days")
    print(big.sort_values("sum", ascending=False).round(2).head(30).to_string())
    print("   ...worst 10")
    print(big.sort_values("sum").round(2).head(10).to_string())

    print("\n(2) idle-start trades, mean % per trade by hour of trigger (n in brackets), per family")
    for fam in ("t28", "lvl", "edge", "spot", "fade", "gen2_n", "gen2_p", "gen2_s", "v1_grid", "thrust"):
        y = x[x.family == fam]
        h = y.groupby("hour").ret_pct.agg(["size", "mean"])
        print(f"   {fam:8} " + "  ".join(f"{int(k)}h {r['mean']:+.1f} ({int(r['size'])})" for k, r in h.iterrows()))
    print("   by expiry day / normal day, family t28+lvl:")
    y = x[x.family.isin(["t28", "lvl"])]
    print("   " + y.groupby(["expiry_day", "hour"]).ret_pct.agg(["size", "mean", "sum"]).round(2).to_string().replace("\n", "\n   "))

    print("\n(3) three arbitrations, day sums against the live account")
    base = IL.base()
    rows = []
    for tag, book, cond in (("A0 lvl_trail_re always", "lvl_trail_re", c_always), ("A1 lvl_trail_re vwap_side_with", "lvl_trail_re", c_vwap),
                            ("B0 t28_fill always", "t28_fill", c_always), ("B1 t28_fill vwap_side_with", "t28_fill", c_vwap)):
        adm = IL.filler_admit(cond)
        for mode in ("pool", "same-side hand-over", "full preempt"):
            if mode == "pool":
                r = lab.account(members=lab.LIVE_POOL + [book], admit=adm)
            else:
                r = IL.sim_preempt([book], admit=adm, cut="same" if mode.startswith("same") else True)
            c = IL.fast_compare(r, base)
            s = lab.summary(r)
            ft = [t for d in r for t in r[d]["trades"] if t["src"] == book]
            rows.append({"pool": tag, "arbitration": mode, "sum": s["sum_pct"], "diff": c["sum_diff"], "bw": f"{c['better']}/{c['worse']}/{c['same']}",
                         "p_exact": c["p_signflip"], "wo_best": c["wo_best"], "last5": c["last5"], "last6": c["last6"], "trades": s["trades"],
                         "winners": s["winners"], "losers": s["losers"], "worst_day": s["worst_day"], "f_n": len(ft),
                         "f_sum": round(sum(t["ret_pct"] for t in ft), 1),
                         "cut": sum(r[d]["counts"].get("cut", 0) for d in r) if mode != "pool" else 0,
                         "kept_vs_opposite": sum(r[d]["counts"].get("kept_vs_opposite", 0) for d in r) if mode != "pool" else 0,
                         "by_day": " ".join(f"{d[5:]} {v:+.0f}" for d, v in c["by_day"].items())})
    out = pd.DataFrame(rows)
    out.to_csv(os.path.join(HERE, "arbitration.csv"), index=False)
    print(out.drop(columns=["by_day"]).to_string(index=False))
    for r in out.itertuples():
        print(f"   {r.pool:32} {r.arbitration:20} {r.by_day}")


if __name__ == "__main__":
    main()
