"""gamma_rent analysis 2 (FOUND only): why cheap gamma loses; RV persistence, IV after spikes, exit reasons, and the
direction baselines without any rho filter."""
import numpy as np, pandas as pd
A = pd.read_parquet(r"D:\ApexOptions\data\research\14nov\agents\gamma_rent\table_found.parquet")
pd.set_option("display.width", 250)


def dayt(s, day):
    g = pd.DataFrame({"v": s, "d": day}).dropna().groupby("d").v.mean()
    return round(g.mean(), 2), round(g.mean() / (g.std(ddof=1) / np.sqrt(len(g))), 2) if len(g) > 2 else np.nan, int((g > 0).sum()), len(g)


A = A.sort_values(["day", "m"]).reset_index(drop=True)
g = A.groupby("day")
A["rv30_next"] = g.rv30.shift(-30)          # realised vol of the NEXT 30 minutes (label)
A["ivr_next"] = g.ivr.shift(-30)
for typ in (0, 1):
    B = A[A.exp == typ]
    print(f"\n=== {'expiry' if typ else 'normal'}")
    for ivk in ("ivm", "ivr"):
        rho = B.rv15 / B[ivk]
        q = pd.qcut(rho, 5, labels=False, duplicates="drop")
        t = pd.DataFrame({"q": q, "rho": rho, "fut_rho": B.rv30_next / B[ivk], "div": (B.ivr_next - B.ivr) * 100,
                          "slCE": (B.w_CE == "SL").astype(float), "trCE": (B.w_CE == "TRAIL").astype(float),
                          "hCE": B.h_CE, "rCE": B.r_CE, "rPE": B.r_PE})
        print(ivk, "rv15/iv quintiles: now rho, next-30-min rho, real IV change next 30 min (vol pts), CE stop-loss share, trail share, hold s")
        print(t.groupby("q").mean().round(2).to_string())
    print("corr(rv15 now, rv30 next)", round(B[["rv15", "rv30_next"]].corr().iloc[0, 1], 2))
    print("direction baselines, no rho filter (per-trade mean, day t, days up, days):")
    for L in (5, 15, 30, 60):
        mv = B[f"mom{L}"]
        tr = pd.Series(np.where(mv > 0, B.r_CE, B.r_PE), index=B.index); fd = pd.Series(np.where(mv > 0, B.r_PE, B.r_CE), index=B.index)
        print(f"  L={L:>2} trend {dayt(tr, B.day)}  fade {dayt(fd, B.day)}")
