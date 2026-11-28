"""s06: the per-day difference (account with one filler minus the live account) for every book, two treatments:
pool (the engine's first-trigger-wins) and preempt (a c20 trigger sells the filler). Saved as diff_pool.csv and
diff_pre.csv (rows = books, columns = days), plus the filler's own taken trades per day (ftr_pool.csv / ftr_pre.csv:
book, day, n, sum_ret). Everything later (walk-forward selection, family statistics) reads these.

    py -3.13 -B data/research/16nov/agents/a10_idle/s06_matrix.py
"""
import os
import sys
import time

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import idle_lib as IL  # noqa: E402
from idle_lib import lab  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    t0 = time.time()
    base = IL.base()
    df = lab.trades()
    fam = df.groupby("book").family.first().to_dict()
    books = [b for b in sorted(fam) if fam[b] not in ("account", "raw") and b not in lab.LIVE_POOL]
    dp, dq, fp, fq = {}, {}, [], []
    for b in books:
        new = lab.account(members=lab.LIVE_POOL + [b])
        pre = IL.sim_preempt([b])
        dp[b] = {d: round(new[d]["ret_day_pct"] - base[d]["ret_day_pct"], 3) for d in lab.DISCOVERY}
        dq[b] = {d: round(pre[d]["ret_day_pct"] - base[d]["ret_day_pct"], 3) for d in lab.DISCOVERY}
        for res, sink in ((new, fp), (pre, fq)):
            for d in lab.DISCOVERY:
                ft = [t for t in res[d]["trades"] if t["src"] == b]
                if ft:
                    sink.append({"book": b, "day": d, "n": len(ft), "sum_ret": round(sum(t["ret_pct"] for t in ft), 2),
                                 "wins": sum(1 for t in ft if t["pnl_rs"] > 0)})
    P = pd.DataFrame(dp).T
    Q = pd.DataFrame(dq).T
    P.insert(0, "family", [fam[b] for b in P.index])
    Q.insert(0, "family", [fam[b] for b in Q.index])
    P.to_csv(os.path.join(HERE, "diff_pool.csv"))
    Q.to_csv(os.path.join(HERE, "diff_pre.csv"))
    pd.DataFrame(fp).to_csv(os.path.join(HERE, "ftr_pool.csv"), index=False)
    pd.DataFrame(fq).to_csv(os.path.join(HERE, "ftr_pre.csv"), index=False)
    print("books", len(books), "t", round(time.time() - t0, 1))


if __name__ == "__main__":
    main()
