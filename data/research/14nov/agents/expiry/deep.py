"""Index-level check on the PRE-HOLDOUT four-year set (1-minute futures, Nov 2022 to 13 Nov 2024, h4.pkl, read only):
on expiry days, does the index CONTINUE or REVERSE after an L-minute move of z day-sigmas?  Forward move H minutes
after the signal, signed in the trade's direction (follow), in points and in day-sigmas; t across days. Normal days
as a control. Nothing from the holdout year (14 Nov 2024 - 13 Nov 2025) or later is read."""
import sys, pickle
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import h4

S = pickle.load(open(h4.PKL, "rb"))
S = [d for d in S if d["day"] < "2024-11-14" and d.get("em")]
print("sessions", len(S), "expiry", sum(bool(d["dte0"]) for d in S), S[0]["day"], S[-1]["day"])


def events(c, em, L, thr, gap, m0=1, m1=324):
    z = np.full(len(c), np.nan); z[L:] = (c[L:] - c[:-L]) / em
    out = []; last = {1: -10 ** 6, -1: -10 ** 6}
    prev = {1: False, -1: False}
    for b in range(max(L, m0), min(m1, len(c) - 1) + 1):
        for sg in (1, -1):
            on = (sg * z[b]) >= thr
            if on and not prev[sg] and b - last[sg] >= gap:
                out.append((b, sg)); last[sg] = b
            prev[sg] = on
    return out


rows = []
for d in S:
    c = np.asarray(d["c"], float); em = float(d["em"])
    for L in (10, 20, 30, 60):
        for thr in (0.3, 0.45, 0.6):
            for b, sg in events(c, em, L, thr, L):
                r = dict(day=d["day"], exp=bool(d["dte0"]), L=L, thr=thr, b=b, sg=sg)
                for H in (10, 20, 30):
                    r[f"f{H}"] = sg * (c[min(b + H, len(c) - 1)] - c[b]) / em
                    seg = sg * (c[b:min(b + H, len(c) - 1) + 1] - c[b]) / em
                    r[f"mfe{H}"] = seg.max(); r[f"mae{H}"] = -seg.min()
                rows.append(r)
E = pd.DataFrame(rows)
E["tod"] = pd.cut(E.b, [0, 75, 165, 255, 330], labels=["09:15-10:30", "10:30-12:00", "12:00-13:30", "13:30-14:45"])
out = []
for (ex, L, thr), g in E.groupby(["exp", "L", "thr"]):
    dd = g.groupby("day").f20.mean()
    out.append(dict(expiry=ex, L=L, thr=thr, events=len(g), days=g.day.nunique(), f10=round(g.f10.mean(), 3), f20=round(g.f20.mean(), 3),
                    f30=round(g.f30.mean(), 3), hit20=round(100 * (g.f20 > 0).mean(), 1), t20_days=round(dd.mean() / (dd.std(ddof=1) / np.sqrt(len(dd))), 2),
                    mfe20=round(g.mfe20.mean(), 3), mae20=round(g.mae20.mean(), 3)))
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500)
print(pd.DataFrame(out).to_string(index=False))
print("\nexpiry days by time of day (L=20, thr 0.3 and 0.45):")
g = E[E.exp & (E.L == 20) & (E.thr.isin([0.3, 0.45]))]
print(g.groupby(["thr", "tod"]).agg(n=("f20", "size"), f20=("f20", "mean"), hit=("f20", lambda x: 100 * (x > 0).mean()), mfe=("mfe20", "mean"), mae=("mae20", "mean")).round(3).to_string())
g = E[E.exp & (E.L == 10) & (E.thr == 0.3)]
print(g.groupby(["tod"]).agg(n=("f20", "size"), f20=("f20", "mean"), hit=("f20", lambda x: 100 * (x > 0).mean())).round(3).to_string())
# by year
E["yr"] = E.day.str[:4]
g = E[E.exp & (E.L.isin([10, 20])) & (E.thr == 0.3)]
print(g.groupby(["L", "yr"]).agg(n=("f20", "size"), days=("day", "nunique"), f20=("f20", "mean"), hit=("f20", lambda x: 100 * (x > 0).mean())).round(3).to_string())
E.to_parquet(r"D:\ApexOptions\data\research\14nov\agents\expiry\deep_events.parquet")
