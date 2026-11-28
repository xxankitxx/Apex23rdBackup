"""scan 6 (found, expiry, table-sim): afternoon compression break ("gamma burst"), and plateau checks of the
opening-range fade leg (break buffer, latest time). Plus leave-one-day-out for the scan-5 books."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\expiry")
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
from tsim import Lab, edges, OUT
import arena

L = Lab("found")
F = L.F
m = F.m.to_numpy()
res = []


def run(fam, params, up, dn, mode="edge", gap=0, exits=("E", "W", "L")):
    up = np.nan_to_num(np.asarray(up, float)) > 0; dn = np.nan_to_num(np.asarray(dn, float)) > 0
    if mode == "edge":
        up = edges(F, up, gap); dn = edges(F, dn, gap)
    side = np.where(up, "CE", np.where(dn, "PE", None))
    for ex in exits:
        tr = L.sim(up | dn, side, ex)
        res.append(dict(fam=fam, params=params, mode=mode, ex=ex, **L.score(tr)))


p30, r30 = F.pos30.to_numpy(), F.rngz30.to_numpy()
p60, r60 = F.pos60.to_numpy(), F.rngz60.to_numpy()
for m0 in (165, 210):
    for x in (0.25, 0.35, 0.5):
        t = m >= m0
        run("sqz30_break", f"m>={m0} rng30<={x}", t & (r30 <= x) & (p30 > 0.5), t & (r30 <= x) & (p30 < -0.5), "edge", gap=15)
        run("sqz60_break", f"m>={m0} rng60<={x + 0.15}", t & (r60 <= x + 0.15) & (p60 > 0.5), t & (r60 <= x + 0.15) & (p60 < -0.5), "edge", gap=15)
ou, od = F.or_up.to_numpy(), F.or_dn.to_numpy()
for b in (0.0, 0.03, 0.06):
    fu = edges(F, np.nan_to_num(ou) > b, 10 ** 6); fd = edges(F, np.nan_to_num(od) > b, 10 ** 6)
    run("orfade", f"first close beyond OR by {b} em", fd, fu, "state")
R = pd.DataFrame(res)
R.to_csv(OUT + r"\scan6_found.csv", index=False)
for r in res:
    arena.record("expiry", f"tsim6:{r['fam']}:{r['params']}:{r['mode']}:{r['ex']}", pd.DataFrame([r]), "table-sim scan6, found split, expiry days")
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 1000)
print(R.to_string(index=False))
# leave one day out on the scan-5 books
T = pd.read_parquet(OUT + r"\scan5_found_trades.parquet")
comp = lambda r: 100 * (np.prod(1 + np.asarray(r) / 100) - 1)
days = L.days
for v, g in T.groupby("variant"):
    dd = g.groupby("day").ret.apply(comp).reindex(days).fillna(0.0)
    loo = [(dd.drop(d).mean() / (dd.drop(d).std(ddof=1) / np.sqrt(len(dd) - 1))) for d in days]
    top = dd.sort_values(ascending=False)
    print(v, "day_sum", round(dd.sum(), 1), "without best day", round(dd.sum() - top.iloc[0], 1), "without best 2", round(dd.sum() - top.iloc[:2].sum(), 1),
          "LOO t min", round(min(loo), 2), "median day", round(dd.median(), 1), "CE/PE per-trade", g.groupby("side").ret.mean().round(2).to_dict())
