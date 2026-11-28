"""gamma_rent analysis 3 (FOUND only): does the rent ratio sort the known fade family? the intraday real-IV clock."""
import numpy as np, pandas as pd
A = pd.read_parquet(r"D:\ApexOptions\data\research\14nov\agents\gamma_rent\table_found.parquet")
def dayt(s, day):
    g = pd.DataFrame({"v": s, "d": day}).dropna().groupby("d").v.mean()
    return (round(g.mean(), 2), round(g.mean() / (g.std(ddof=1) / np.sqrt(len(g))), 2) if len(g) > 2 else np.nan, int((g > 0).sum()), len(g)) if len(g) else None
for typ in (0, 1):
    B = A[A.exp == typ].copy()
    print("=== expiry" if typ else "=== normal")
    # real-IV clock: ivr minus the day's first ivr, by time of day
    B["div0"] = 100 * (B.ivr - B.groupby("day").ivr.transform("first"))
    print("real IV vs 09:20 (vol pts) by time:", B.groupby(pd.cut(B.m, [0, 15, 30, 60, 120, 180, 240, 300, 345]), observed=True).div0.mean().round(2).to_dict())
    for L, z in ((60, 0.7), (30, 0.6), (15, 0.5)):
        mv = B[f"mom{L}"]; st = (mv.abs() >= z * B.em)
        fd = pd.Series(np.where(mv > 0, B.r_PE, B.r_CE), index=B.index)
        tr = pd.Series(np.where(mv > 0, B.r_CE, B.r_PE), index=B.index)
        for ivk in ("ivm", "ivr"):
            rho = B.rv15 / B[ivk]; med = rho[st].median()
            lo = st & (rho < med); hi = st & (rho >= med)
            print(f" stretched |mom{L}|>={z}em ({st.mean():.1%} of minutes) fade all {dayt(fd[st], B.day[st])} | {ivk} rho<{med:.2f} fade {dayt(fd[lo], B.day[lo])} rho>= fade {dayt(fd[hi], B.day[hi])} | trend lo {dayt(tr[lo], B.day[lo])} hi {dayt(tr[hi], B.day[hi])}")
