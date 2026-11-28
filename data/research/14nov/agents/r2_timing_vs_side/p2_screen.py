"""pass 2 (FOUND labels only): screen timing inputs against the side-averaged result and side rules against the
CE - PE difference; day-clustered t (per-day means, t across days)."""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
L = pd.read_parquet(r"D:\ApexOptions\data\research\14nov\agents\auditor\labels_realiv.parquet")
L = L[L.split == "found"]
W = L.pivot_table(index=["day", "typ", "dte", "minute"], columns="side", values="ret").reset_index()
sys.path.insert(0, HERE); sys.path.insert(0, r"D:/ApexOptions/data/research/14nov/work")
import tvs_feat
F = pd.read_parquet(os.path.join(HERE, "feat_found.parquet"))
F = pd.concat([tvs_feat.derive(g.sort_values("i")) for _, g in F.groupby("day")], ignore_index=True)
A = W.merge(F.drop(columns=["dte"]), on=["day", "typ", "minute"], how="inner")
A = A.dropna(subset=["CE", "PE"])
A["avg"] = (A.CE + A.PE) / 2; A["diff"] = A.CE - A.PE
A.to_parquet(os.path.join(HERE, "screen_found.parquet"))


def dayt(g, col):
    d = g.groupby("day")[col].mean()
    return d.mean(), d.mean() / (d.std(ddof=1) / np.sqrt(len(d))) if len(d) > 2 else np.nan, len(d)


print("rows", len(A), A.groupby("typ").size().to_dict())
TIM = ["gt15", "gt5", "gtb", "gtb5", "x5_60", "x15_60", "xr15", "stretch20", "stretch60", "dayrng", "iv5", "iv15", "iv_rich", "er20", "minute", "thp", "v15"]
for typ in ("normal", "expiry"):
    S = A[A.typ == typ]
    print(f"\n=== TIMING ({typ}): side-averaged result by quintile of the input (found), and per-day Spearman ===")
    rows = []
    for c in TIM:
        s = S.dropna(subset=[c])
        if len(s) < 500:
            continue
        q = s.groupby("day")[c].transform(lambda x: x) if False else s[c]
        qq = pd.qcut(q.rank(method="first"), 5, labels=False)
        m = s.groupby(qq).avg.mean().round(2).tolist()
        rho = s.groupby("day").apply(lambda g: g[c].corr(g.avg, method="spearman")).dropna()
        rows.append(dict(inp=c, n=len(s), q1=m[0], q2=m[1], q3=m[2], q4=m[3], q5=m[4], q5_q1=round(m[4] - m[0], 2),
                         rho_day=round(rho.mean(), 3), t_rho=round(rho.mean() / (rho.std(ddof=1) / np.sqrt(len(rho))), 2)))
    print(pd.DataFrame(rows).to_string(index=False))

SIDE = {"fade20": lambda d: d.fade20, "follow20": lambda d: -d.fade20, "fade60": lambda d: d.fade60, "follow60": lambda d: -d.fade60,
        "ivgap": lambda d: np.sign(d.ivgap), "ivgap_rel": lambda d: np.sign(d.ivgap_rel), "ivgap_atm_rel": lambda d: np.sign(d.ivgap_atm_rel),
        "skew_rel": lambda d: np.sign(d.skew_rel), "skew_rel_neg": lambda d: -np.sign(d.skew_rel),
        "oi_flow": lambda d: np.sign(d.oi_flow), "daypos": lambda d: np.sign(d.daypos), "hw_lead": lambda d: np.sign(d.hw_lead5),
        "sis_lead": lambda d: np.sign(d.sis_lead5), "vwap_fade": lambda d: -np.sign(d.vwap_d), "iv5_fade": lambda d: np.sign(d.iv5)}
for typ in ("normal", "expiry"):
    S = A[A.typ == typ].copy()
    print(f"\n=== SIDE ({typ}): gain over a coin = mean(s * (CE-PE)/2), all minutes and the top timing quintile of gtb ===")
    top = S.gtb >= S.gtb.quantile(0.8)
    rows = []
    for k, f in SIDE.items():
        S["s"] = f(S).fillna(0.0)
        S["g"] = S.s * S["diff"] / 2
        r = dict(rule=k)
        for lab, sub in (("all", S), ("top20gtb", S[top])):
            u = sub[sub.s != 0]
            mu, t, nd = dayt(u, "g")
            r.update({f"{lab}_cov": round(len(u) / max(len(sub), 1), 2), f"{lab}_gain": round(mu, 2), f"{lab}_t": round(t, 2),
                      f"{lab}_hit": round(100 * ((u.s * u["diff"]) > 0).mean(), 1)})
        rows.append(r)
    print(pd.DataFrame(rows).to_string(index=False))
