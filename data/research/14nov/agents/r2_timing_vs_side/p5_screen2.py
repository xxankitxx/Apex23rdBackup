"""pass 5 (FOUND labels only): timing cells (two-way) and side rules inside the good timing cells."""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
A = pd.read_parquet(os.path.join(HERE, "screen_found.parquet"))


def dayt(x, day):
    d = pd.Series(x).groupby(np.asarray(day)).mean()
    return round(d.mean(), 2), round(d.mean() / (d.std(ddof=1) / np.sqrt(len(d))), 2) if len(d) > 2 else np.nan, len(d)


SIDE = {"fade20": lambda d: d.fade20, "follow20": lambda d: -d.fade20, "fade60": lambda d: d.fade60, "skew_rel": lambda d: np.sign(d.skew_rel),
        "ivgap_rel": lambda d: np.sign(d.ivgap_rel), "ivgap_atm_rel": lambda d: np.sign(d.ivgap_atm_rel), "vwap_fade": lambda d: -np.sign(d.vwap_d),
        "daypos": lambda d: np.sign(d.daypos), "sis_lead": lambda d: np.sign(d.sis_lead5), "hw_lead": lambda d: np.sign(d.hw_lead5)}

for typ in ("normal", "expiry"):
    S = A[A.typ == typ].copy()
    print(f"\n##### {typ}: rows {len(S)}, days {S.day.nunique()}, base avg {S.avg.mean():.2f}")
    # absolute thresholds (usable in a generator): stretch20 / er20 / stretch60 levels
    for c, cuts in (("stretch20", [0, .1, .2, .3, .4, .6, 9]), ("stretch60", [0, .15, .3, .45, .6, .8, 9]), ("er20", [0, .1, .2, .3, .4, .5, 1.1]),
                    ("thp", None), ("v15", None)):
        b = pd.cut(S[c], cuts) if cuts else pd.qcut(S[c], 5)
        g = S.groupby(b, observed=True)
        print(f"  {c}: " + "  ".join(f"{k}: n={len(v)} avg={v.avg.mean():.2f} d={v.day.nunique()}" for k, v in g))
    S["hh"] = (555 + S.minute) // 60
    print("  by hour: " + "  ".join(f"{k}: {v.avg.mean():.2f}" for k, v in S.groupby("hh")))
    if typ == "normal":
        print("  by dte: " + "  ".join(f"{k}: {v.avg.mean():.2f}" for k, v in S.groupby("dte")))
    # two-way: er20 x stretch20 and stretch20 x dte
    S["er_b"] = pd.cut(S.er20, [0, .2, .35, .5, 1.1]); S["st_b"] = pd.cut(S.stretch20, [0, .2, .35, .5, 9])
    print(S.pivot_table(index="er_b", columns="st_b", values="avg", aggfunc="mean", observed=True).round(2).to_string())
    print(S.pivot_table(index="er_b", columns="st_b", values="avg", aggfunc="size", observed=True).to_string())
    # side rules inside timing cells
    cells = {"all": S.avg == S.avg, "st20>=.35": S.stretch20 >= .35, "er20>=.35": S.er20 >= .35, "st20>=.35&er>=.35": (S.stretch20 >= .35) & (S.er20 >= .35),
             "st60>=.45": S.stretch60 >= .45, "v15 low q1": S.v15 <= S.v15.quantile(.2), "m 60-240": (S.minute >= 60) & (S.minute < 240)}
    rows = []
    for cn, msk in cells.items():
        T = S[msk]
        r = dict(cell=cn, n=len(T), days=T.day.nunique(), avg=round(T.avg.mean(), 2))
        for k, f in SIDE.items():
            s = f(T).fillna(0.0).to_numpy()
            ch = np.where(s > 0, T.CE, np.where(s < 0, T.PE, np.nan))
            mu, t, nd = dayt(s * T["diff"].to_numpy() / 2, T.day)
            r[k] = f"{np.nanmean(ch):+.2f} ({t:+.1f})"
        rows.append(r)
    print("  per trade of the chosen side (day-clustered t of the gain over a coin):")
    print(pd.DataFrame(rows).to_string(index=False))
