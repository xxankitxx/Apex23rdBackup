"""s15: one file with the key tables of this folder, printed from the saved outputs of the other scripts (no new
computation). Redirect to key_tables.txt.

    py -3.13 -B data/research/16nov/agents/a10_idle/s15_key_tables.py > data/research/16nov/agents/a10_idle/key_tables.txt
"""
import os

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
pd.set_option("display.width", 250)
pd.set_option("display.max_rows", 300)
pd.set_option("display.max_columns", 60)


def csv(name):
    return pd.read_csv(os.path.join(HERE, name))


def txt(name, grep=None, head=None):
    with open(os.path.join(HERE, name), encoding="utf-8", errors="replace") as fh:
        lines = fh.read().splitlines()
    if grep:
        lines = [x for x in lines if any(g in x for g in grep)]
    return "\n".join(lines[:head] if head else lines)


print("a10_idle: KEY TABLES (13 discovery sessions; baseline live account +935.5 %, 8/13 days up, 103 trades, 54 W / 49 L)")
print("\n[T1] the two proposed pools and their blind versions, three treatments each (s12_final.py -> final_pools.csv)")
print(csv("final_pools.csv").to_string(index=False))
print("\n[T2] the proposals re-run with lab functions only, post-design sessions, random-thinning control (proposal_check.py)")
print(txt("proposal_check_out.txt"))
print("\n[T3] one condition on the t28 / lvl filler, family-wide (s08_conditions.py -> conditions_family.csv)")
print(csv("conditions_family.csv").sort_values(["mode", "cond"]).to_string(index=False))
print("\n[T4] three arbitrations (s13_extra.py -> arbitration.csv)")
print(csv("arbitration.csv").drop(columns=["by_day"]).to_string(index=False))
print("\n[T5] the engine twin's tier-2 take-over against my walk (s14_engine_takeover.py)")
print(txt("s14_out.txt"))
print("\n[T6] every book as a single filler: engine's rule (pool), take-over (pre), filler at ask/bid (stress) (s05_preempt.py -> preempt_fillers.csv)")
p = csv("preempt_fillers.csv")
print(p[["book", "family", "pool_diff", "pool_bw", "pre_diff", "pre_bw", "pre_p", "pre_wo_best", "pre_fn", "pre_fdays", "pre_fsum", "cut_n",
         "stress_diff", "stress_bw", "stress_fsum"]].to_string(index=False))
print("\n[T7] single fillers under the engine's rule, with the displaced c20 trades (s02_single_fillers.py -> single_fillers.csv)")
s = csv("single_fillers.csv")
print(s[["book", "family", "sum", "diff", "better", "worse", "p", "diff_wo_best", "last5_diff", "f_n", "f_days", "f_win", "f_sum_ret", "disp_n",
         "disp_sum_ret", "worst_day"]].to_string(index=False))
print("\n[T8] family statistics and walk-forward selection (s07_walkforward.py; from diff_pool.csv / diff_pre.csv)")
print("   see s07 output in the session log; the matrices are diff_pool.csv and diff_pre.csv (book x day)")
print("\n[T9] second filler behind the first, top 12 by take-over increment for each first filler (s09_second_filler.py -> second_filler.csv)")
q = csv("second_filler.csv")
for f1, g in q.groupby("f1"):
    print(f"  first filler {f1}:")
    print(g.sort_values("pre_inc", ascending=False).head(12).drop(columns=["f1"]).to_string(index=False))
print("\n[T10] the VWAP-side item as a veto on each book's own trades, and by halves (s10_vwap_side.py)")
print(txt("s10_out.txt", head=62))
print("\n[T11] price source check and every take-over of lvl_trail_re (s11_price_check.py)")
print(txt("s11_out.txt"))
print("\n[T12] idle-start trades by book (s13_extra.py -> idle_by_book.csv), books with at least 10 such trades, by sum")
b = csv("idle_by_book.csv")
print(b[b.n >= 10].sort_values("sum", ascending=False).to_string(index=False))
