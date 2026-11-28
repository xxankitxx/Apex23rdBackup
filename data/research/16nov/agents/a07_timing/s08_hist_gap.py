"""s08: an INDEPENDENT test of the gap finding on the four-year 1-minute lab (data/research/14nov/work/h1, read-only).

Written BEFORE looking at any result:
  sample      the champion's pullback pattern on 1-minute bars (four_years.parquet, variant "hl": the best match to the
              live family, docs/58), model option, NORMAL days (dte > 0), sessions BEFORE 2026-10-19 only. So none of
              the 13 discovery sessions and none of the six sealed sessions is read (pyarrow filter at read time).
  gap         spot close of the 09:15 bar minus the previous session's last spot close (the engine: first trusted print
              minus yesterday's close).
  with gap    CE on a gap-up day, PE on a gap-down day.   filled = spot closes so far have touched yesterday's close.
  H1          on normal days, trades WITH the gap earn less than trades AGAINST it.
  H2          trades with the gap while it is NOT filled lose money.
  also        real option bars (model False) where there are any; the scaled variant; by calendar year; |gap| >= 20.
"""
import numpy as np, pandas as pd
import pyarrow.parquet as pq
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 400)
W = r"D:\ApexOptions\data\research\14nov\work\h1"
CUT = "2026-10-19"
F = [("day", "<", CUT)]
T = pq.read_table(W + r"\four_years.parquet", filters=F).to_pandas()
S = pq.read_table(W + r"\spot.parquet", filters=F).to_pandas()
print("trades read", len(T), "days", T.day.nunique(), "last day", T.day.max(), "| spot days", S.day.nunique(), "last", S.day.max())
assert T.day.max() < CUT and S.day.max() < CUT
print("variants:", T.groupby(["variant", "model"]).size().to_dict())

S = S.drop_duplicates("ts").sort_values("ts")
S["hm"] = S.ts.str[11:16]
G = {}
prev_close = None
for d, g in S.groupby("day", sort=True):
    g = g[(g.hm >= "09:15") & (g.hm <= "15:29")]
    if len(g) < 300:
        prev_close = float(g.c.iloc[-1]) if len(g) else prev_close
        continue
    t0 = pd.Timestamp(d + " 09:15:00")
    idx = ((pd.to_datetime(g.ts) - t0).dt.total_seconds() // 60).astype(int).to_numpy()
    c = np.full(375, np.nan); c[idx[(idx >= 0) & (idx < 375)]] = g.c.to_numpy(float)[(idx >= 0) & (idx < 375)]
    c = pd.Series(c).ffill().bfill().to_numpy()
    if prev_close is not None:
        G[d] = {"pdc": prev_close, "gap": c[0] - prev_close, "c": c}
    prev_close = float(c[-1])
print("days with a gap value:", len(G))


def enrich(X):
    X = X[X.day.isin(G)].copy()
    gap = X.day.map(lambda d: G[d]["gap"])
    X["gap"] = gap
    sg = np.where(X.side == "CE", 1.0, -1.0)
    X["gap_dir"] = gap * sg
    X["with_gap"] = X.gap_dir > 0
    fl = []
    for d, b, gp in zip(X.day, X.b_in, X.gap):
        c = G[d]["c"][: int(b) + 1]; pdc = G[d]["pdc"]
        fl.append(bool(c.min() <= pdc) if gp > 0 else bool(c.max() >= pdc) if gp < 0 else None)
    X["filled"] = fl
    X["year"] = X.day.str[:4]
    return X


def tt(a, b):
    """Welch t of mean(a) - mean(b)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    if len(a) < 3 or len(b) < 3:
        return np.nan
    return (a.mean() - b.mean()) / np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))


def day_boot(X, mask_a, mask_b, n=4000, seed=7):
    """difference of means with whole DAYS resampled (trades of one day are not independent)."""
    rng = np.random.default_rng(seed)
    days = X.day.unique()
    by = {d: (g.ret[mask_a[g.index]].to_numpy(), g.ret[mask_b[g.index]].to_numpy()) for d, g in X.groupby("day")}
    obs = X.ret[mask_a].mean() - X.ret[mask_b].mean()
    out = []
    for _ in range(n):
        pick = rng.choice(days, len(days))
        a = np.concatenate([by[d][0] for d in pick]); b = np.concatenate([by[d][1] for d in pick])
        if len(a) and len(b):
            out.append(a.mean() - b.mean())
    out = np.array(out)
    return obs, float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5)), float((out >= 0).mean())


def report(X, title):
    print(f"\n===== {title}: {len(X)} trades on {X.day.nunique()} days, mean {X.ret.mean():+.2f} %, winners {100 * (X.ret > 0).mean():.0f} % =====")
    a, b = X[X.with_gap], X[~X.with_gap]
    print(f"H1  with the gap    n {len(a):5d} mean {a.ret.mean():+.2f} win {100 * (a.ret > 0).mean():.0f} %")
    print(f"    against the gap n {len(b):5d} mean {b.ret.mean():+.2f} win {100 * (b.ret > 0).mean():.0f} %   Welch t (with - against) {tt(a.ret, b.ret):+.2f}")
    obs, lo, hi, p = day_boot(X, X.with_gap, ~X.with_gap)
    print(f"    day-bootstrap: diff {obs:+.2f}, 95 % interval [{lo:+.2f}, {hi:+.2f}], share of resamples with diff >= 0: {p:.3f}")
    u = X[X.with_gap & (X.filled == False)]; r = X[~(X.with_gap & (X.filled == False))]
    print(f"H2  with the gap & NOT filled  n {len(u):5d} mean {u.ret.mean():+.2f} win {100 * (u.ret > 0).mean():.0f} %  | all the rest n {len(r)} mean {r.ret.mean():+.2f}  Welch t {tt(u.ret, r.ret):+.2f}")
    m = X.with_gap & (X.filled == False)
    obs, lo, hi, p = day_boot(X, m, ~m)
    print(f"    day-bootstrap: diff {obs:+.2f}, 95 % interval [{lo:+.2f}, {hi:+.2f}], share >= 0: {p:.3f}")
    print("    four cells (with/against x filled):")
    print(X.groupby(["with_gap", "filled"]).ret.agg(n="size", mean="mean", win=lambda s: (s > 0).mean()).round(2).to_string())
    big = X[X.gap.abs() >= 20]
    a, b = big[big.with_gap], big[~big.with_gap]
    print(f"    |gap| >= 20 pts: with n {len(a)} mean {a.ret.mean():+.2f} | against n {len(b)} mean {b.ret.mean():+.2f} | t {tt(a.ret, b.ret):+.2f}")
    print("    by year (mean ret with / against, n):")
    rows = []
    for y, g in X.groupby("year"):
        a, b = g[g.with_gap], g[~g.with_gap]
        u = g[g.with_gap & (g.filled == False)]
        rows.append({"year": y, "n_with": len(a), "mean_with": round(a.ret.mean(), 2), "n_agst": len(b), "mean_agst": round(b.ret.mean(), 2),
                     "diff": round(a.ret.mean() - b.ret.mean(), 2), "n_with_unf": len(u), "mean_with_unf": round(u.ret.mean(), 2)})
    print(pd.DataFrame(rows).to_string(index=False))


N = T[(T.dte > 0)]
for var, model in (("hl", True), ("hl_scaled", True), ("hl", False), ("closes", True)):
    X = enrich(N[(N.variant == var) & (N.model == model)])
    report(X, f"variant {var}, {'model option' if model else 'REAL option bars'}, normal days before {CUT}")

print("\n===== the last quarter before the recorded window (2026-07-01 .. 2026-10-16), variant hl, model =====")
X = enrich(N[(N.variant == "hl") & (N.model) & (N.day >= "2026-07-01")])
a, b = X[X.with_gap], X[~X.with_gap]
print(f"with n {len(a)} mean {a.ret.mean():+.2f} | against n {len(b)} mean {b.ret.mean():+.2f} | t {tt(a.ret, b.ret):+.2f}")
print("by month:")
X["ym"] = X.day.str[:7]
print(X.groupby(["ym", "with_gap"]).ret.agg(n="size", mean="mean").round(2).unstack().to_string())

# the underlying itself, no trade model at all: the move from a fixed clock to 15:15 in the direction of the gap
print("\n===== the underlying alone, normal AND expiry days before the window: spot move in the direction of the gap =====")
rows = []
for d, v in G.items():
    c, gap, pdc = v["c"], v["gap"], v["pdc"]
    if abs(gap) < 1e-9:
        continue
    s = np.sign(gap)
    for b, nm in ((45, "10:00"), (105, "11:00"), (165, "12:00"), (225, "13:00")):
        filled = (c[: b + 1].min() <= pdc) if gap > 0 else (c[: b + 1].max() >= pdc)
        rows.append({"day": d, "at": nm, "gap": gap, "filled": bool(filled), "fwd30": s * (c[b + 30] - c[b]), "fwd_close": s * (c[360] - c[b])})
U = pd.DataFrame(rows)
print("all days, by clock (points in the direction of the gap; t-stat of the mean):")
g = U.groupby(["at", "filled"]).agg(n=("fwd30", "size"), fwd30=("fwd30", "mean"), t30=("fwd30", lambda s: s.mean() / (s.std(ddof=1) / np.sqrt(len(s)))),
                                    fwd_close=("fwd_close", "mean"), tclose=("fwd_close", lambda s: s.mean() / (s.std(ddof=1) / np.sqrt(len(s)))))
print(g.round(2).to_string())
big = U[U.gap.abs() >= 20]
g = big.groupby(["at", "filled"]).agg(n=("fwd30", "size"), fwd30=("fwd30", "mean"), t30=("fwd30", lambda s: s.mean() / (s.std(ddof=1) / np.sqrt(len(s)))),
                                      fwd_close=("fwd_close", "mean"), tclose=("fwd_close", lambda s: s.mean() / (s.std(ddof=1) / np.sqrt(len(s)))))
print("|gap| >= 20 pts:"); print(g.round(2).to_string())
