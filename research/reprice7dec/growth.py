"""7 Dec, owner: does a premium-held-up event do better when the growth is larger? Rules fixed before looking:
thirds of each measure among the events (per side), and fixed bands of the growth as % of the option's earlier price.
Measures: extra = price now minus fair price at the same index level (points); extra % of the earlier price;
raw = plain rise over the earlier price (%); vol part and forward part (points). In-sample, 33 tapes."""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from study import episodes
OUT = os.path.join(os.path.dirname(__file__), "out")
F = pd.read_parquet(os.path.join(OUT, "findings.parquet"))
v = F[F.src == "visit"].copy()
v["extra_pct"] = 100 * v.extra / v.p0
v["raw_pct"] = 100 * v.raw / v.p0
days = sorted(F.day.unique()); half = days[len(days) // 2]
def line(d):
    if not len(d): return "n=   0"
    a, b = d[d.day < half], d[d.day >= half]
    h = lambda x: f"{100 * (x.w10 == 1).mean():4.0f}% of {len(x):3d}" if len(x) else "   - of   0"
    return (f"n={len(d):4d}  lost {100 * (d.w10 == 0).mean():5.1f}%  won {100 * (d.w10 == 1).mean():5.1f}%  30-min {d.ret30.mean():+6.1f}%  "
            f"best {d.mfe.median():+5.1f}%  worst {d.mae.median():+5.1f}%  | halves won {h(a)} / {h(b)}")
L = []
for side in ("CE", "PE"):
    vs = v[v.side == side]; ep = episodes(vs, vs.held)
    L.append(f"\n================ {'calls' if side == 'CE' else 'puts'}: {len(ep)} events ================")
    L.append("all                      " + line(ep))
    for col, name in (("extra", "extra, points"), ("extra_pct", "extra, % of price"), ("raw_pct", "plain rise, %"), ("vol", "volatility part, pts"), ("basis", "forward part, pts")):
        q = ep[col].quantile([1 / 3, 2 / 3]).values
        L.append(f"--- thirds by {name}  (cuts {q[0]:.2f}, {q[1]:.2f})")
        for lab, m in (("small ", ep[col] <= q[0]), ("middle", (ep[col] > q[0]) & (ep[col] <= q[1])), ("large ", ep[col] > q[1])):
            L.append(f"  {lab}                 " + line(ep[m]))
    L.append("--- fixed bands, extra as % of the earlier price")
    for lo, hi in ((0, 2.5), (2.5, 5), (5, 10), (10, 1e9)):
        L.append(f"  {lo:>4} to {hi if hi < 1e8 else 'up':>4} %         " + line(ep[(ep.extra_pct >= lo) & (ep.extra_pct < hi)]))
    L.append(f"--- rank correlation with the 30-minute result: extra {ep.extra.corr(ep.ret30, method='spearman'):+.3f}, extra % {ep.extra_pct.corr(ep.ret30, method='spearman'):+.3f}, plain rise % {ep.raw_pct.corr(ep.ret30, method='spearman'):+.3f}")
txt = "\n".join(L); open(os.path.join(OUT, "growth.txt"), "w", encoding="utf-8").write(txt); print(txt)
