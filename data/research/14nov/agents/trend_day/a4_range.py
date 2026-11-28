"""found only: range-day fades at the day-range edges (the other half of the theme), and the union with the
trend-day breadth-divergence fade."""
import sys; sys.path.insert(0, r'D:\ApexOptions\data\research\14nov\agents\trend_day')
import numpy as np, pandas as pd
import tdlib
pd.set_option("display.width", 250)
L = tdlib.derive(tdlib.L)
N = L[~L.exp].copy()
N["hwd"] = N.hwb30 * N.sg
N["pm20"] = N.mom1200 * N.sg / N.em15
days = sorted(N.day.unique()); h1 = [d for d in days if d <= "2026-07-31"]; h2 = [d for d in days if d > "2026-07-31"]
res = []
def run(name, side, lad="L0"):
    mask = side.notna()
    T = tdlib.account(N, side, lad, mask=mask)
    s = tdlib.score(T, days); a = tdlib.score(T[T.day.isin(h1)], h1) if len(T) else {}; b = tdlib.score(T[T.day.isin(h2)], h2) if len(T) else {}
    res.append(dict(name=name, lad=lad, **s, ds_h1=a.get("day_sum"), ds_h2=b.get("day_sum"), days_tr=T.day.nunique() if len(T) else 0))
    return T
base = (N.m >= 60) & (N.m <= 330)
TD = base & (N.R >= 0.55) & (N.one.abs() >= 0.5)
none = pd.Series([None] * len(N), index=N.index, dtype=object)
def edge_fade(mask, pos=0.9, vz=None):
    s = none.copy()
    up = mask & (N.pos >= pos); dn = mask & (N.pos <= 1 - pos)
    if vz is not None:
        up &= N.vw >= vz; dn &= N.vw <= -vz
    s[up] = "PE"; s[dn] = "CE"
    return s
for r1 in (0.4, 0.55, 0.8):
    for va in (0.5, 1.01):
        RS = base & (N.R < r1) & (N.vabove60.abs() < va)
        for pos in (0.85, 0.95):
            run(f"RANGE R<{r1} |vs|<{va} pos{pos}", edge_fade(RS, pos))
        run(f"RANGE R<{r1} |vs|<{va} pos0.85 vw0.15", edge_fade(RS, 0.85, 0.15))
NT = base & ~TD
run("NOT-TD pos0.9", edge_fade(NT, 0.9))
run("NOT-TD pos0.9 vw0.2", edge_fade(NT, 0.9, 0.2))
div = none.copy(); div[TD & (N.hwd < 0)] = np.where(N.sg[TD & (N.hwd < 0)] > 0, "PE", "CE")
run("TD div", div)
u = edge_fade(base & (N.R < 0.55) & (N.vabove60.abs() < 0.5), 0.9); u[div.notna()] = div[div.notna()]
run("UNION TD div + RANGE R<0.55 |vs|<0.5 pos0.9", u)
print(pd.DataFrame(res).to_string(index=False))
