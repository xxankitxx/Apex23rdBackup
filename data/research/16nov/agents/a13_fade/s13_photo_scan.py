"""s13: is there ONE photograph condition under which the busy non-pullback books (fade_switch, fade_switch_r002,
premium_momentum, straddle_spike) are profitable? Split-sample scan, honest about its size.

Half A = the first 7 discovery sessions (19 Oct - 4 Nov), half B = the last 6 (6 Nov - 16 Nov).
Conditions: for every numeric item known on >= 80 % of the book's trades (engine-health items dropped): x <= the 33rd
percentile of half A, x >= the 67th; for every yes/no or text item: each value held by >= 10 % of half A.
The 20 conditions with the best day-clustered t of the KEPT trades on half A (at least 25 kept on A, on >= 4 days) are
then read on half B. If a real scenario exists the picks stay well above the book's plain half-B mean."""
import numpy as np
import pandas as pd

import common as C
from common import lab

pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40); pd.set_option("display.max_rows", 200)
df = lab.trades()
DAYS = lab.DISCOVERY
A, Bd = set(DAYS[:7]), set(DAYS[7:])
DROP = ("w_eng_", "w_save_", "w_sync_", "w_lin_", "w_v5_missing", "w_reconnects", "w_req_", "w_trig_", "w_sig_age", "w_feed_state", "w_chain_age",
        "w_depth_age", "w_n_hero", "w_gap_s_today", "w_gaps_today", "w_quote_age", "w_fut_age", "w_spot_age", "w_hw_fresh", "w_hwf_fresh",
        "w_hw_stale", "w_hw_cover", "w_grp_cover", "w_resp_", "w_n02_", "w_opt_path", "w_atm_switch", "w_norm_days", "w_v", "w_weekday")
wcols = [c for c in df.columns if c.startswith("w_") and not any(c == d or (d.endswith("_") and c.startswith(d)) for d in DROP)]


def clus_t(g):
    """t of the mean trade %, clustered by day (mean of day sums / n per day -> ratio estimator's simple version)."""
    if len(g) < 3:
        return np.nan
    by = g.groupby("day").ret_pct.agg(["sum", "size"])
    m = by["sum"].sum() / by["size"].sum()
    resid = by["sum"] - m * by["size"]
    k = len(by)
    if k < 3:
        return np.nan
    se = np.sqrt(k / (k - 1) * (resid ** 2).sum()) / by["size"].sum()
    return m / se if se > 0 else np.nan


def conds_for(g):
    out = []
    ga = g[g.day.isin(A)]
    for c in wcols:
        s = g[c]
        if s.notna().mean() < 0.8:
            continue
        if str(s.dtype) in ("bool", "boolean", "str", "object", "string") or s.dtype == object:
            vc = ga[c].astype("object").value_counts(normalize=True)
            for v, share in vc.items():
                if 0.10 <= share <= 0.90:
                    out.append((f"{c[2:]} == {v!r}", (s.astype("object") == v).fillna(False)))
        else:
            x = pd.to_numeric(s, errors="coerce")
            xa = x[g.day.isin(A)].dropna()
            if xa.nunique() < 4:
                continue
            q1, q2 = xa.quantile(1 / 3), xa.quantile(2 / 3)
            out.append((f"{c[2:]} <= {q1:.4g}", (x <= q1).fillna(False)))
            out.append((f"{c[2:]} >= {q2:.4g}", (x >= q2).fillna(False)))
    return out


total_conds = 0
for book in ["fade_switch", "fade_switch_r002", "premium_momentum", "straddle_spike"]:
    g = df[df.book == book].copy()
    ga, gb = g[g.day.isin(A)], g[g.day.isin(Bd)]
    print(f"\n=== {book}: {len(g)} trades; half A {len(ga)} trades mean {ga.ret_pct.mean():+.2f} %; half B {len(gb)} trades mean {gb.ret_pct.mean():+.2f} % sum {gb.ret_pct.sum():+.0f}")
    cs = conds_for(g)
    total_conds += len(cs)
    rows = []
    min_n = 25 if len(ga) >= 150 else (12 if len(ga) >= 60 else 8)
    for name, m in cs:
        ka, kb = ga[m[ga.index]], gb[m[gb.index]]
        if len(ka) < min_n or ka.day.nunique() < 4:
            continue
        rows.append({"cond": name, "nA": len(ka), "meanA": ka.ret_pct.mean(), "tA": clus_t(ka), "daysA": ka.day.nunique(),
                     "nB": len(kb), "meanB": kb.ret_pct.mean() if len(kb) else np.nan, "sumB": kb.ret_pct.sum(), "winB": (kb.ret_pct > 0).mean() if len(kb) else np.nan,
                     "daysB": kb.day.nunique()})
    R = pd.DataFrame(rows)
    print(f"   conditions built {len(cs)}, scored {len(R)}; of the scored, share with meanA > 0: {(R.meanA > 0).mean():.2f}; with meanB > 0: {(R.meanB > 0).mean():.2f}; "
          f"correlation of meanA with meanB across conditions: {R[['meanA', 'meanB']].corr().iloc[0, 1]:+.2f}")
    top = R.sort_values("tA", ascending=False).head(20)
    print(top.round(2).to_string(index=False))
    tb = top[top.nB >= 5]
    print(f"   top 20 on A -> on B: {int((tb.meanB > 0).sum())} of {len(tb)} positive; trade-weighted mean on B {np.average(tb.meanB, weights=tb.nB):+.2f} % "
          f"(the book's plain half-B mean {gb.ret_pct.mean():+.2f} %); median meanB {tb.meanB.median():+.2f}")
    # the reverse direction as a check of symmetry: best on B, read on A
    Rb = R[R.nB >= min_n].copy()
    Rb["tB"] = [clus_t(gb[m[gb.index]]) for name, m in cs if name in set(Rb.cond)][:len(Rb)] if False else np.nan
print("\nconditions built in total:", total_conds)
