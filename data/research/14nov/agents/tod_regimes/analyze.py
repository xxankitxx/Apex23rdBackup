"""Per day type x time bucket x trigger x direction: trades, % a trade, winners, sum of daily results and its t over
all sessions of that type, and the same in the two halves of the found split (stability)."""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
H = os.path.dirname(os.path.abspath(__file__))
T = pd.read_parquet(os.path.join(H, sys.argv[1] if len(sys.argv) > 1 else "measure_found.parquet"))
import arena
days = [d for d in arena.sessions("found")]
typ_days = {"normal": [d for d in days if not arena.is_expiry(d)], "expiry": [d for d in days if arena.is_expiry(d) and arena.has_wx(d)]}
comp = lambda r: 100 * (np.prod(1 + np.asarray(r) / 100) - 1)


def st(g, dd):
    if not len(g):
        return dict(n=0)
    x = g.groupby("day").ret.apply(comp).reindex(dd).fillna(0.0)
    sd = x.std(ddof=1)
    return dict(n=len(g), pt=round(g.ret.mean(), 2), win=round(100 * (g.ret > 0).mean()), dsum=round(x.sum(), 1),
                t=round(x.mean() / (sd / np.sqrt(len(x))), 2) if sd > 0 else np.nan)


rows = []
for typ, dd in typ_days.items():
    mid = dd[len(dd) // 2]
    h1 = [d for d in dd if d < mid]; h2 = [d for d in dd if d >= mid]
    G = T[T.typ == typ]
    for (tr, mo, bu), g in G.groupby(["trig", "mode", "bucket"]):
        a = st(g, dd); b1 = st(g[g.day < mid], h1); b2 = st(g[g.day >= mid], h2)
        rows.append(dict(typ=typ, bucket=bu, trig=tr, mode=mo, **a, h1_pt=b1.get("pt"), h1_dsum=b1.get("dsum"), h2_pt=b2.get("pt"), h2_dsum=b2.get("dsum")))
R = pd.DataFrame(rows)
R.to_csv(os.path.join(H, "measure_cells.csv"), index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500)
for typ in ("normal", "expiry"):
    print(f"\n=== {typ} days ({len(typ_days[typ])} sessions): % a trade by bucket (rows trigger/direction) ===")
    S = R[R.typ == typ]
    print(S.pivot_table(index=["trig", "mode"], columns="bucket", values="pt").round(2).to_string())
    print(f"\n--- {typ}: sum of daily results by bucket ---")
    print(S.pivot_table(index=["trig", "mode"], columns="bucket", values="dsum").round(0).to_string())
    print(f"\n--- {typ}: trades by bucket ---")
    print(S.pivot_table(index=["trig", "mode"], columns="bucket", values="n").to_string())
    print(f"\n--- {typ}: cells positive in both halves with n >= 15, by t ---")
    ok = S[(S.n >= 15) & (S.h1_dsum > 0) & (S.h2_dsum > 0)].sort_values("t", ascending=False)
    print(ok.to_string(index=False))
# follow vs fade, all triggers pooled, per bucket
print("\n=== all triggers pooled: % a trade by bucket ===")
print(T.pivot_table(index=["typ", "mode"], columns="bucket", values="ret", aggfunc="mean").round(2).to_string())
print(T.pivot_table(index=["typ", "mode"], columns="bucket", values="ret", aggfunc="size").to_string())
