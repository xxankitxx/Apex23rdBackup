"""s10: read s09's out-of-sample fade trades (473 per-second sessions, 14 Nov 2024 to 16 Oct 2026, futures points).
ONE pre-stated question: does the frozen ctl_mr fade make money while range mode is ON, and more than while it is OFF?
Secondary (the second-best cell of s06): the day's efficiency below 0.10.
One price series: the broker's last traded price each second, for the signal and for the fills. (A first attempt to
stand in for the quote mid with a 3- or 5-second mean was thrown away: filled at the smoothed price it invents a profit,
filled at the raw price the later signal loses 0.6 to 1.3 points a trade on the calibration day. See s12 and s23.)
s12/s14: this replica is a ROUGH copy of the engine. Its level is not to be trusted to better than about 0.6 point;
the ON-against-OFF contrast is what it can speak to.
A fade trade moves the option about 0.6 x the future's points; the option's spread is about 0.35 premium points and
charges about 0.25 % of a ~170 premium, so the future must give about +0.6 points a trade to pay the spread and about
+1.3 to pay spread and charges. Day-clustered t: mean of day sums / its standard error."""
import glob
import os
import numpy as np
import pandas as pd

OUT = r"D:\ApexOptions\data\research\16nov\agents\a14_gen2"
pd.set_option("display.width", 220); pd.set_option("display.max_rows", 200)


def line(g, label):
    ds = g.groupby("day").pts.sum()
    t = ds.mean() / (ds.std(ddof=1) / np.sqrt(len(ds))) if len(ds) > 2 and ds.std() > 0 else np.nan
    return {"cell": label, "trades": len(g), "days": len(ds), "mean_pts": g.pts.mean(), "win": (g.pts > 0).mean(), "sum_pts": g.pts.sum(),
            "days_up": int((ds > 0).sum()), "days_dn": int((ds < 0).sum()), "t_day": t}


def read(pattern, title):
    fs = [f for f in sorted(glob.glob(os.path.join(OUT, pattern))) if "all" not in os.path.basename(f)]
    d = pd.concat([pd.read_parquet(f) for f in fs], ignore_index=True).drop_duplicates(["day", "i_in"])
    assert d.day.max() < "2026-10-19"
    print("\n" + "=" * 100 + "\n" + title)
    print("sessions", d.day.nunique(), "from", d.day.min(), "to", d.day.max(), " trades", len(d), " a day", round(len(d) / d.day.nunique(), 1))
    print("exits:", d.why.value_counts().to_dict(), " median hold s", int((d.i_out - d.i_in).median()))
    d["sod"] = d.i_in + 9 * 3600 + 15 * 60
    d["half"] = np.where(d.day < "2025-11-01", "A 2024-11..2025-10", "B 2025-11..2026-10")
    d["q"] = d.day.str.slice(0, 4) + "Q" + ((d.day.str.slice(5, 7).astype(int) - 1) // 3 + 1).astype(str)
    rows = [line(d, "all trades"), line(d[d.rm], "range mode ON"), line(d[~d.rm], "range mode OFF"),
            line(d[d.er_day < 0.10], "er_day < 0.10"), line(d[d.er_day >= 0.10], "er_day >= 0.10"),
            line(d[d.rm & (d.er_day < 0.10)], "ON and er_day < 0.10"),
            line(d[d.sod >= 13.5 * 3600], "after 13:30"), line(d[d.sod < 13.5 * 3600], "before 13:30")]
    print(pd.DataFrame(rows).round(3).to_string(index=False))
    print("\nby half:")
    rows = []
    for h, g in d.groupby("half"):
        for lab, gg in (("ON", g[g.rm]), ("OFF", g[~g.rm]), ("er<0.10", g[g.er_day < 0.10]), ("er>=0.10", g[g.er_day >= 0.10])):
            rows.append(dict(line(gg, lab), half=h))
    print(pd.DataFrame(rows).round(3).to_string(index=False))
    print("\nby quarter, range mode ON / OFF (mean futures points a trade, trades):")
    qq = d.groupby(["q", "rm"]).pts.agg(["mean", "size"]).unstack()
    qq.columns = [f"{a}_{'ON' if b else 'OFF'}" for a, b in qq.columns]
    qq["on_minus_off"] = qq["mean_ON"] - qq["mean_OFF"]
    print(qq.round(3).to_string())
    print("quarters where ON beat OFF:", int((qq.on_minus_off > 0).sum()), "of", len(qq), "; quarters where ON was above +0.6:",
          int((qq.mean_ON > 0.6).sum()), "; above 0:", int((qq.mean_ON > 0).sum()))
    pv = d.pivot_table(index="day", columns="rm", values="pts", aggfunc="mean").dropna()
    df_ = pv[True] - pv[False]
    print(f"\ndays with both kinds of trade: {len(pv)}; mean of (ON mean - OFF mean) {df_.mean():+.3f} pts, "
          f"t {df_.mean() / (df_.std(ddof=1) / np.sqrt(len(df_))):+.2f}, ON better on {int((df_ > 0).sum())} of {len(df_)} days")
    last = sorted(d.day.unique())[-60:]
    g = d[d.day.isin(last)]
    print("\nthe last 60 of these sessions, just before the discovery window (", last[0], "to", last[-1], "):")
    print(pd.DataFrame([line(g[g.rm], "ON"), line(g[~g.rm], "OFF")]).round(3).to_string(index=False))
    # how often would 10 consecutive range-mode days look as good as the discovery window (>= 8 of 10 days up, mean >= +1.0)?
    on = d[d.rm]
    ds = on.groupby("day").agg(s=("pts", "sum"), n=("pts", "size"))
    ds = ds[ds.n >= 5]
    k = 10
    good = tot = 0
    for i in range(0, len(ds) - k + 1):
        w = ds.iloc[i:i + k]
        tot += 1
        good += ((w.s > 0).sum() >= 8) and (w.s.sum() / w.n.sum() >= 1.0)
    print(f"\nwindows of {k} consecutive range-mode days (>= 5 fade trades each): {tot}; as good as the discovery window's futures "
          f"record (>= 8 of 10 days up AND mean >= +1.0 pt a trade): {good}")
    return d


d0 = read("o_hist_[0-9]*.parquet", "LAST TRADED PRICE, every session")
d0.to_parquet(os.path.join(OUT, "o_hist_all.parquet"), index=False)
