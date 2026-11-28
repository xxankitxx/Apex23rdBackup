"""p2: read a pass's score table and trades; print the comparison per family set, exit reasons and the handover
decomposition (what the handed-over trade made against what its own ladder would have made)."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import hand as H

sp = sys.argv[1] if len(sys.argv) > 1 else "found"
S = pd.read_csv(os.path.join(H.HERE, f"score_{sp}.csv"))
T = pd.read_parquet(os.path.join(H.HERE, f"trades_{sp}.parquet"))
cols = ["var", "split", "days", "trades", "per_day", "winners", "per_trade", "day_sum", "t", "days_up", "days_down", "worst_day",
        "gain_vs_champ", "pt_vs_champ", "apool_day_sum", "gain_vs_apool", "pt_vs_apool", "hand_exits", "via_hand"]
pd.set_option("display.width", 320); pd.set_option("display.max_columns", 40); pd.set_option("display.max_rows", 500)
for typ in ("normal", "expiry"):
    X = S[S.days == typ]
    print(f"\n==== {sp} {typ}")
    print(X[[c for c in cols if c in X]].to_string(index=False))
    # both day types together (the account's real year)
both = S.groupby("var").agg(trades=("trades", "sum"), sessions=("sessions", "sum"), day_sum=("day_sum", "sum"),
                            gain_vs_champ=("gain_vs_champ", "sum"), gain_vs_apool=("gain_vs_apool", "sum")).reset_index()
both["per_day"] = (both.trades / both.sessions).round(2)
print(f"\n==== {sp} both day types")
print(both.sort_values("day_sum", ascending=False).to_string(index=False))

# exit reasons and families of a few accounts
for v in [x for x in S["var"].unique() if x.endswith(("_hAB", "_prio", "_fcfs", "_apool"))]:
    X = T[T["var"] == v]
    if not len(X):
        continue
    g = X.groupby(["typ", "why"]).ret.agg(["count", "mean", "sum"]).round(2)
    f = X.groupby(["typ", "fam", "via"]).ret.agg(["count", "mean", "sum"]).round(2)
    print(f"\n-- {v}: exit reasons\n{g.to_string()}\n-- {v}: by family and how it was entered\n{f.to_string()}")
if "nat_ret" in T:
    C = T[T.why.str.startswith("HAND")]
    if len(C):
        C = C.assign(delta=C.ret - C.nat_ret)
        print("\n-- handed-over trades: own result when sold vs its own ladder's result (nat_ret)")
        print(C.groupby(["var", "typ", "fam", "by"]).agg(n=("ret", "size"), ret=("ret", "mean"), nat=("nat_ret", "mean"),
                                                        delta=("delta", "mean"), delta_sum=("delta", "sum")).round(2).to_string())
