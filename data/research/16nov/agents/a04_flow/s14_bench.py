"""s14: the chase check on the spot-breakout family, with the bench's own functions (lab.veto_test, lab.account,
lab.compare), for the family's base books (not the best performers): t28_gap (the base of the 20 t28 books),
lvl_trail_re (the base of the level-trail books), spot_dual (the base of both), spot_dc12_t12, and t28_core.

    block the book's entry when  w["with_vol_share300"] > 0.69
    (more than 69 % of the futures volume of the last five minutes traded in seconds in which the forward moved in
     the trade's direction: the run has already happened)
"""
import numpy as np
import pandas as pd

import flowlib as F
from flowlib import lab

pd.set_option("display.width", 250)
CUT = 0.69
base = lab.account()
sb = lab.summary(base)
print(f"live account: {sb['sum_pct']} (w/o best {sb['sum_without_best_day']}), trades {sb['trades']}")


def blk(w, t):
    return w["with_vol_share300"] > CUT


for X in ("t28_gap", "t28_core", "lvl_trail_re", "spot_dual", "spot_dc12_t12"):
    print(f"\n================ {X} ================")
    v = lab.veto_test(lambda r: r["w_with_vol_share300"] > CUT, books=[X])
    print("   blocked by day [n, sum]:", v["blocked_by_day"])
    RX = F.rows(X)
    FX = F.frame(RX)
    wv = np.array([np.nan if (t.get("weather_trig") or {}).get("with_vol_share300") is None else float(t["weather_trig"]["with_vol_share300"]) for _, _, t in RX])
    r = FX.ret_pct.to_numpy()
    print("   cut-off sweep on the book's own trades (flagged: n, winners, sum, days): " +
          ";  ".join(f">{c:.2f}: {int((wv > c).sum())}, {int((r[wv > c] > 0).sum())} W, {r[wv > c].sum():+.0f}, {FX.day[wv > c].nunique()}d" for c in (0.55, 0.60, 0.63, 0.66, 0.69, 0.72, 0.75)))
    print(f"   the book's own trades: {len(r)}, winners {int((r > 0).sum())}, sum {r.sum():+.1f}; flagged trades' time of day: "
          + ", ".join(sorted(str(x)[:5] for x in FX.time_in[wv > CUT])))
    blind = lab.account(members=F.LIVE + [X])
    chk = lab.account(members=F.LIVE + [X], admit=F.admit_veto(blk, pool_only=[X]))
    allp = lab.account(members=F.LIVE + [X], admit=F.admit_veto(blk))
    for tag, res in (("LIVE + book, admitted blind", blind), ("LIVE + book with the chase check on the book", chk), ("LIVE + book, chase check on every pool book", allp)):
        s = lab.summary(res)
        own = s["owners"].get(X, 0)
        xdays = len({d for d in res for t in res[d]["trades"] if t["src"] == X})
        print(f"   {tag}: sum {s['sum_pct']:+.1f} (w/o best day {s['sum_without_best_day']:+.1f}), days up {s['days_up']}/13, worst {s['worst_day']:+.1f}, trades {s['trades']} "
              f"(W {s['winners']}, L {s['losers']}), of them from {X}: {own} on {xdays} days")
        print("      against the live account: ", end="")
        lab.compare(res, base)
    print("   check against blind admission: ", end="")
    lab.compare(chk, blind)
