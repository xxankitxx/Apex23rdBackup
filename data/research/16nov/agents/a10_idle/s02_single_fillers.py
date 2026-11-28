"""s02: every non-account book as a single idle filler BEHIND the five live books: pool = LIVE_POOL + [book].
For each: account sum, day-by-day difference, filler trades taken, the c20 trades the account no longer takes
("displaced": the filler was holding, or the sequence shifted) and what they had made. Writes single_fillers.csv.

    py -3.13 -B data/research/16nov/agents/a10_idle/s02_single_fillers.py
"""
import os
import sys
import time

import pandas as pd

sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


def effect(new, base, fillers):
    """account-level bookkeeping of a filler pool against the baseline."""
    fs = set(fillers)
    c = lab.compare(new, base, n_perm=4000, show=False)
    s = lab.summary(new)
    ft = [(d, t) for d in new for t in new[d]["trades"] if t["src"] in fs]
    base_keys = {d: {(t["src"], round(t["trigger_t"])): t for t in base[d]["trades"]} for d in base}
    new_keys = {d: {(t["src"], round(t["trigger_t"])) for t in new[d]["trades"]} for d in new}
    # displaced = c20 trigger times the baseline took and the new account does not hold a c20 trade at
    new_trigs = {d: {round(t["trigger_t"]) for t in new[d]["trades"] if t["src"] not in fs} for d in new}
    disp = [(d, t) for d in base for k, t in base_keys[d].items() if k[1] not in new_trigs[d]]
    diffs = sorted(c["by_day"].values())
    return {"sum": s["sum_pct"], "diff": c["sum_diff"], "better": c["better"], "worse": c["worse"], "same": c["same"], "p": c["p_signflip"],
            "diff_wo_best": round(c["sum_diff"] - max(diffs), 1), "diff_wo_worst": round(c["sum_diff"] - min(diffs), 1),
            "trades": s["trades"], "winners": s["winners"], "losers": s["losers"], "days_up": s["days_up"], "worst_day": s["worst_day"],
            "sum_wo_best_day": s["sum_without_best_day"],
            "f_n": len(ft), "f_days": len({d for d, _ in ft}), "f_win": sum(1 for _, t in ft if t["pnl_rs"] > 0),
            "f_sum_ret": round(sum(t["ret_pct"] for _, t in ft), 1),
            "disp_n": len(disp), "disp_sum_ret": round(sum(t["ret_pct"] for _, t in disp), 1),
            "disp_win": sum(1 for _, t in disp if t["pnl_rs"] > 0), "occupied": s["occupied"],
            "last5_diff": round(sum(v for d, v in c["by_day"].items() if d >= "2026-11-09"), 1)}


def main():
    t0 = time.time()
    base = lab.account()
    bt = lab.books_table()
    df = lab.trades()
    fam = df.groupby("book").family.first().to_dict()
    own = df.groupby("book").agg(own_n=("ret_pct", "size"), own_mean=("ret_pct", "mean"), own_days=("day", "nunique")).to_dict("index")
    books = [b for b in sorted(fam) if fam[b] not in ("account", "raw") and b not in lab.LIVE_POOL]
    print("candidate filler books", len(books), "t", round(time.time() - t0, 1))
    rows = []
    for b in books:
        new = lab.account(members=lab.LIVE_POOL + [b])
        r = {"book": b, "family": fam[b]}
        r.update(effect(new, base, [b]))
        r.update(own[b])
        rows.append(r)
    out = pd.DataFrame(rows).sort_values("diff", ascending=False)
    out.to_csv(os.path.join(HERE, "single_fillers.csv"), index=False)
    pd.set_option("display.width", 250)
    cols = ["book", "family", "sum", "diff", "better", "worse", "p", "diff_wo_best", "last5_diff", "f_n", "f_days", "f_win", "f_sum_ret",
            "disp_n", "disp_sum_ret", "disp_win", "worst_day", "own_n"]
    print(out[cols].to_string(index=False))
    print("\nhow many single fillers raise the sum:", int((out["diff"] > 0).sum()), "of", len(out),
          "; raise it AND better>=worse AND still up without the best day AND >=10 trades on >=5 days:",
          int(((out["diff"] > 0) & (out.better >= out.worse) & (out.diff_wo_best > 0) & (out.f_n >= 10) & (out.f_days >= 5)).sum()))
    print("by family: mean diff, share positive")
    print(out.groupby("family").agg(books=("book", "size"), mean_diff=("diff", "mean"), median_diff=("diff", "median"),
                                    pos=("diff", lambda v: (v > 0).mean()), f_n=("f_n", "mean"), disp_n=("disp_n", "mean"),
                                    disp_ret=("disp_sum_ret", "mean")).round(2).sort_values("mean_diff", ascending=False).to_string())
    print("t", round(time.time() - t0, 1))


if __name__ == "__main__":
    main()
