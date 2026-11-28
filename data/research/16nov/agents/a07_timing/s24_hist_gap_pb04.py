"""s24: the same two gap hypotheses as s08 on the variant docs/58 calls the best match to the live family
("hl_pb0.4": 2,214 model trades in four years). s08 used "hl" by my mistake about which variant that was; this adds
the right one. Same rules: only days before 2026-10-19 are read; normal days; the gap from one-minute spot closes."""
import numpy as np, pandas as pd
import pyarrow.parquet as pq
W = r"D:\ApexOptions\data\research\14nov\work\h1"
CUT = "2026-10-19"; F = [("day", "<", CUT)]
T = pq.read_table(W + r"\four_years.parquet", filters=F).to_pandas()
S = pq.read_table(W + r"\spot.parquet", filters=F).to_pandas()
assert T.day.max() < CUT and S.day.max() < CUT
S = S.drop_duplicates("ts").sort_values("ts"); S["hm"] = S.ts.str[11:16]
G, prev = {}, None
for d, g in S.groupby("day", sort=True):
    g = g[(g.hm >= "09:15") & (g.hm <= "15:29")]
    if len(g) < 300:
        prev = float(g.c.iloc[-1]) if len(g) else prev
        continue
    idx = ((pd.to_datetime(g.ts) - pd.Timestamp(d + " 09:15:00")).dt.total_seconds() // 60).astype(int).to_numpy()
    c = np.full(375, np.nan); ok = (idx >= 0) & (idx < 375); c[idx[ok]] = g.c.to_numpy(float)[ok]
    c = pd.Series(c).ffill().bfill().to_numpy()
    if prev is not None:
        G[d] = (prev, c[0] - prev, c)
    prev = float(c[-1])


def tt(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return (a.mean() - b.mean()) / np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))


for var, model in (("hl_pb0.4", True), ("hl_pb0.4", False), ("hl_pb0.4_scaled", True), ("hl_v35", True)):
    X = T[(T.variant == var) & (T.model == model) & (T.dte > 0) & T.day.isin(G)].copy()
    gap = X.day.map(lambda d: G[d][1]); sg = np.where(X.side == "CE", 1.0, -1.0)
    X["with_gap"] = gap * sg > 0
    X["filled"] = [bool(G[d][2][: int(b) + 1].min() <= G[d][0]) if G[d][1] > 0 else bool(G[d][2][: int(b) + 1].max() >= G[d][0]) for d, b in zip(X.day, X.b_in)]
    a, b = X[X.with_gap], X[~X.with_gap]
    u = X[X.with_gap & ~X.filled]; r = X[~(X.with_gap & ~X.filled)]
    print(f"{var:16s} {'model' if model else 'REAL '}: {len(X)} trades on {X.day.nunique()} normal days | with the gap n {len(a)} mean {a.ret.mean():+.2f}, against n {len(b)} mean {b.ret.mean():+.2f}, t {tt(a.ret, b.ret):+.2f}"
          f" | with & not filled n {len(u)} mean {u.ret.mean():+.2f}, rest {r.ret.mean():+.2f}, t {tt(u.ret, r.ret):+.2f}")
    X["year"] = X.day.str[:4]
    print("      by year (with - against):", {y: round(float(g.ret[g.with_gap].mean() - g.ret[~g.with_gap].mean()), 2) for y, g in X.groupby("year") if g.with_gap.sum() > 5 and (~g.with_gap).sum() > 5})
