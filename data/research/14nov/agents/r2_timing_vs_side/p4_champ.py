"""pass 4 (FOUND only): at the champion's taken entry seconds, which side rule beats a coin? Each rule picks CE or PE
at the same second (single-trade results of both sides from arena.run_day, pass 1)."""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, r"D:/ApexOptions/data/research/14nov/work")
pd.set_option("display.width", 250)
import tvs_feat
C = pd.read_parquet(os.path.join(HERE, "champ_found.parquet")).dropna(subset=["ret_CE", "ret_PE"])
F = pd.read_parquet(os.path.join(HERE, "feat_found.parquet"))
med = {}
for d, g in F.groupby("day"):
    med[d] = g.sort_values("i")
rel = []
for r in C.itertuples():
    g = med[r.day]; g = g[g.i <= r.i]
    o = {}
    for c in ("ivgap", "ivgap_atm", "skew"):
        v = g[c].dropna()
        o[c + "_rel"] = getattr(r, c) - v.median() if len(v) >= 5 else np.nan
    rel.append(o)
C = pd.concat([C.reset_index(drop=True), pd.DataFrame(rel)], axis=1)
C["gtb"] = C.gt15 * ((375 - C.minute - 1) + 375 * C.dte) * 2.0 * C.thp
C["avg"] = (C.ret_CE + C.ret_PE) / 2; C["diff"] = C.ret_CE - C.ret_PE
C["cs"] = np.where(C.champ_side == "CE", 1.0, -1.0)
C.to_parquet(os.path.join(HERE, "champ_found_x.parquet"))
SIDE = {"champion": lambda d: d.cs, "flip": lambda d: -d.cs, "fade20": lambda d: d.fade20, "fade60": lambda d: d.fade60,
        "ivgap_rel": lambda d: np.sign(d.ivgap_rel), "ivgap_atm_rel": lambda d: np.sign(d.ivgap_atm_rel), "skew_rel": lambda d: np.sign(d.skew_rel),
        "oi_flow": lambda d: np.sign(d.oi_flow), "daypos": lambda d: np.sign(d.daypos), "hw_lead": lambda d: np.sign(d.hw_lead5),
        "sis_lead": lambda d: np.sign(d.sis_lead5), "vwap_fade": lambda d: -np.sign(d.vwap_d), "ivgap": lambda d: np.sign(d.ivgap)}
for typ in ("normal", "expiry"):
    S = C[C.typ == typ].copy()
    print(f"\n=== champion's seconds, {typ}: n={len(S)}, coin (side-averaged) {S.avg.mean():.2f}, champion side {S.champ_ret.mean():.2f} ===")
    rows = []
    for k, f in SIDE.items():
        s = f(S).fillna(0.0).to_numpy()
        ch = np.where(s > 0, S.ret_CE, np.where(s < 0, S.ret_PE, S.avg))
        g = s * S["diff"].to_numpy() / 2
        dm = pd.Series(g).groupby(S.day.to_numpy()).mean()
        rows.append(dict(rule=k, cov=round((s != 0).mean(), 2), per_trade=round(ch.mean(), 2), gain_vs_coin=round(g.mean(), 2),
                         t_day=round(dm.mean() / (dm.std(ddof=1) / np.sqrt(len(dm))), 2), hit=round(100 * ((s * S["diff"]) > 0)[s != 0].mean(), 1)))
    print(pd.DataFrame(rows).to_string(index=False))
