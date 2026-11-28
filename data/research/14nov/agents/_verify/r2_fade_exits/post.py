"""post-analysis of verify.py outputs (read-only): per data source (recorded vs broker history), per month, and the
idea vs stretch-null per trade by split."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_k] = "1"
import sys, json
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena

HERE = os.path.dirname(os.path.abspath(__file__))
E = pd.read_parquet(os.path.join(HERE, "eval_trades.parquet"))
R = pd.read_parquet(os.path.join(HERE, "runs_trades.parquet"))
E["src"] = np.where(E.day.isin(arena.REC), "recorded", "hist1s")
E["mon"] = E.day.str[:7]
print("by split x source:")
print(E.groupby(["split", "src"]).ret.agg(["count", "mean", lambda r: (r > 0).mean() * 100]).round(2).to_string())
print("\nby month:")
print(E.groupby(["mon"]).ret.agg(["count", "mean", lambda r: (r > 0).mean() * 100, "sum"]).round(2).to_string())
print("\nhold seconds by split:")
print(E.groupby("split").hold_s.describe().round(0).to_string())
R["kind"] = R.run.str.replace(r"\d+$", "", regex=True)
R["src"] = np.where(R.day.isin(arena.REC), "recorded", "hist1s")
print("\nper-trade mean by split x run kind x source:")
print(R.groupby(["split", "kind", "src"]).ret.agg(["count", "mean"]).round(2).to_string())
# t-stat of idea minus pooled null per-trade (trade-level, Welch)
out = {}
for sp in ("found", "judged"):
    a = R[(R.split == sp) & (R.kind == "base")].ret.to_numpy()
    for k in ("null", "str"):
        b = R[(R.split == sp) & (R.kind == k)].ret.to_numpy()
        se = np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
        out[f"{sp}_{k}"] = dict(idea=float(a.mean()), null=float(b.mean()), diff=float(a.mean() - b.mean()), t_welch=float((a.mean() - b.mean()) / se))
print("\nidea vs null trade-level Welch:", json.dumps(out, indent=1))
json.dump(out, open(os.path.join(HERE, "post.json"), "w"), indent=1)
