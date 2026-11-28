"""s15: how solid is 'do not take a shadow book's trigger while the straddle is spiking'? Books of the t28, lvl, spot and
edge families (46 books), each pooled behind the live pool. Variants of the one condition on the shadow's own trigger:
threshold sensitivity, the engine's own SPIKE state, and two dull alternatives that could explain it away
(expiry day, first half-hour). Per variant: books helped / hurt against blind admission, mean change, and the
day-by-day change averaged over the books (is it many days or one?)."""
import time
import numpy as np
import pandas as pd
from common import lab, slim

T0 = time.time()
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 600)
df = slim()
fam_of = df.groupby("book").family.first().to_dict()
LIVE = set(lab.LIVE_POOL)
base = lab.account()
DAYS = sorted(base)


def g(t, k):
    v = (t.get("weather_trig") or {}).get(k)
    return None if v is None or v != v else v


VARS = {
    "strad_excess > 3": lambda t: g(t, "strad_excess") is not None and g(t, "strad_excess") > 3,
    "strad_excess > 5": lambda t: g(t, "strad_excess") is not None and g(t, "strad_excess") > 5,
    "strad_excess > 8": lambda t: g(t, "strad_excess") is not None and g(t, "strad_excess") > 8,
    "strad_excess > 10": lambda t: g(t, "strad_excess") is not None and g(t, "strad_excess") > 10,
    "strad_chg5 > 5": lambda t: g(t, "strad_chg5") is not None and g(t, "strad_chg5") > 5,
    "strad_state SPIKE CE/PE": lambda t: g(t, "strad_state") in ("SPIKE CE", "SPIKE PE"),
    "strad_excess <= 5 (the opposite)": lambda t: g(t, "strad_excess") is not None and g(t, "strad_excess") <= 5,
    "expiry day (dte == 0)": lambda t: g(t, "dte") == 0,
    "first 30 minutes": lambda t: g(t, "mins_open") is not None and g(t, "mins_open") < 30,
    "strad_excess > 5 and not expiry day": lambda t: g(t, "strad_excess") is not None and g(t, "strad_excess") > 5 and g(t, "dte") != 0,
    "strad_excess > 5 and expiry day": lambda t: g(t, "strad_excess") is not None and g(t, "strad_excess") > 5 and g(t, "dte") == 0,
}


def mk(block):
    def admit(trig, m, t, taken, books):
        if m["book"] in LIVE:
            return None
        return "blocked" if block(t) else None
    return admit


books = [b for b in sorted(fam_of) if fam_of[b] in ("t28", "lvl", "spot", "edge") and "c20" not in b]
blind = {b: lab.account(members=lab.LIVE_POOL + [b]) for b in books}
print("books:", len(books), {f: sum(1 for b in books if fam_of[b] == f) for f in ("t28", "lvl", "spot", "edge")})
bl = np.array([[blind[b][d]["ret_day_pct"] - base[d]["ret_day_pct"] for d in DAYS] for b in books])
print("blind admission against the baseline: mean over books", round(bl.sum(axis=1).mean(), 1), "; books above the baseline", int((bl.sum(axis=1) > 0).sum()))
rows = []
for nm, blk in VARS.items():
    if time.time() - T0 > 165:
        print("time cap; stopped before", nm)
        break
    ad = mk(blk)
    D = np.array([[lab.account(members=lab.LIVE_POOL + [b], admit=ad, days=[d])[d]["ret_day_pct"] - blind[b][d]["ret_day_pct"] for d in DAYS] for b in books])
    tot = D.sum(axis=1)
    dm = D.mean(axis=0)
    vs_base = (D + bl).sum(axis=1)
    rows.append(dict(refuse_shadow_if=nm, helps=int((tot > 1e-9).sum()), hurts=int((tot < -1e-9).sum()), mean_change=round(tot.mean(), 1), median_change=round(float(np.median(tot)), 1),
                     books_above_base=int((vs_base > 0).sum()), mean_vs_base=round(vs_base.mean(), 1),
                     days_up=int((dm > 0.05).sum()), days_down=int((dm < -0.05).sum()), by_day=" ".join(f"{d[5:]}:{v:+.0f}" for d, v in zip(DAYS, dm) if abs(v) > 0.5)))
R = pd.DataFrame(rows)
print("\nchange against BLIND admission of the same book (helps / hurts = books); days_up / days_down = days on which the book-average change is + / -")
print(R.to_string(index=False))
R.to_csv(__file__.replace("s15_spike_robust.py", "spike_robust.csv"), index=False)
print("variants:", len(R), " elapsed", round(time.time() - T0), "s")
