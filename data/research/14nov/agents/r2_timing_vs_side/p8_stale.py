"""pass 8 (FOUND only): artefact check for the real-IV side rules - are the traded contracts' 1-minute bars real
prints (volume > 0) at the bar the feature reads (m-1) and the bar the entry is priced on (m)?"""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, r"D:/ApexOptions/data/research/14nov/work"); sys.path.insert(0, r"D:/ApexOptions")
import warnings; warnings.filterwarnings("ignore")
import arena
HERE = os.path.dirname(os.path.abspath(__file__))
L = pd.read_parquet(r"D:\ApexOptions\data\research\14nov\agents\auditor\labels_realiv.parquet")
L = L[(L.split == "found")]
out = []
for d, g in L.groupby("day"):
    wx = arena._wx(d)
    if wx is None:
        continue
    t = pd.to_datetime(wx.datetime); wx = wx.assign(m=((t.dt.hour * 60 + t.dt.minute) - 555).to_numpy())
    V = {(w, m): v for w, m, v in zip(wx.what.to_numpy(), wx.m.to_numpy(), wx.volume.to_numpy())}
    for r in g.itertuples():
        key = f"opt:{r.K}:{'call' if r.side == 'CE' else 'put'}"
        v1 = V.get((key, r.minute - 1), np.nan); v0 = V.get((key, r.minute), np.nan)
        out.append((d, r.typ, r.minute, r.side, v1, v0))
S = pd.DataFrame(out, columns=["day", "typ", "minute", "side", "vol_m1", "vol_m"])
S.to_parquet(os.path.join(HERE, "stale_found.parquet"))
for typ, g in S.groupby("typ"):
    print(typ, "rows", len(g), "bar m-1 missing", round(g.vol_m1.isna().mean(), 4), "zero-vol", round((g.vol_m1 == 0).mean(), 4),
          "| bar m missing", round(g.vol_m.isna().mean(), 4), "zero", round((g.vol_m == 0).mean(), 4), "| both stale", round(((g.vol_m1.fillna(0) == 0) & (g.vol_m.fillna(0) == 0)).mean(), 4),
          "| median vol m", g.vol_m.median())
