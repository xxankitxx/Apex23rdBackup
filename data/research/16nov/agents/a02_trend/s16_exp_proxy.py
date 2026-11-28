"""s16: an out-of-sample PROXY for the expiry-day breakout entry. No clean option-priced set exists for expiry days
(the 14 Nov real-class expiry runs carry a known theta-unit defect and must not be quoted), so this asks a narrower
question of the futures alone: on expiry sessions BEFORE the window, when the family's breakout signal fires (the
smoothed future makes a new 10-minute extreme with >= 20 points in 150 s, apex/engine/council/c20_08 EXP;
data/research/14nov/work/lab1s.sig_exp), how many FUTURES POINTS does the trade's own forward exit capture
(25-point trail from the best, 15-minute clock, one position at a time, 60 s cool-down)? And does the trend state at
the signal separate the good breakouts from the bad?

This is the entry's direction and follow-through only: no premium, no -15 % stop, no IV vetoes. Points, not rupees.
Expiry days are taken from the day column of hist1s/expiry_class.parquet (its results are NOT read).
Only days < 2026-10-19 are read."""
import json
from histlib import *
from feats import trend_feats, ffill

H = r"D:\ApexOptions\data\research\hist1s"
CUT = "2026-10-19"
N = 22501
W, L, VMIN, GAP = 600, 150, 20.0, 60
TRAIL, HOLD, COOL, T0, T1 = 25.0, 900, 60, 60, 325 * 60


def ema(x, tau):
    out = np.empty(len(x))
    a = 1.0 / tau
    prev = np.nan
    for i, v in enumerate(x):
        if v == v:
            prev = v if prev != prev else prev + a * (v - prev)
        out[i] = prev
    return out


def signals(fs):
    s = pd.Series(fs).shift(1)
    hi = s.rolling(W, min_periods=max(2, W // 4)).max().to_numpy()
    lo = s.rolling(W, min_periods=max(2, W // 4)).min().to_numpy()
    mom = np.full(N, np.nan)
    mom[L:] = fs[L:] - fs[:-L]
    with np.errstate(invalid="ignore"):
        up = (fs > hi) & (mom >= VMIN)
        dn = (fs < lo) & (-mom >= VMIN)
    out = []
    for sg, m in ((1, up), (-1, dn)):
        last = -10 ** 9
        for i in np.flatnonzero(m & ~np.r_[False, m[:-1]]):
            if i - last >= GAP:
                out.append((int(i), sg))
                last = i
    return sorted(out)


def exit_points(fs, i, d):
    """forward trail of TRAIL points from the best since entry, or the clock; returns (points, seconds, peak points)."""
    e = fs[i + 1] if i + 1 < N else fs[i]
    best = e
    for j in range(i + 1, min(N - 1, i + 1 + HOLD) + 1):
        f = fs[j]
        if (f - best) * d > 0:
            best = f
        if (best - f) * d >= TRAIL:
            return (f - e) * d, j - i, (best - e) * d
    j = min(N - 1, i + 1 + HOLD)
    return (fs[j] - e) * d, j - i, (best - e) * d


days = sorted(pd.read_parquet(os.path.join(H, "expiry_class.parquet"), columns=["day"], filters=[("day", "<", CUT)]).day.unique())
FUTEXP = json.load(open(os.path.join(H, "fut_expiry.json")))
rows = []
for day in days:
    assert day < CUT and day not in lab.SEALED
    p = os.path.join(H, f"fut_{FUTEXP.get(day)}_x_0_{day}.parquet")
    if not os.path.exists(p):
        continue
    d0 = pd.read_parquet(p, columns=["datetime", "close", "volume"])
    ii = ((pd.to_datetime(d0.datetime) - pd.Timestamp(day + " 09:15:00")).dt.total_seconds()).to_numpy().astype(int)
    ok = (ii >= 0) & (ii < N)
    if ok.sum() < 3000:
        continue
    px, v = np.full(N, np.nan), np.zeros(N)
    px[ii[ok]] = d0.close.to_numpy(float)[ok]
    v[ii[ok]] = d0.volume.to_numpy(float)[ok]
    P, V = ffill(px), np.cumsum(v)
    fs = ema(P, 5.0)
    free = T0
    for i, d in signals(fs):
        if i < free or i < T0 or i > T1:
            continue
        pts, hold, peak = exit_points(fs, i, d)
        f = trend_feats(P, i, d, V)
        f.update(day=day, i_in=i, side="CE" if d > 0 else "PE", ret_pct=pts, hold_s=hold, peak=peak)
        rows.append(f)
        free = i + hold + COOL
X = pd.DataFrame(rows)
X.to_parquet(os.path.join(HERE, "out_s16_exp_proxy.parquet"))
X = X.rename(columns={c: "w_" + c for c in HITEMS if c in X.columns})
X["expiry_day"] = True
ds = sorted(X.day.unique())
X["half"] = np.where(X.day < ds[len(ds) // 2], 1, 2)
r = X.ret_pct.to_numpy(float)
print(f"expiry sessions before the window: {len(ds)} ({ds[0]} to {ds[-1]}); breakout signals taken one at a time: {len(X)} "
      f"({len(X) / len(ds):.1f} a day); futures points captured: mean {r.mean():+.2f}, median {np.median(r):+.2f}, winners {100 * (r > 0).mean():.0f}%, "
      f"sum {r.sum():+.0f}; days up {int((X.groupby('day').ret_pct.sum() > 0).sum())}/{len(ds)}")
print("(for scale: on the 4 recorded expiry sessions c20_9y took 56 trades, 59 % winners)")


def col(it):
    return num(X["w_" + it]).to_numpy(float) if "w_" + it in X.columns else np.full(len(X), np.nan)


with np.errstate(invalid="ignore"):
    tests = [("X1 pos_dir > 0.96 (breakout at the day's extreme)", col("pos_dir") > 0.96),
             ("   pos_dir > 0.9", col("pos_dir") > 0.9),
             ("X4 give < 0.05 (nothing given back)", col("give") < 0.05),
             ("X3 regime_ext_pct > 94 (VWAP stretch at its day's top)", col("regime_ext_pct") > 94),
             ("   vwap_z > 2.3", col("vwap_z") > 2.3),
             ("X5 er_day > 0.09 (trending day)", col("er_day") > 0.09),
             ("   er_day > 0.15", col("er_day") > 0.15),
             ("X6 with_share30 < 0.47", col("with_share30") < 0.47),
             ("   vwap_cross_n low third", col("vwap_cross_n") < np.nanquantile(col("vwap_cross_n"), 1 / 3)),
             ("   imp_depth < 0.53", col("imp_depth") < 0.53),
             ("   ma20_slope < 0 (20-min average sloping against)", col("ma20_slope") < 0),
             ("   vwap_ext < -26 (far on the wrong side of VWAP)", col("vwap_ext") < -26),
             ("   vwap_side_with == False", col("vwap_side_with") == 0),
             ("   day_move_share < 0 (against the day's move)", col("day_move_share") < 0),
             ("   dir60 == -1", col("dir60") == -1),
             ("   reversals60 > 30", col("reversals60") > 30),
             ("   er60 < 0.05", col("er60") < 0.05),
             ("   mins_open < 60", col("mins_open") < 60),
             ("   mins_open > 255 (after 13:30)", col("mins_open") > 255)]
print("\nveto asked of the proxy (points; 'p' = day-clustered bootstrap that the blocked are not worse than the kept):")
out = []
for name, m in tests:
    a = line(X, np.nan_to_num(m).astype(bool), name)
    out.append(a)
    print(f"  {name:55s} n {a['n']:3d} on {a['days']:2d}d  winners {a['win']:.2f} (kept {a['kept_win']:.2f})  mean {a['mean']:+6.2f} (kept {a['kept_mean']:+6.2f})  sum {a['sum']:+7.1f}  "
          f"p {a['p_diff']:.3f} | halves {a['h1_mean']:+.2f} vs {a['h1_kept']:+.2f}, {a['h2_mean']:+.2f} vs {a['h2_kept']:+.2f}")
pd.DataFrame(out).to_csv(os.path.join(HERE, "out_s16_exp_proxy.csv"), index=False)
print("\npos_dir bins (points):")
x = col("pos_dir")
for a_, b_ in ((0, .2), (.2, .4), (.4, .6), (.6, .8), (.8, .9), (.9, .96), (.96, 1.01)):
    m = (x > a_) & (x <= b_)
    if m.sum():
        print(f"   ({a_:.2f}, {b_:.2f}]  n {int(m.sum()):3d}  winners {100 * (r[m] > 0).mean():3.0f}%  mean {r[m].mean():+6.2f}")
print("er_day bins (points):")
x = col("er_day")
for a_, b_ in ((0, .03), (.03, .06), (.06, .09), (.09, .15), (.15, .25), (.25, 1)):
    m = (x > a_) & (x <= b_)
    if m.sum():
        print(f"   ({a_:.2f}, {b_:.2f}]  n {int(m.sum()):3d}  winners {100 * (r[m] > 0).mean():3.0f}%  mean {r[m].mean():+6.2f}")
