import pandas as pd, numpy as np
T = pd.read_parquet("tr_idea.parquet")
print(T.minute.value_counts().sort_index().head(30).to_dict())
N = pd.read_parquet("tr_nullT_11.parquet")
print(N.minute.value_counts().sort_index().head(30).to_dict())
m = T.merge(N, on="day", suffixes=("", "_n"))
same = m[m.i_in == m.i_in_n]
print("same-entry trades", len(same), "ret idea vs null equal:", np.allclose(same.ret, same.ret_n))
for sp in ("found","judged"):
    x = T[T.split==sp]
    print(sp, x.groupby(x.minute.clip(upper=70)).ret.agg(["size","mean"]).round(2).to_dict("index"))
