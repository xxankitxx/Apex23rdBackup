"""gamma_rent analysis of the FOUND table (labels = the harness's own trade result for a CE / PE bought at that minute).
Significance by day clusters (each day's mean counts once)."""
import sys
import numpy as np, pandas as pd
A = pd.read_parquet(r"D:\ApexOptions\data\research\14nov\agents\gamma_rent\table_found.parquet")
A["str"] = 0.5 * (A.r_CE + A.r_PE)
pd.set_option("display.width", 250)


def dayt(s, day):
    g = pd.DataFrame({"v": s, "d": day}).dropna().groupby("d").v.mean()
    return round(g.mean(), 2), round(g.mean() / (g.std(ddof=1) / np.sqrt(len(g))), 2) if len(g) > 2 else np.nan, len(g)


for typ in (0, 1):
    B = A[A.exp == typ]
    print(f"\n=== {'expiry' if typ else 'normal'} days: minutes {len(B)}, days {B.day.nunique()}")
    print("base  CE", dayt(B.r_CE, B.day), " PE", dayt(B.r_PE, B.day), " both-sides mean", dayt(B.str, B.day))
    # time of day
    B = B.assign(tod=pd.cut(B.m, [0, 30, 60, 120, 180, 240, 300, 345]))
    print(B.groupby("tod", observed=True)[["str", "r_CE", "r_PE"]].mean().round(2).T.to_string())
    for ivk in ("ivm", "ivr"):
        for N in (5, 10, 15, 30, 60):
            rho = B[f"rv{N}"] / B[ivk]
            if rho.notna().sum() < 500:
                continue
            q = pd.qcut(rho, 5, labels=False, duplicates="drop")
            line = []
            for k in range(5):
                s = B.str[q == k]
                line.append(f"q{k} rho~{rho[q == k].median():.2f} str {s.mean():+.2f}")
            print(f"{ivk} N={N:>2}: " + " | ".join(line))

print("\n=== direction inside cheap-gamma states (rho in top 40 % per day type), trend side vs fade side, day-clustered")
for typ in (0, 1):
    B = A[(A.exp == typ)]
    for ivk in ("ivm", "ivr"):
        for N in (10, 15, 30):
            rho = B[f"rv{N}"] / B[ivk]
            if rho.notna().sum() < 500:
                continue
            hi = rho >= rho.quantile(0.6)
            for L in (5, 15, 30, 60):
                mv = B[f"mom{L}"]
                tr = np.where(mv > 0, B.r_CE, B.r_PE); fd = np.where(mv > 0, B.r_PE, B.r_CE)
                tr = pd.Series(tr, index=B.index); fd = pd.Series(fd, index=B.index)
                lo = ~hi & rho.notna()
                print(f"{'exp' if typ else 'nor'} {ivk} N={N:>2} L={L:>2}  HI trend {dayt(tr[hi], B.day[hi])} fade {dayt(fd[hi], B.day[hi])}"
                      f"   LO trend {dayt(tr[lo], B.day[lo])[0]} fade {dayt(fd[lo], B.day[lo])[0]}")
