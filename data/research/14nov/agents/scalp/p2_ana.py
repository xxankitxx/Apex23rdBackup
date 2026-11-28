import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
import numpy as np, pandas as pd
E = pd.read_parquet(os.path.join(HERE, "p2_events.parquet"))
days = sorted(E.day.unique()); h1 = set(d for d in days if d < "2026-08-01")
E["half"] = np.where(E.day.isin(h1), 1, 2)
def cl(s, d):
    g = s.groupby(d).mean()
    if len(g) < 5 or g.std() == 0: return np.nan, np.nan, len(g)
    return g.mean(), g.mean() / (g.std(ddof=1) / np.sqrt(len(g))), len(g)
def tab(df, by, title, minn=60):
    print("\n==", title)
    out = []
    for key, g in df.groupby(by):
        if len(g) < minn: continue
        row = dict(key=key if isinstance(key, str) else "|".join(map(str, key)), n=len(g), nd=g.day.nunique())
        for h in ("F180", "F300", "F600", "F900"):
            m, t, _ = cl(g[h], g.day); row[h] = round(m, 2); row["t" + h[1:]] = round(t, 2)
        for hf in (1, 2):
            gg = g[g.half == hf]; m, t, _ = cl(gg["F300"], gg.day); row[f"H{hf}_300"] = round(m, 2) if m == m else np.nan
        out.append(row)
    R = pd.DataFrame(out)
    with pd.option_context("display.width", 250, "display.max_rows", 500):
        print(R.to_string(index=False))
for ex in (False, True):
    sub = E[E.exp == ex]
    tab(sub, "fam", f"{'EXPIRY' if ex else 'NORMAL'} all day (+ = momentum, - = fade), em %")
for ex in (False, True):
    sub = E[(E.exp == ex) & E.fam.isin(["mv120_z2.0", "mv300_z2.0", "mv600_z2.0", "dev300_z1.5", "dev900_z1.5", "newx900", "exh180_z2.0", "mv60_z2.0"])]
    tab(sub, ["fam", "tod"], f"{'EXPIRY' if ex else 'NORMAL'} by time of day", minn=30)
