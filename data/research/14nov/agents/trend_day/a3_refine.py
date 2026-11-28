"""found only: is the breadth divergence just a price pullback? time-of-day, expiry days, alternative breadth reads."""
import sys; sys.path.insert(0, r'D:\ApexOptions\data\research\14nov\agents\trend_day')
import numpy as np, pandas as pd
import tdlib
pd.set_option("display.width", 250)
L = tdlib.derive(tdlib.L)
L["hwd"] = L.hwb30 * L.sg
L["hwi"] = L.hw_brd15 * L.sg
L["hwm"] = L.hwm30 * L.sg / L.em15
L["pm20"] = L.mom1200 * L.sg / L.em15        # last 20-minute move in the day's direction (em15 units)
L["pm30"] = L.mom1800 * L.sg / L.em15
L["bx"] = L.hw_bank_x15 * L.sg
res = []
def run(df, name, mask, lad="L0"):
    days = sorted(df.day.unique()); h1 = [d for d in days if d <= "2026-07-31"]; h2 = [d for d in days if d > "2026-07-31"]
    side = pd.Series(np.where(df.sg > 0, "PE", "CE"), index=df.index).where(mask, None)
    T = tdlib.account(df, side, lad, mask=mask)
    s = tdlib.score(T, days); a = tdlib.score(T[T.day.isin(h1)], h1) if len(T) else {}; b = tdlib.score(T[T.day.isin(h2)], h2) if len(T) else {}
    res.append(dict(name=name, lad=lad, **s, ds_h1=a.get("day_sum"), ds_h2=b.get("day_sum"), days_tr=T.day.nunique() if len(T) else 0))
N = L[~L.exp].copy()
TD = (N.m >= 60) & (N.m <= 330) & (N.R >= 0.55) & (N.one.abs() >= 0.5)
run(N, "TD", TD)
run(N, "TD hwd<0", TD & (N.hwd < 0))
for k in (0.0, -0.5, -1.0):
    run(N, f"TD pm20<{k}", TD & (N.pm20 < k)); run(N, f"TD pm30<{k}", TD & (N.pm30 < k))
run(N, "TD hwd<0 & pm20<0", TD & (N.hwd < 0) & (N.pm20 < 0))
run(N, "TD hwd<0 & pm20>=0", TD & (N.hwd < 0) & (N.pm20 >= 0))
run(N, "TD hwd>=0 & pm20<0", TD & (N.hwd >= 0) & (N.pm20 < 0))
run(N, "TD hwi<0", TD & (N.hwi < 0)); run(N, "TD hwi<-0.2", TD & (N.hwi < -0.2))
run(N, "TD hwm<0", TD & (N.hwm < 0))
run(N, "TD bx<0", TD & (N.bx < 0))
for a, b in ((60, 120), (60, 180), (60, 240), (60, 300), (120, 330), (180, 330)):
    run(N, f"TD hwd<0 m{a}-{b}", TD & (N.hwd < 0) & (N.m >= a) & (N.m <= b))
for c in (30, 300, 900):
    side = None
    run(N, f"TD hwd<0 cool{c}", TD & (N.hwd < 0))
# dte buckets
for lo_, hi_ in ((1, 1), (2, 2), (3, 4), (5, 9)):
    run(N, f"TD hwd<0 dte{lo_}-{hi_}", TD & (N.hwd < 0) & (N.dte >= lo_) & (N.dte <= hi_))
E = L[L.exp].copy()
TE = (E.m >= 30) & (E.m <= 320) & (E.R >= 0.55) & (E.one.abs() >= 0.5)
run(E, "EXP TD", TE); run(E, "EXP TD hwd<0", TE & (E.hwd < 0)); run(E, "EXP TD hwd<0 m60-330", TE & (E.hwd < 0) & (E.m >= 60))
run(E, "EXP TD hwd<0", TE & (E.hwd < 0), "L1")
print(pd.DataFrame(res).to_string(index=False))
# overlap: how often is hwd<0 with pm20>=0 (breadth turns before price)
s = N[TD]
print(pd.crosstab(s.hwd < 0, s.pm20 < 0))
print("corr hwd vs pm20", round(s[["hwd", "pm20", "pm30", "hwm"]].corr().iloc[0].round(2), 2).to_dict())
