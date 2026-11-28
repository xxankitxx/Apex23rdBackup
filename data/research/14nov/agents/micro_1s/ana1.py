"""micro_1s ana1 (found only): conditional option returns by micro-feature bin, momentum vs fade, day-clustered."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
import numpy as np, pandas as pd
T = pd.read_parquet(os.path.join(HERE, "grid_found.parquet"))
T["mon"] = T.day.str[:7]
T["nhl300"] = T.nh300 - T.nl300; T["nhl900"] = T.nh900 - T.nl900; T["bars"] = T.bars_up - T.bars_dn


def cl(y, days):
    """mean, day-clustered t, n, hit, months positive."""
    ok = np.isfinite(y)
    y = y[ok]; days = days[ok]
    if len(y) < 30:
        return None
    s = pd.Series(y).groupby(days.values if hasattr(days, "values") else days).mean()
    t = s.mean() / (s.std(ddof=1) / np.sqrt(len(s))) if len(s) > 2 and s.std() > 0 else np.nan
    return dict(n=len(y), nd=len(s), mean=y.mean(), t=t, hit=100 * (y > 0).mean())


def table(df, feat, lad, qs=(0.5, 0.8, 0.9, 0.95, 0.98)):
    s = df[feat].to_numpy(); a = np.abs(s)
    yc, yp = df[f"y_CE_{lad}"].to_numpy(), df[f"y_PE_{lad}"].to_numpy()
    mom = np.where(s > 0, yc, yp); fade = np.where(s > 0, yp, yc)
    rows = []
    fin = np.isfinite(a)
    for q in qs:
        th = np.nanquantile(a, q)
        m = fin & (a >= th)
        for nm, y in (("mom", mom), ("fade", fade)):
            r = cl(y[m], df.day[m])
            if r:
                rows.append(f"{feat:>8} q{q:.2f} |x|>={th:7.2f} {nm:4}  n {r['n']:5} d {r['nd']:3}  mean {r['mean']:+6.2f}  t {r['t']:+5.2f}  hit {r['hit']:4.1f}")
    return rows


for typ, df in (("NORMAL", T[T.exp == 0]), ("EXPIRY", T[T.exp == 1])):
    for lad in (("def", "short") if typ == "NORMAL" else ("def",)):
        print(f"\n===== {typ} ladder {lad}: base CE {np.nanmean(df[f'y_CE_{lad}']):+.2f}  PE {np.nanmean(df[f'y_PE_{lad}']):+.2f}")
        for f in ("v15", "v30", "v60", "v120", "v300", "zl60", "zl300", "acc60", "nhl300", "nhl900", "bars", "m20", "m60"):
            for line in table(df, f, lad):
                print(line)
