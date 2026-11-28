"""s04: read scan.csv (the 312 pre-registered conditions) and rank it several honest ways."""
import pandas as pd
pd.set_option("display.width", 320); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 600); pd.set_option("display.max_colwidth", 72)
R = pd.read_csv(r"D:\ApexOptions\data\research\16nov\agents\a07_timing\scan.csv")
R = R[R.acc_blk > 0].copy()
print("conditions with at least one blocked account trade:", len(R))
R["w_share"] = (R.acc_W / R.acc_blk).round(2)
cols = ["cond", "acc_blk", "acc_days", "acc_W", "acc_L", "w_share", "acc_blk_sum", "acc_p", "sim_sum", "sim_d", "sim_exbest", "sim_up", "sim_worst", "sim_tr", "sim_W", "sim_L",
        "better", "worse", "p_flip", "c9_blk", "c9_W", "c9_L", "c9_blk_sum", "c9_p"]
print("\nhow many have a static account shuffle p <= 0.05:", int((R.acc_p <= 0.05).sum()), "of", len(R), "(by chance alone about", round(0.05 * len(R), 1), ")")
print("how many have a c20_9y shuffle p <= 0.05:", int((R.c9_p <= 0.05).sum()))
print("how many make the simulated account better:", int((R.sim_d > 0).sum()), " worse:", int((R.sim_d < 0).sum()))

bar = R[(R.acc_blk >= 8) & (R.acc_days >= 4) & (R.acc_blk_sum < 0) & (R.w_share <= 0.36) & (R.sim_d > 0) & (R.better > R.worse) & (R.acc_p <= 0.05)]
print("\n== conditions that clear the README bar on the ACCOUNT (>=8 blocked, >=4 days, blocked lose, winners <= ~1/3, account up, better>worse, shuffle p<=0.05) ==")
print(bar[cols].sort_values("acc_p").to_string())

print("\n== top 30 by static account shuffle p ==")
print(R.sort_values("acc_p")[cols].head(30).to_string())
print("\n== top 30 by simulated account gain ==")
print(R.sort_values("sim_d", ascending=False)[cols].head(30).to_string())
print("\n== bottom 15 by simulated account gain (what must NOT be done) ==")
print(R.sort_values("sim_d")[cols].head(15).to_string())
print("\n== top 25 by c20_9y shuffle p ==")
print(R.sort_values("c9_p")[cols].head(25).to_string())

for key in ("clock:", "seq:", "daystop:", "gap:", "open side:", "all books:"):
    print(f"\n==== group {key} ====")
    print(R[R.cond.str.startswith(key)][cols].to_string())
