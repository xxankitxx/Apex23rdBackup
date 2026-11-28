"""s14b (part 2 of s14, run on its own because of the three-minute cap): the straddle-spike state as a scenario for
ADMITTING other books. Every shadow book is pooled BEHIND the live pool, once blindly and once with one condition on
the shadow's own trigger: take it only if w['strad_excess'] <= 5 (a missing item is taken). The c20 books are never
filtered here. Paired comparison over the books."""
import time
import pandas as pd
from common import lab, slim

T0 = time.time()
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 600)
df = slim()
df = df[~df.family.isin(["account", "raw", "apex", "control"])].reset_index(drop=True)
fam_of = df.groupby("book").family.first().to_dict()
base = lab.account()
bs = lab.summary(base)["sum_pct"]
LIVE = set(lab.LIVE_POOL)


def admit(trig, m, t, taken, books):
    if m["book"] in LIVE:
        return None
    ex = (t.get("weather_trig") or {}).get("strad_excess")
    if ex is not None and ex == ex and ex > 5:
        return "straddle spiking"
    return None


def diff(new, old):
    d = [new[x]["ret_day_pct"] - old[x]["ret_day_pct"] for x in sorted(new)]
    return round(sum(d), 1), sum(v > 1e-9 for v in d), sum(v < -1e-9 for v in d)


books = [b for b in sorted(fam_of) if b not in LIVE and "c20" not in b]
rows = []
for b in books:
    if time.time() - T0 > 160:
        print("  time cap reached after", len(rows), "books of", len(books))
        break
    r0 = lab.account(members=lab.LIVE_POOL + [b])
    r1 = lab.account(members=lab.LIVE_POOL + [b], admit=admit)
    s0, s1 = lab.summary(r0), lab.summary(r1)
    d0, d1, df_ = diff(r0, base), diff(r1, base), diff(r1, r0)
    rows.append(dict(book=b, family=fam_of[b], blind=s0["sum_pct"], blind_vs_base=d0[0], blind_b=d0[1], blind_w=d0[2], n_blind=s0["owners"].get(b, 0),
                     filt=s1["sum_pct"], filt_vs_base=d1[0], filt_b=d1[1], filt_w=d1[2], n_filt=s1["owners"].get(b, 0),
                     filt_wo_best=s1["sum_without_best_day"], filt_vs_blind=df_[0], fb=df_[1], fw=df_[2]))
R = pd.DataFrame(rows)
R.to_csv(__file__.replace("s14b_spike_admit.py", "spike_admit.csv"), index=False)
print("  baseline live account:", bs, " (without best day 403.5)")
print("  books tested:", len(R), "; blind admission beats the baseline for", int((R.blind_vs_base > 0).sum()),
      "; filtered admission beats the baseline for", int((R.filt_vs_base > 0).sum()))
print("  the filter improves on blind admission for", int((R.filt_vs_blind > 0).sum()), "books, hurts", int((R.filt_vs_blind < 0).sum()),
      ", no change", int((R.filt_vs_blind == 0).sum()), "; median change", round(R.filt_vs_blind.median(), 1), "; mean", round(R.filt_vs_blind.mean(), 1))
print("  by family (mean blind_vs_base, mean filt_vs_base, books where the filter helps / hurts):")
for fam, g in R.groupby("family"):
    print(f"    {fam:9s} n {len(g):2d}  blind {g.blind_vs_base.mean():+7.1f}  filtered {g.filt_vs_base.mean():+7.1f}  helps {int((g.filt_vs_blind > 0).sum())} hurts {int((g.filt_vs_blind < 0).sum())}")
print("\n  the 15 best filtered admissions (blind_b / blind_w = days better / worse than the baseline):")
print(R.sort_values("filt_vs_base", ascending=False).head(15).to_string(index=False))
print("elapsed", round(time.time() - T0), "s")
