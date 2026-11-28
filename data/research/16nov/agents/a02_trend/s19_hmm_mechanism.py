"""s19: what is behind the hmm lead? The hidden-regime states are volatility levels of the 1-minute bars (state 0
quietest .. 3 wildest); hmm_p is how sure the filter is. Two checks:
 (a) in sample: is `hmm_p < 0.8` only a clock effect (quiet midday)? is it the volatility level (atr1_15, the mean
     1-minute range of the last 15 minutes)?
 (b) out of sample: the mean 1-minute range of the last 15 minutes at the trigger (futures), and the replayed state,
     against the pullback trades' returns. Only days < 2026-10-19 are read from the history."""
import json
from histlib import *
from feats import ffill

H = r"D:\ApexOptions\data\research\hist1s"
N = 22501
df = load()
y = book(df, "c20_9y")
yn = y[~y.expiry_day.astype(bool)].copy()
yn["low"] = yn.w_hmm_p < 0.8
yn["late"] = yn.w_mins_open >= 105
print("(a) discovery, c20_9y normal-day pullbacks: hmm_p < 0.8 against the clock (11:00 = minute 105)")
print(yn.groupby(["late", "low"]).ret_pct.agg(n="size", winners=lambda v: int((v > 0).sum()), sum="sum", mean="mean").round(1).to_string())
for c in ("w_atr1_15", "w_rv15_spot", "w_rv5", "w_speed15", "w_range15"):
    if c in yn.columns:
        x = num(yn[c])
        ok = x.notna()
        print(f"   {c}: n {int(ok.sum())}; median when hmm_p<0.8: {x[yn.low & ok].median():.2f}, otherwise {x[~yn.low & ok].median():.2f}; "
              f"rank corr with hmm_p {x[ok].rank().corr(yn.w_hmm_p[ok].rank()):+.2f}, with the return {x[ok].rank().corr(yn.ret_pct[ok].rank()):+.2f}")
x = num(yn.w_atr1_15)
print("   atr1_15 thirds (mean return):", [round(float(yn.ret_pct[(x.rank(pct=True) > a) & (x.rank(pct=True) <= b)].mean()), 2) for a, b in ((0, 1 / 3), (1 / 3, 2 / 3), (2 / 3, 1))],
      "n with a value", int(x.notna().sum()))

T = pd.read_parquet(os.path.join(HERE, "out_s08_hist.parquet"))
T = T[T.book == "c20_9x"].copy()
assert T.day.max() < "2026-10-19"
hm = pd.read_parquet(os.path.join(HERE, "out_s12_hist_hmm.parquet"))
T = T.merge(hm[hm.book == "c20_9x"][["day", "i_in", "hmm_state", "hmm_p"]], on=["day", "i_in"], how="left")
FUTEXP = json.load(open(os.path.join(H, "fut_expiry.json")))
atr = {}
for day, g in T.groupby("day"):
    assert day < "2026-10-19" and day not in lab.SEALED
    d0 = pd.read_parquet(os.path.join(H, f"fut_{FUTEXP[day]}_x_0_{day}.parquet"), columns=["datetime", "close"])
    ii = ((pd.to_datetime(d0.datetime) - pd.Timestamp(day + " 09:15:00")).dt.total_seconds()).to_numpy().astype(int)
    ok = (ii >= 0) & (ii < N)
    px = np.full(N, np.nan)
    px[ii[ok]] = d0.close.to_numpy(float)[ok]
    P = ffill(px)
    for idx, r in g.iterrows():
        i = int(r.i_in) - 1
        if i - 900 < 0 or not np.isfinite(P[i - 900]):
            atr[idx] = np.nan
            continue
        w = P[i - 900 + 1:i + 1].reshape(15, 60)
        atr[idx] = float((w.max(1) - w.min(1)).mean())
T["atr1_15"] = pd.Series(atr)
T = T.sort_values(["day", "i_in"]).reset_index(drop=True)
days = sorted(T.day.unique())
T["half"] = np.where(T.day < days[len(days) // 2], 1, 2)
T.to_parquet(os.path.join(HERE, "out_s19_hist_vol.parquet"))
print("\n(b) out of sample, c20_9x pullbacks: the mean 1-minute range of the last 15 minutes at the trigger (futures points)")
x = T.atr1_15
q = x.rank(pct=True)
for a, b in ((0, .2), (.2, .4), (.4, .6), (.6, .8), (.8, 1.0)):
    m = (q > a) & (q <= b)
    z = T[m]
    print(f"   fifth {a:.1f}-{b:.1f}: atr {z.atr1_15.min():5.1f}..{z.atr1_15.max():5.1f}  n {len(z):3d}  winners {100 * (z.ret_pct > 0).mean():3.0f}%  mean {z.ret_pct.mean():+5.2f} "
          f"| half 1 {z[z.half == 1].ret_pct.mean():+5.2f} ({int((z.half == 1).sum())}), half 2 {z[z.half == 2].ret_pct.mean():+5.2f} ({int((z.half == 2).sum())})")
for Tq in (0.2, 0.33, 0.5):
    th = float(x.quantile(Tq))
    a = line(T, (x < th).to_numpy())
    print(f"   atr1_15 < {th:.1f} (lowest {int(100 * Tq)} %): n {a['n']} on {a['days']}d, winners {a['win']:.2f}, mean {a['mean']:+.2f} (kept {a['kept_mean']:+.2f}), sum {a['sum']:+.1f}, "
          f"p {a['p_diff']:.3f}, halves {a['h1_mean']:+.2f} vs {a['h1_kept']:+.2f}, {a['h2_mean']:+.2f} vs {a['h2_kept']:+.2f}")
a = line(T, (T.hmm_state <= 1).to_numpy())
print(f"   replayed hmm_state <= 1 (the two quiet states): n {a['n']} on {a['days']}d, winners {a['win']:.2f}, mean {a['mean']:+.2f} (kept {a['kept_mean']:+.2f}), sum {a['sum']:+.1f}, "
      f"p {a['p_diff']:.3f}, halves {a['h1_mean']:+.2f} vs {a['h1_kept']:+.2f}, {a['h2_mean']:+.2f} vs {a['h2_kept']:+.2f}")
print("   rank correlation of the replayed state with atr1_15: %+.2f" % T.hmm_state.rank().corr(T.atr1_15.rank()))
