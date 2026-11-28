"""s08: the OUT-OF-SAMPLE set. The real c20_9x class (and its st15 twin) stepped per second through the broker's
1-second futures on a model option chain (built 14 Nov: data/research/hist1s/classes_run.parquet), NORMAL days only,
14 Nov 2025 to 16 Oct 2026: every session BEFORE the recorded window. For each of those pullback trades the trend
items are recomputed at the signal second from the same futures series (feats.trend_feats).

Guard: only days < 2026-10-19 are ever read (parquet filter + per-file assert), so no sealed session is loaded.
Writes out_s08_hist.parquet (in this folder)."""
import json
import time
from common import *
from feats import trend_feats

H = r"D:\ApexOptions\data\research\hist1s"
CUT = "2026-10-19"
N = 22501


def grid(df, day, col):
    out = np.full(N, np.nan)
    t = pd.to_datetime(df.datetime)
    i = ((t - pd.Timestamp(day + " 09:15:00")).dt.total_seconds()).to_numpy().astype(int)
    ok = (i >= 0) & (i < N)
    out[i[ok]] = df[col].to_numpy(float)[ok]
    return out, ok.sum()


def ffill(a):
    idx = np.where(np.isfinite(a), np.arange(N), 0)
    np.maximum.accumulate(idx, out=idx)
    f = a[idx]
    f[~np.maximum.accumulate(np.isfinite(a))] = np.nan
    return f


t0 = time.time()
T = pd.read_parquet(os.path.join(H, "classes_run.parquet"), filters=[("day", "<", CUT)])
T = T[(T.src == "model chain") & T.book.isin(["c20_9x", "c20_9y_st15"])].copy()
assert T.day.max() < CUT
FUTEXP = json.load(open(os.path.join(H, "fut_expiry.json")))
rows, nodata = [], []
cols_seen = None
for day, g in T.groupby("day"):
    assert day < CUT and day not in lab.SEALED
    p = os.path.join(H, f"fut_{FUTEXP.get(day)}_x_0_{day}.parquet")
    if not os.path.exists(p):
        nodata.append(day)
        continue
    df = pd.read_parquet(p)
    if cols_seen is None:
        cols_seen = list(df.columns)
        print("futures file columns:", cols_seen, "rows", len(df))
    px, n_px = grid(df, day, "close")
    P = ffill(px)
    V = None
    if "volume" in df.columns:
        v, _ = grid(df, day, "volume")
        V = np.cumsum(np.where(np.isfinite(v), v, 0.0))          # per-second traded volume -> cumulative
    for _, r in g.iterrows():
        i = int(r.i_in) - 1                                       # the signal second (the fill is one second later)
        d = 1 if r.side == "CE" else -1
        f = trend_feats(P, i, d, V)
        f.update(day=day, book=r.book, i_in=int(r.i_in), side=r.side, ret_pct=float(r.ret), why=r.why, tag=r.tag, peak=float(r.peak),
                 hold_s=int(r.i_out - r.i_in), n_px=int(n_px))
        rows.append(f)
F = pd.DataFrame(rows)
F.to_parquet(os.path.join(HERE, "out_s08_hist.parquet"))
print("sessions", F.day.nunique(), "trades", len(F), "no futures file:", nodata, f"{time.time() - t0:.0f} s")
for b, g in F.groupby("book"):
    ds = g.groupby("day").ret_pct.sum()
    print(b, "trades", len(g), "winners %.0f%%" % (100 * (g.ret_pct > 0).mean()), "mean %.2f" % g.ret_pct.mean(), "sum %.0f" % g.ret_pct.sum(),
          "days", len(ds), "days up", int((ds > 0).sum()))
print(F.drop(columns=["day", "book", "side", "why", "tag"]).describe().T[["count", "mean", "min", "50%", "max"]].round(3).to_string())
