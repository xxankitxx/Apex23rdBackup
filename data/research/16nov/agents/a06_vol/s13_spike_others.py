"""s13: by-product for the agents who look at ADMITTING other books. In s07 the worst volatility state for the books of
other families was a straddle that is spiking (strad_excess high, strad_chg5 high): 'buying after the price of
volatility has already jumped'. Per family and per day, with natural thresholds."""
import numpy as np
import pandas as pd
from common import slim

pd.set_option("display.width", 250); pd.set_option("display.max_rows", 600)
df = slim()
df = df[~df.family.isin(["account", "raw", "apex"])].reset_index(drop=True)
df["dm"] = df.ret_pct - df.groupby(["book", "day"]).ret_pct.transform("mean")
ex = df.w_strad_excess.astype(float)
st = df.w_strad_state
CONDS = [("strad_excess > 5", (ex > 5).fillna(False)), ("strad_excess > 10", (ex > 10).fillna(False)),
         ("strad_state is SPIKE CE / SPIKE PE", st.isin(["SPIKE CE", "SPIKE PE"])), ("strad_chg5 > 5", (df.w_strad_chg5.astype(float) > 5).fillna(False))]
print("strad_state values:", df.w_strad_state.value_counts(dropna=False).to_dict())
for nm, m in CONDS:
    m = m.to_numpy().astype(bool)
    print(f"\n=== {nm}: {int(m.sum())} of {len(df)} trades")
    rows = []
    for fam, g in df.groupby("family"):
        mm = m[g.index]
        if mm.sum() < 25:
            continue
        a, b = g[mm], g[~mm]
        dd = [(x.dm[m[x.index]].mean() - x.dm[~m[x.index]].mean()) for _, x in g.groupby("day") if m[x.index].sum() >= 5 and (~m[x.index]).sum() >= 5]
        dd = np.array(dd)
        rows.append(dict(family=fam, n_true=len(a), ret_true=round(a.ret_pct.mean(), 2), win_true=round((a.ret_pct > 0).mean(), 2), ret_false=round(b.ret_pct.mean(), 2),
                         win_false=round((b.ret_pct > 0).mean(), 2), within=round(a.dm.mean() - b.dm.mean(), 2), days=len(dd), days_worse=int((dd < 0).sum())))
    print(pd.DataFrame(rows).to_string(index=False))
    o = df[~df.family.isin(["c20", "c20_twin", "control"])]
    mo = m[o.index]
    dd = [(d, x.dm[m[x.index]].mean() - x.dm[~m[x.index]].mean(), int(m[x.index].sum())) for d, x in o.groupby("day") if m[x.index].sum() >= 20]
    v = np.array([x for _, x, _ in dd])
    print("  other families by day (true - false, within book-day):", "  ".join(f"{d[5:]} {x:+.1f}" for d, x, _ in dd))
    print(f"  days worse {int((v < 0).sum())} of {len(v)}; expiry days only:", "  ".join(f"{d[5:]} {x:+.1f}" for d, x, _ in dd if d in ("2026-10-19", "2026-10-27", "2026-11-03", "2026-11-09")))
print("\nconditions here:", len(CONDS))
