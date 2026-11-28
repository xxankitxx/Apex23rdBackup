"""found only: the trend-day state as a regime for FADING (the with-trend side lost about 2.5 % a trade in a1)."""
import sys; sys.path.insert(0, r'D:\ApexOptions\data\research\14nov\agents\trend_day')
import numpy as np, pandas as pd
import tdlib
pd.set_option("display.width", 250)
L = tdlib.derive(tdlib.L)
N = L[~L.exp].copy()
days = sorted(N.day.unique())
h1 = [d for d in days if d <= "2026-07-31"]; h2 = [d for d in days if d > "2026-07-31"]
N["hwd"] = N.hwb30 * N.sg                 # heavyweight breadth in the day's direction (negative = divergence)
N["vws"] = N.vw * N.sg                    # stretch from VWAP in the day's direction (em units)
res = []
def run(name, mask, lad="L0"):
    side = pd.Series(np.where(N.sg > 0, "PE", "CE"), index=N.index).where(mask, None)
    T = tdlib.account(N, side, lad, mask=mask)
    s = tdlib.score(T, days); a = tdlib.score(T[T.day.isin(h1)], h1); b = tdlib.score(T[T.day.isin(h2)], h2)
    res.append(dict(name=name, lad=lad, **s, ds_h1=a.get("day_sum"), ds_h2=b.get("day_sum"), days_tr=T.day.nunique() if len(T) else 0))
base = (N.m >= 60) & (N.m <= 330)
for r0 in (0.4, 0.55, 0.7):
    for e0 in (0.5, 0.65):
        T0 = base & (N.R >= r0) & (N.one.abs() >= e0)
        run(f"TD r{r0} e{e0}", T0)
        for hd in (0.0, -0.1, -0.2):
            run(f"TD r{r0} e{e0} hwd<{hd}", T0 & (N.hwd < hd))
            run(f"TD r{r0} e{e0} hwd<{hd}", T0 & (N.hwd < hd), "L1")
            run(f"TD r{r0} e{e0} hwd<{hd}", T0 & (N.hwd < hd), "L3")
# divergence without the trend-day state
for hd in (-0.1, -0.2):
    run(f"ANY hwd<{hd} |disp|>0.3", base & (N.disp.abs() >= 0.3) & (N.hwd < hd))
    run(f"ANY hwd<{hd} |disp|>0.5", base & (N.disp.abs() >= 0.5) & (N.hwd < hd))
# VWAP stretch on trend days
for vz in (0.2, 0.35, 0.5):
    run(f"TD r0.55 e0.65 vws>{vz}", base & (N.R >= 0.55) & (N.one.abs() >= 0.65) & (N.vws >= vz))
# time windows
for a, b in ((60, 150), (90, 270), (150, 270), (60, 270)):
    run(f"TD r0.55 e0.65 hwd<-0.1 m{a}-{b}", (N.m >= a) & (N.m <= b) & (N.R >= 0.55) & (N.one.abs() >= 0.65) & (N.hwd < -0.1))
print(pd.DataFrame(res).to_string(index=False))
