"""univariate scan on the found table: per feature decile, the mean default-ladder result of a CE and a PE bought at
that minute, normal and expiry days separately, and the two halves of the found split (May-Jul, Aug-Oct) to see
whether a slope holds. Rows overlap in time (one label spans up to 90 minutes), so this is a map, not a test."""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
T = pd.read_parquet(os.path.join(HERE, "tab_found.parquet"))
T["em"] = T.em.astype(float)
for c in ("cwd", "pwd", "mpd", "x_mom300", "x_mom900", "x_mom1200", "x_mom1800", "x_mom3600"):
    T[c + "_z"] = T[c] / T.em
T["half"] = np.where(T.day < "2026-08-01", "A", "B")
# day-normalised OI flows (z against the day's own spread of that flow up to now would need care: use raw fractions)
FE = ["nf5", "nf15", "nf30", "nf60", "ca15", "pb15", "cu15", "pu15", "tf15", "ca30", "pb30", "tf30", "tf60", "pcr", "dpcr15", "dpcr30",
      "dpcr60", "dpcr_d", "pos", "dkc15", "dkp15", "dkc30", "dkp30", "cwd_z", "pwd_z", "cws", "pws", "dcw15", "dpw15", "mpd_z",
      "o_skew", "x_mom1200_z", "x_mom3600_z"]
q = 10
for typ, g in (("normal", T[~T.exp]), ("expiry", T[T.exp])):
    print(f"\n===== {typ}: rows {len(g)} days {g.day.nunique()}  base CE {g.y_CE.mean():.2f} PE {g.y_PE.mean():.2f}")
    res = []
    for f in FE:
        x = g[f]
        ok = x.notna() & g.y_CE.notna() & g.y_PE.notna()
        if ok.sum() < 500:
            continue
        b = pd.qcut(x[ok].rank(method="first"), q, labels=False)
        h = g[ok].assign(b=b)
        tab = h.groupby("b").agg(CE=("y_CE", "mean"), PE=("y_PE", "mean"))
        d = (tab.CE - tab.PE).to_numpy()
        slope = np.corrcoef(np.arange(q), d)[0, 1]
        # halves
        sl = {}
        for hf, hh in h.groupby("half"):
            t2 = hh.groupby("b").agg(CE=("y_CE", "mean"), PE=("y_PE", "mean"))
            dd = (t2.CE - t2.PE).reindex(range(q)).to_numpy()
            sl[hf] = np.corrcoef(np.arange(q), np.nan_to_num(dd))[0, 1]
        top = max(tab.CE.iloc[-1], tab.PE.iloc[-1], tab.CE.iloc[0], tab.PE.iloc[0])
        res.append((f, round(slope, 2), round(sl.get("A", np.nan), 2), round(sl.get("B", np.nan), 2),
                    " ".join(f"{v:+.1f}" for v in tab.CE), " ".join(f"{v:+.1f}" for v in tab.PE)))
    for r in sorted(res, key=lambda r: -abs(r[1])):
        print(f"{r[0]:12s} slope {r[1]:+.2f} A {r[2]:+.2f} B {r[3]:+.2f}\n   CE {r[4]}\n   PE {r[5]}")
