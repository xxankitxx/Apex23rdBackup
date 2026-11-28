"""FOUND only: what the IV clock and the greeks say about the harness's own trade results (labels)."""
import json, numpy as np, pandas as pd
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
HERE = r"D:\ApexOptions\data\research\14nov\agents\r2_iv_clock_greeks"
L = pd.read_parquet(HERE + r"\lab_found.parquet")
A = pd.read_parquet(HERE + r"\atm_found.parquet")
CL = json.load(open(HERE + r"\clock_found.json"))
A["dg"] = A.dte.clip(upper=4)
A["liv"] = np.log(A.iv_atm)
A = A.sort_values(["day", "m"]).reset_index(drop=True)
ref = A[(A.m >= 5) & (A.m <= 9)].groupby("day").liv.mean()
A["c"] = [CL["c"][str(g)][m] for g, m in zip(A.dg, A.m)]
A["r"] = A.liv - A.day.map(ref) - A.c
A["r"] = A.groupby("day").r.ffill()
for H in (15, 30, 60):
    k = {g: CL["kappa"][str(g)][str(H)] for g in range(5)}
    A[f"drift{H}"] = [CL["c"][str(g)][min(374, m + H)] - CL["c"][str(g)][m] for g, m in zip(A.dg, A.m)] - A.dg.map(k) * A.r.fillna(0)
# realised per-minute variance over the last 30 minutes from 1-minute forward changes (rows <= m)
A["dF"] = A.groupby("day").F.diff()
A["v30"] = A.groupby("day").dF.transform(lambda s: (s * s).rolling(30, min_periods=10).mean())
L = L.merge(A[["day", "m", "dg", "iv_atm", "r", "drift15", "drift30", "drift60", "v30"]], on=["day", "m"], how="left")
L["exp"] = L.dte == 0


def dayt(s, day):
    g = pd.DataFrame({"v": s.to_numpy(), "d": day.to_numpy()}).dropna().groupby("d").v.mean()
    if len(g) < 3:
        return (np.nan, np.nan, len(g))
    return (round(g.mean(), 2), round(g.mean() / (g.std(ddof=1) / np.sqrt(len(g))), 2), len(g))


base = L[((~L.exp) & (L.dt == 0.52)) | (L.exp & (L.dt == 0.65))].copy()
print("median hold (min): normal", base[~base.exp].hold.median() / 60, "expiry", base[base.exp].hold.median() / 60)
print("\n== A. baseline label by side and parts (% of premium), day-clustered")
for e in (False, True):
    for s in ("CE", "PE"):
        x = base[(base.exp == e) & (base.side == s)]
        print("expiry" if e else "normal", s, "n", len(x), "ret", dayt(x.ret, x.day), " ".join(f"{p}={x[p].mean():+.2f}" for p in ("p_delta", "p_gamma", "p_theta", "p_vega", "p_spread")))
base["tod"] = (base.m // 60) * 60
print("\n== A2. side-averaged label and parts by hour x dte group")
g = base.groupby(["dg", "tod"])[["ret", "p_delta", "p_gamma", "p_theta", "p_vega"]].mean()
g["t_ret"] = base.groupby(["dg", "tod"]).apply(lambda x: dayt(x.ret, x.day)[1])
print(g.round(2).to_string())

print("\n== B. vega part on winners and losers by side (spot-vol correlation)")
for e in (False, True):
    for s in ("CE", "PE"):
        x = base[(base.exp == e) & (base.side == s)]
        w, l = x[x.ret > 0], x[x.ret <= 0]
        print("expiry" if e else "normal", s, f"winners vega {w.p_vega.mean():+.2f} delta {w.p_delta.mean():+.2f} | losers vega {l.p_vega.mean():+.2f} delta {l.p_delta.mean():+.2f}")

print("\n== C. strike depth: ret by dt, by dte group (all minutes, both sides)")
P = L.pivot_table(index=["day", "m", "side"], columns="dt", values="ret").reset_index()
P = P.merge(A[["day", "m", "dg", "r", "drift30", "drift60"]], on=["day", "m"], how="left")
for g_ in range(5):
    x = P[P.dg == g_]
    print("dte", g_, " ".join(f"dt{c}={dayt(x[c], x.day)}" for c in (0.52, 0.65, 0.80)),
          "0.80-0.52:", dayt(x[0.80] - x[0.52], x.day))
for g_ in range(5):
    x = P[P.dg == g_].copy()
    dr = "drift15" if g_ == 0 else "drift60"
    x = x.merge(A[["day", "m", dr]], on=["day", "m"], how="left") if dr not in x else x
    q = pd.qcut(x[dr], 3, labels=["head", "mid", "tail"])
    print("dte", g_, "deep-minus-ATM by IV drift tercile:", {str(k): dayt((v[0.80] - v[0.52]), v.day) for k, v in x.groupby(q)})

print("\n== D. features vs side-averaged baseline label (terciles, day-clustered mean of ret)")
sa = base.groupby(["day", "m", "dg", "exp"]).agg(ret=("ret", "mean"), r=("r", "first"), d15=("drift15", "first"), d30=("drift30", "first"),
                                                 d60=("drift60", "first"), v30=("v30", "first"), iv=("iv_atm", "first")).reset_index()
sa["rvr"] = np.sqrt(sa.v30) / (sa.iv)          # realised per-minute sigma (points) / ATM IV: a rent ratio up to a constant per day
for e in (False, True):
    x = sa[sa.exp == e]
    print("expiry" if e else "normal")
    for f in ("r", "d15", "d30", "d60", "rvr"):
        q = pd.qcut(x[f], 3, labels=False, duplicates="drop")
        print("  ", f, [dayt(v.ret, v.day) for k, v in x.groupby(q)])
L.to_parquet(HERE + r"\lab_found_feat.parquet")

print("\n== E. fade side by stretch: label of buying AGAINST the 20-min / 60-min move, by side (vega asymmetry)")
A["z20"] = (A.F - A.groupby("day").F.shift(20)) / A.em
A["z60"] = (A.F - A.groupby("day").F.shift(60)) / A.em
B = base.merge(A[["day", "m", "z20", "z60"]], on=["day", "m"], how="left")
for e in (False, True):
    for zc in ("z20", "z60"):
        for lo, hi in ((0.2, 0.35), (0.35, 0.5), (0.5, 0.7), (0.7, 9)):
            pe = B[(B.exp == e) & (B.side == "PE") & (B[zc] >= lo) & (B[zc] < hi)]
            ce = B[(B.exp == e) & (B.side == "CE") & (-B[zc] >= lo) & (-B[zc] < hi)]
            print("expiry" if e else "normal", zc, f"[{lo},{hi})", "PE-fade-up", dayt(pe.ret, pe.day), f"vega {pe.p_vega.mean():+.2f}",
                  "| CE-fade-down", dayt(ce.ret, ce.day), f"vega {ce.p_vega.mean():+.2f}")
print("\n== F. IV residual vs side: PE minus CE label by r tercile (does cheap IV precede falls?)")
S = base.pivot_table(index=["day", "m"], columns="side", values="ret").reset_index().merge(A[["day", "m", "dg", "r", "z20"]], on=["day", "m"])
S["exp"] = S.dg == 0
for e in (False, True):
    x = S[S.exp == e]
    q = pd.qcut(x.r, 3, labels=False)
    print("expiry" if e else "normal", "PE-CE by r tercile", [dayt(v.PE - v.CE, v.day) for k, v in x.groupby(q)],
          "CE", [dayt(v.CE, v.day) for k, v in x.groupby(q)], "PE", [dayt(v.PE, v.day) for k, v in x.groupby(q)])
