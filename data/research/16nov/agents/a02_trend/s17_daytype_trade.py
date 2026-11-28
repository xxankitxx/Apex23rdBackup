"""s17: the two day-type hints of s14 asked at the trade level (the photograph at the trigger is causal):
 (a) a narrow day so far (the day's range at the trigger is small);
 (b) a one-way day so far, traded against (the day's net move from the open is a large share of its range and the
     trade points the other way).
Out of sample (c20_9x, 135 normal sessions before the window) and on the discovery sessions (c20_9y normal days)."""
from histlib import *

F = hist("c20_9x")
df = load()
y = book(df, "c20_9y")
yn = y[~y.expiry_day.astype(bool)].reset_index(drop=True)
ye = y[y.expiry_day.astype(bool)].reset_index(drop=True)
r = F.ret_pct.to_numpy(float)
INF = float("inf")


def bins(g, x, edges, label):
    rr = g.ret_pct.to_numpy(float)
    print(f"  {label}:")
    for a, b in zip(edges[:-1], edges[1:]):
        m = (x > a) & (x <= b)
        if m.sum():
            print(f"    ({a:>6}, {b:>6}]  n {int(m.sum()):3d}  winners {100 * (rr[m] > 0).mean():3.0f}%  mean {rr[m].mean():+6.2f}  sum {rr[m].sum():+7.1f}  days {g.day[m].nunique()}")


print("=== (a) the day's range so far at the trigger (points) ===")
bins(F, num(F.w_range_now).to_numpy(float), [-INF, 100, 125, 150, 175, 200, 250, 300, INF], "OUT OF SAMPLE c20_9x")
bins(yn, num(yn.w_range_now).to_numpy(float), [-INF, 100, 125, 150, 175, 200, 250, 300, INF], "discovery c20_9y normal days (photograph: w_range_now, spot)")
for T in (100, 110, 125, 140, 150, 175):
    a = line(F, num(F.w_range_now).to_numpy(float) < T)
    x = num(yn.w_range_now).to_numpy(float) < T
    rr = yn.ret_pct.to_numpy(float)
    print(f"  range_now < {T}: OOS n {a['n']:3d} on {a['days']:3d}d win {a['win']:.2f} mean {a['mean']:+5.2f} (kept {a['kept_mean']:+5.2f}) sum {a['sum']:+7.1f} p {a['p_diff']:.3f} "
          f"halves {a['h1_mean']:+.2f} vs {a['h1_kept']:+.2f}, {a['h2_mean']:+.2f} vs {a['h2_kept']:+.2f} | discovery {int(x.sum())} ({int((rr[x] > 0).sum())}W) sum {rr[x].sum():+.1f} on {yn.day[x].nunique()}d")
# the range relative to the time of day: range / sqrt(minutes since the open) (a narrow day at 10:00 and at 14:00 are different numbers)
for g, nm in ((F, "OUT OF SAMPLE"), (yn, "discovery")):
    x = num(g.w_range_now).to_numpy(float) / np.sqrt(num(g.w_mins_open).to_numpy(float))
    bins(g, x, [-INF, 9, 11, 13, 15, 18, 22, INF], f"{nm}: range_now / sqrt(mins_open)")
if "w_range_vs_norm" in yn.columns:
    x = num(yn.w_range_vs_norm).to_numpy(float)
    print("  discovery w_range_vs_norm available on", int(np.isfinite(x).sum()), "of", len(yn))
    bins(yn, x, [-INF, 0.6, 0.8, 1.0, 1.3, INF], "discovery c20_9y normal days: w_range_vs_norm")

print("\n=== (b) the day's net move as a share of its range, signed by the trade (day_move_share) ===")
edges = [-INF, -0.6, -0.4, -0.2, 0, 0.2, 0.4, 0.6, INF]
bins(F, num(F.w_day_move_share).to_numpy(float), edges, "OUT OF SAMPLE c20_9x")
bins(yn, num(yn.w_day_move_share).to_numpy(float), edges, "discovery c20_9y normal days")
bins(ye, num(ye.w_day_move_share).to_numpy(float), edges, "discovery c20_9y expiry days")
for T in (-0.3, -0.4, -0.5, -0.6, -0.7):
    a = line(F, num(F.w_day_move_share).to_numpy(float) < T)
    x = num(yn.w_day_move_share).to_numpy(float) < T
    rr = yn.ret_pct.to_numpy(float)
    print(f"  day_move_share < {T}: OOS n {a['n']:3d} on {a['days']:3d}d win {a['win']:.2f} mean {a['mean']:+5.2f} (kept {a['kept_mean']:+5.2f}) sum {a['sum']:+7.1f} p {a['p_diff']:.3f} "
          f"halves {a['h1_mean']:+.2f} vs {a['h1_kept']:+.2f}, {a['h2_mean']:+.2f} vs {a['h2_kept']:+.2f} | discovery {int(x.sum())} ({int((rr[x] > 0).sum())}W) sum {rr[x].sum():+.1f}")
