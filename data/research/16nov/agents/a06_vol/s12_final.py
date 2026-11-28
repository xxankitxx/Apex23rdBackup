"""s12: the final candidates at the ACCOUNT level (lab.account + lab.compare) and with lab.veto_test on c20_9y and on
each sibling. Conditions are written exactly as they would be handed over. A missing item never blocks."""
import pandas as pd
from common import lab, book, SIBLINGS
from acct import run, base, cond_fn, _photo_of

pd.set_option("display.width", 250); pd.set_option("display.max_rows", 600); pd.set_option("display.max_colwidth", 90)
c = book("c20_9y")
print("is w['delta'] signed? puts:", c[c.rr == "PE"].w_delta.describe()[["min", "max"]].round(2).to_dict(), " calls:", c[c.rr == "CE"].w_delta.describe()[["min", "max"]].round(2).to_dict())
B = lab.books_by_day()
w0 = B["2026-11-16"]["c20_9y"]["trades"][0]["weather_trig"]
print("side-like keys in the photograph:", [k for k in w0 if any(s in k for s in ("side", "dir", "rr", "is_call", "opt_type"))][:20])

CANDS = [
    ('A  put bought while VIX fell (5 min)', 'w["delta"] < 0 and w["vix_chg5"] < 0'),
    ('A2 put, VIX fell by more than 0.02', 'w["delta"] < 0 and w["vix_chg5"] < -0.02'),
    ('A3 call bought while VIX rose (5 min)', 'w["delta"] > 0 and w["vix_chg5"] > 0'),
    ('B  VIX down > 0.05 in 15 min', 'w["vix_chg15"] < -0.05'),
    ('B2 the same, expiry day only', 'w["dte"] == 0 and w["vix_chg15"] < -0.05'),
    ('B3 VIX down > 0.03 in 5 min, expiry day', 'w["dte"] == 0 and w["vix_chg5"] < -0.03'),
    ('C  quiet quarter-hour (range15 < 35)', 'w["range15"] < 35'),
    ('C2 quiet quarter-hour, put', 'w["delta"] < 0 and w["range15"] < 38.32'),
    ('D  IV at the day low (pos < 0.04)', 'w["atm_iv_day_pos"] < 0.041'),
    ('E  put skew rich at 100 pts (rr100 < -0.25)', 'w["rr100"] < -0.2545'),
]
print("\nbaseline:"); lab.summary(base(), show=True)
rows = []
keep = {}
for nm, e in CANDS:
    r = run(e)
    keep[nm] = r
    b = r["blk"]
    rows.append(dict(veto=nm, acct_sum=r["sum_new"], diff=r["diff"], better=r["better"], worse=r["worse"], p_flip=r["p_signflip"], trades=r["trades"],
                     W=r["winners"], L=r["losers"], days_up=r["days_up"], worst=r["worst"], wo_best=r["wo_best"],
                     acct_blocked=f'{b["n"]} ({b["win"]}W/{b["lose"]}L, {b["sum"]:+.0f} %, {b["days"]}d)'))
print("\nACCOUNT (live pool, 13 sessions); acct_blocked = the baseline account's own trades the veto removes")
print(pd.DataFrame(rows).to_string(index=False))
for nm in ('A  put bought while VIX fell (5 min)', 'A2 put, VIX fell by more than 0.02', 'B  VIX down > 0.05 in 15 min', 'B2 the same, expiry day only'):
    print(f"\n{nm}: day-by-day difference to the baseline:", "  ".join(f"{d[5:]} {v:+.0f}" for d, v in keep[nm]["by_day_diff"].items()))

print("\n\nlab.veto_test (the bench's own shuffle test), c20_9y then each sibling and two twins:")
for nm, e in CANDS[:6]:
    fn = cond_fn(e)

    def mask(row, fn=fn):
        w = {k[2:]: row[k] for k in ("w_delta", "w_vix_chg5", "w_vix_chg15", "w_dte", "w_range15", "w_atm_iv_day_pos", "w_rr100")}
        w = {k: (None if v is None or v != v else v) for k, v in w.items()}
        try:
            return bool(fn(w))
        except (KeyError, TypeError):
            return False
    print(f"\n--- {nm}:  {e}")
    for bk in ["c20_9y"] + SIBLINGS + ["tp_c20_9y", "st15_c20_9y"]:
        lab.veto_test(mask, books=[bk])
print("\naccount-level conditions in this script:", len(CANDS))
