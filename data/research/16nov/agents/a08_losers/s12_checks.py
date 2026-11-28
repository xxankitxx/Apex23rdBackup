"""s12: checks on the two proposals.
 (1) which account trades change under P1 (stall twin leads on normal days) and P2 (expiry days: c20_9y's line only);
 (2) a merged normal-day leader, c20_9y + STALL + PGB (the two twins touch different trades), as a synthetic book;
 (3) the stall rule's neighbours on the per-second paths: peak cap 5/8/10 %, band 3/4/5 %, at 15 minutes."""
import os
import sys

sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import s08_exit_sim as X
import props

ALL = props.MEMBERS


def admit_for(p1, p2, p3):
    return props.admit(p1=p1, p2=p2, p3=p3)


pd.set_option("display.width", 260)
print("\n\n################ s12 ################")
POOL = lab.LIVE_POOL
base = lab.account()


def key(t):
    return (round(t["t_in"]), t["key"])


def diff_trades(new, name):
    print(f"\n--- account trades that differ under {name} ---")
    for day in lab.DISCOVERY:
        a = {key(t): t for t in base[day]["trades"]}
        b = {key(t): t for t in new[day]["trades"]}
        for k in sorted(set(a) | set(b)):
            ta, tb = a.get(k), b.get(k)
            if ta and tb and abs(ta["ret_pct"] - tb["ret_pct"]) < 0.05:
                continue
            if ta and tb:
                print(f"  {day} {ta['time_in']} {ta['rr']} changed: {ta['src']} {ta['ret_pct']:+.1f} ({(ta['reason'] or '').replace('COUNCIL ', '')}) -> "
                      f"{tb['src']} {tb['ret_pct']:+.1f} ({(tb['reason'] or '').replace('COUNCIL ', '')})")
            elif ta:
                print(f"  {day} {ta['time_in']} {ta['rr']} NOT TAKEN any more: {ta['src']} {ta['ret_pct']:+.1f} ({(ta['reason'] or '').replace('COUNCIL ', '')})")
            else:
                print(f"  {day} {tb['time_in']} {tb['rr']} NEW: {tb['src']} {tb['ret_pct']:+.1f} ({(tb['reason'] or '').replace('COUNCIL ', '')})")


p1 = lab.account(members=ALL, admit=admit_for(True, False, False))
diff_trades(p1, "P1 (st15_c20_9y leads on normal days)")
p2 = lab.account(members=ALL, admit=admit_for(False, True, False))
diff_trades(p2, "P2 (expiry days: c20_9y's line only)")

# (2) merged leader on normal days: c20_9y's trade, replaced by pgb's where pgb changed it, else by st15's
B = lab.books_by_day()
extra = {}
for day in lab.DISCOVERY:
    if day in lab.EXPIRY:
        extra[day] = {"x_stpgb": list(B[day]["c20_9y"]["trades"])}
        continue
    pg = {key(t): t for t in B[day]["pgb_c20_9y"]["trades"]}
    yy = {key(t): t for t in B[day]["c20_9y"]["trades"]}
    out = []
    for t in B[day]["st15_c20_9y"]["trades"]:
        k = key(t)
        if k in pg and k in yy and abs(pg[k]["ret_pct"] - yy[k]["ret_pct"]) > 0.05:
            out.append(pg[k])
        else:
            out.append(t)
    extra[day] = {"x_stpgb": out}
m = lab.account(members=["x_stpgb"] + POOL, extra=extra)
print("\n--- merged normal-day leader (c20_9y + STALL + PGB), pool kept, expiry days as today ---")
lab.summary(m, show=True)
lab.compare(m, base)
print("against P1 alone:")
lab.compare(m, p1)

# (3) neighbours of the stall rule on c20_9y's normal-day paths (trade level, 12 sessions)
ky = [k for k in X.PATHS if k[0] == "c20_9y" and not X.PATHS[k]["expiry_day"]]
rows = []
for T in (600, 900, 1200):
    for PK in (0.05, 0.08, 0.10):
        for BAND in (0.03, 0.04, 0.05):
            rule = X.stall(T, PK, BAND)
            sl = sw = 0.0
            nl = nw = 0
            byday = {}
            for k in ky:
                p = X.PATHS[k]
                new, _, ch = X.apply(rule, p)
                if not ch:
                    continue
                d = new - p["ret_pct"]
                byday[k[1]] = byday.get(k[1], 0.0) + d
                if p["ret_pct"] <= 0:
                    nl += 1; sl += d
                else:
                    nw += 1; sw += d
            rows.append({"after_min": T // 60, "peak_cap": PK, "band": BAND, "losers_cut": nl, "on_losers": round(sl, 1), "winners_cut": nw, "on_winners": round(sw, 1),
                         "net": round(sl + sw, 1), "days_better": sum(v > 0.05 for v in byday.values()), "days_worse": sum(v < -0.05 for v in byday.values())})
print("\n--- stall rule neighbours, c20_9y's 31 normal-day trades with a path (16 Nov not included) ---")
print(pd.DataFrame(rows).to_string(index=False))
