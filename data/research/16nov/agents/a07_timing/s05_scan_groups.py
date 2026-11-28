"""s05: compact view of scan.csv for the day-stop and sequence groups (narrow columns)."""
import pandas as pd
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 600); pd.set_option("display.max_colwidth", 66)
R = pd.read_csv(r"D:\ApexOptions\data\research\16nov\agents\a07_timing\scan.csv")
R = R[R.acc_blk > 0].copy()
R["blk"] = R.acc_blk.astype(int).astype(str) + " (" + R.acc_W.astype(int).astype(str) + "W/" + R.acc_L.astype(int).astype(str) + "L, " + R.acc_days.astype(int).astype(str) + "d)"
cols = ["cond", "blk", "acc_blk_sum", "acc_p", "sim_d", "sim_exbest", "sim_worst", "better", "worse", "p_flip", "c9_blk", "c9_blk_sum", "c9_p"]
for key in ("daystop:", "seq:", "clock:"):
    print(f"\n==== {key} ====")
    print(R[R.cond.str.startswith(key)][cols].to_string(index=False))
