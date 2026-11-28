import numpy as np, pandas as pd
T = pd.read_parquet("gapstats.parquet"); T["ag"] = T.g.abs()
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
T["gb"] = pd.cut(T.ag, [0, 0.2, 0.4, 0.7, 5])
for k in (5, 15, 30):
    T[f"c{k}"] = np.where(T[f"m{k}"] > 0.05, "cont", np.where(T[f"m{k}"] < -0.05, "rev", "flat"))
for k in (5, 15):
    print(f"\n### first {k} min direction vs gap; outcomes in GAP direction from minute {k}")
    for era in ("pre", "found"):
        x = T[T.era == era]
        g = x.groupby(["gb", f"c{k}"])
        print("--", era)
        print(g[[f"f{k}_60", f"f{k}_120", f"f{k}_eod", f"up{k}", f"dn{k}"]].mean().round(3).assign(n=g.size()).to_string())
