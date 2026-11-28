"""s05: every non-account book as a single filler under three treatments:
   pool     lab.account(LIVE_POOL + [book])                 (the engine's own rule: the filler can block a c20 trigger)
   preempt  idle_lib.sim_preempt([book])                    (a c20 trigger sells the filler at the bid and takes the account)
   stress   lab.account with the filler re-priced to buy at the ask / sell at the bid where quotes were recorded
Writes preempt_fillers.csv. Prints the table sorted by the preempt difference.

    py -3.13 -B data/research/16nov/agents/a10_idle/s05_preempt.py
"""
import os
import sys
import time

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import idle_lib as IL  # noqa: E402
from idle_lib import lab  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
pd.set_option("display.width", 260)
pd.set_option("display.max_rows", 500)


def main():
    t0 = time.time()
    base = IL.base()
    df = lab.trades()
    fam = df.groupby("book").family.first().to_dict()
    books = [b for b in sorted(fam) if fam[b] not in ("account", "raw") and b not in lab.LIVE_POOL]
    sf = pd.read_csv(os.path.join(HERE, "single_fillers.csv")).set_index("book")
    rows = []
    for b in books:
        if sf.loc[b, "f_n"] == 0:
            continue
        pre = IL.sim_preempt([b])
        e = IL.effect(pre, base, [b], n_perm=2000)
        cuts = [t for d in pre for t in pre[d]["trades"] if t.get("cut")]
        ex, cov = IL.stress_extra([b])
        st = lab.account(members=lab.LIVE_POOL + [b + "_x"], extra=ex)
        es = IL.effect(st, base, [b + "_x"], n_perm=2000)
        rows.append({"book": b, "family": fam[b], "pool_diff": sf.loc[b, "diff"], "pool_bw": f"{sf.loc[b, 'better']}/{sf.loc[b, 'worse']}",
                     "pre_diff": e["diff"], "pre_bw": f"{e['better']}/{e['worse']}", "pre_p": e["p"], "pre_wo_best": e["diff_wo_best"],
                     "pre_last5": e["last5_diff"], "pre_fn": e["f_n"], "pre_fdays": e["f_days"], "pre_fdays_pos": e["f_days_pos"],
                     "pre_fsum": e["f_sum_ret"], "pre_fwin": e["f_win"], "cut_n": len(cuts),
                     "cut_ret": round(sum(t["ret_pct"] for t in cuts), 1), "cut_own_ret": round(sum(t["own_ret_pct"] for t in cuts), 1),
                     "no_price": sum(pre[d]["counts"]["no_price"] for d in pre),
                     "stress_diff": es["diff"], "stress_bw": f"{es['better']}/{es['worse']}", "stress_fsum": es["f_sum_ret"],
                     "quote_cov": round(min(cov["ask"], cov["bid"]) / max(cov["n"], 1), 2)})
    out = pd.DataFrame(rows).sort_values("pre_diff", ascending=False)
    out.to_csv(os.path.join(HERE, "preempt_fillers.csv"), index=False)
    print(out.to_string(index=False))
    print("\nby family (mean over books):")
    print(out.groupby("family").agg(books=("book", "size"), pool=("pool_diff", "mean"), pre=("pre_diff", "mean"), pre_med=("pre_diff", "median"),
                                    pre_pos=("pre_diff", lambda v: (v > 0).mean()), stress=("stress_diff", "mean"),
                                    fsum=("pre_fsum", "mean"), cut=("cut_n", "mean")).round(1).sort_values("pre", ascending=False).to_string())
    print("t", round(time.time() - t0, 1))


if __name__ == "__main__":
    main()
