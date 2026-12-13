"""13 Dec, writer angle, section 2 (per strike): the writers' book strike by strike at 09:30, 12:30 and 15:15 of every day.

    py -3.13 research/oiregime13dec/writer/s2b_strikebook.py [day minute]   -> strike_book.parquet ; prints one snapshot
Columns: oi (units), cost (average price the standing OI was put on at, see DATA.md limits), px (mid; model if not quoted),
breakeven (call K + cost, put K - cost: the settlement level at which that strike's book makes nothing), cushion (points
the forward may still travel against the book before breakeven: call BE - F, put F - BE), pnl_cr (oi x (cost - px), crore).
"""
import sys
import numpy as np, pandas as pd
from wbook import load, days, HERE
import os
rows = []
for d in days():
    p = load(d); K = p["K"].astype(float); F = p["agg_F"]
    for m in (15, 195, 360):
        for s, nm in ((0, "C"), (1, "P")):
            oi, cost, px, q = p["oi"][m, :, s], p["cost"][m, :, s], p["px"][m, :, s], p["quoted"][m, :, s]
            be = K + cost if s == 0 else K - cost
            rows.append(pd.DataFrame(dict(day=d, minute=m, F=F[m], K=K, side=nm, oi=oi, cost=cost, px=px, quoted=q, breakeven=be,
                                          cushion=(be - F[m]) if s == 0 else (F[m] - be), pnl_cr=oi * (cost - px) / 1e7, prem_cr=oi * cost / 1e7,
                                          first_seen=p["first_seen"][:, s])))
b = pd.concat(rows).dropna(subset=["oi", "cost"])
b.to_parquet(os.path.join(HERE, "strike_book.parquet"))
day = sys.argv[1] if len(sys.argv) > 1 else "2026-11-20"; mnt = int(sys.argv[2]) if len(sys.argv) > 2 else 195
x = b[(b.day == day) & (b.minute == mnt)]; F = x.F.iloc[0]
x = x[(x.K - F).abs() <= 400]
pd.set_option("display.width", 200); pd.set_option("display.float_format", lambda v: f"{v:,.1f}")
print(f"{day} minute {mnt}  forward {F:.1f}   (oi in lakh units)")
c = x[x.side == "C"].set_index("K"); q = x[x.side == "P"].set_index("K")
t = pd.DataFrame(dict(c_oi=c.oi / 1e5, c_cost=c.cost, c_px=c.px, c_BE=c.breakeven, c_cushion=c.cushion, c_pnl_cr=c.pnl_cr,
                      p_oi=q.oi / 1e5, p_cost=q.cost, p_px=q.px, p_BE=q.breakeven, p_cushion=q.cushion, p_pnl_cr=q.pnl_cr))
print(t.to_string())
print(f"calls: premium collected {c.prem_cr.sum():,.0f} cr, P&L {c.pnl_cr.sum():+,.0f} cr | puts: {q.prem_cr.sum():,.0f} cr, {q.pnl_cr.sum():+,.0f} cr")
