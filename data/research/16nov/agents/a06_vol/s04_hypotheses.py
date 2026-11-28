"""s04: the charter's two questions as a small fixed family with NATURAL thresholds (0, 1, 'DECAYING'), not fitted ones.
F1 buying into falling implied volatility; F2 the day's range already spent; F3 implied rich against realised;
F4 a quiet tape / other. For each: c20_9y blocked set, within-day shuffle p, the siblings, and every OTHER family in the
engine (is it a buyer-wide effect or a c20 accident?). Vectorised: one load of the trade table."""
import numpy as np
import pandas as pd
from common import lab, day_stats, z_within_day, perm_returns, describe, SIBLINGS

pd.set_option("display.width", 280); pd.set_option("display.max_rows", 600); pd.set_option("display.max_colwidth", 70)


def num(d, k):
    return pd.to_numeric(d["w_" + k], errors="coerce").astype(float)


def lt(k, x):
    return lambda d: (num(d, k) < x).fillna(False).to_numpy()


def gt(k, x):
    return lambda d: (num(d, k) > x).fillna(False).to_numpy()


def le(k, x):
    return lambda d: (num(d, k) <= x).fillna(False).to_numpy()


H = [
    ("F1", "vix_chg5 < 0", lt("vix_chg5", 0)),
    ("F1", "vix_chg15 < 0", lt("vix_chg15", 0)),
    ("F1", "vix_chg30 < 0", lt("vix_chg30", 0)),
    ("F1", "vix_chg_open < 0", lt("vix_chg_open", 0)),
    ("F1", "strad_chg5 < 0", lt("strad_chg5", 0)),
    ("F1", "strad_state == 'DECAYING'", lambda d: (d["w_strad_state"] == "DECAYING").fillna(False).to_numpy().astype(bool)),
    ("F1", "strad_excess <= 0", le("strad_excess", 0)),
    ("F1", "strad_vs_open_pct < 0", lt("strad_vs_open_pct", 0)),
    ("F1", "atm_iv_day_pos < 0.2", lt("atm_iv_day_pos", 0.2)),
    ("F1", "vix_day_pos < 0.2", lt("vix_day_pos", 0.2)),
    ("F1", "atm_iv_chg5 < 0", lt("atm_iv_chg5", 0)),
    ("F1", "opt_iv_chg5 < 0", lt("opt_iv_chg5", 0)),
    ("F2", "range_vs_strad > 1", gt("range_vs_strad", 1)),
    ("F2", "range_vs_strad > 1.5", gt("range_vs_strad", 1.5)),
    ("F2", "day_move_vs_strad > 1", gt("day_move_vs_strad", 1)),
    ("F2", "day_move_vs_strad > 0.5", gt("day_move_vs_strad", 0.5)),
    ("F2", "abs(day_move_vs_strad) > 1", lambda d: (num(d, "day_move_vs_strad").abs() > 1).fillna(False).to_numpy()),
    ("F2", "range_vs_norm > 1", gt("range_vs_norm", 1)),
    ("F2", "range_vs_norm > 1.2", gt("range_vs_norm", 1.2)),
    ("F3", "e_iv_rv > 2", gt("e_iv_rv", 2)),
    ("F3", "e_iv_rv > 3", gt("e_iv_rv", 3)),
    ("F4", "rv5_vs_norm < 1", lt("rv5_vs_norm", 1)),
    ("F4", "rv_ratio < 1", lt("rv_ratio", 1)),
    ("F4", "squeeze < 0.5", lt("squeeze", 0.5)),
    ("F4", "vix_spot_same5 == True", lambda d: (d["w_vix_spot_same5"].astype("boolean") == True).fillna(False).to_numpy().astype(bool)),  # noqa: E712
    ("F4", "cusum == 0", lambda d: (num(d, "cusum") == 0).fillna(False).to_numpy()),
    ("F4", "jump_z > 3", gt("jump_z", 3)),
]

if __name__ == "__main__":
    df = lab.trades()
    df = df[df.family != "account"].sort_values(["book", "day", "sod_in"]).reset_index(drop=True)
    c = df[df.book == "c20_9y"].reset_index(drop=True)
    ds = day_stats(c)
    P = perm_returns(c, 5000, 7)
    r = c.ret_pct.to_numpy()
    sibs = {s: df[df.book == s].reset_index(drop=True) for s in SIBLINGS + ["tp_c20_9y", "st15_c20_9y"]}
    o = df[~df.family.isin(["c20", "c20_twin", "control", "raw", "apex"])].reset_index(drop=True)
    o_dm = (o.ret_pct - o.groupby(["book", "day"]).ret_pct.transform("mean")).to_numpy()
    print("other-family books:", o.book.nunique(), "trades:", len(o), "mean ret", round(o.ret_pct.mean(), 2))
    rows = []
    for fam, label, fn in H:
        mask = fn(c)
        d = describe(mask, c)
        obs = r[mask].sum()
        p = float(((P[:, mask].sum(axis=1)) <= obs + 1e-12).mean()) if mask.any() else np.nan
        _, mu, z = z_within_day(mask, c, ds)
        sib = []
        for s, b in sibs.items():
            m = fn(b)
            sib.append(f"{b[m].ret_pct.mean():+.1f}/{b[~m].ret_pct.mean():+.1f}")
        om = fn(o)
        t = pd.DataFrame({"book": o.book, "m": om, "ret": o.ret_pct})
        per = t.groupby(["book", "m"]).ret.agg(["mean", "count"]).unstack()
        ok = (per[("count", True)] >= 8) & (per[("count", False)] >= 8)
        per = per[ok]
        worse = int((per[("mean", True)] < per[("mean", False)]).sum())
        dd = o_dm[om].mean() - o_dm[~om].mean()
        # the same difference day by day (all other-family trades of one day pooled): on how many days is 'true' worse?
        t["day"] = o.day; t["dm"] = o_dm
        byd = t.groupby(["day", "m"]).dm.mean().unstack()
        byd = byd.dropna()
        dw = int((byd[True] < byd[False]).sum())
        rows.append(dict(F=fam, cond=label, n=d["n"], days=d["days"], win=d["win"], lose=d["lose"], blk_sum=d["sum"], blk_mean=d["mean"],
                         kept_mean=round(float(c[~mask].ret_pct.mean()), 2), z=round(z, 2), p=round(p, 4),
                         sib_blk_vs_kept=" ".join(sib), oth_true=round(float(o.ret_pct[om].mean()), 2), oth_false=round(float(o.ret_pct[~om].mean()), 2),
                         oth_n_true=int(om.sum()), books_worse=f"{worse}/{len(per)}", wd_diff=round(float(dd), 2), days_worse=f"{dw}/{len(byd)}"))
    T = pd.DataFrame(rows)
    print("c20_9y: 88 trades, mean", round(c.ret_pct.mean(), 2), "win rate", round((c.ret_pct > 0).mean(), 3))
    print("sib_blk_vs_kept = mean of blocked / mean of kept on c20_9s, c20_9v, c20_9x, c20_9t, tp_c20_9y, st15_c20_9y")
    print("oth_* = all trades of the books of other families (not c20, not controls); books_worse = books (>= 8 trades each side) whose mean is")
    print("lower when the condition is true; wd_diff = (true - false) after removing each book-day's own mean; days_worse = days on which true < false\n")
    print(T.to_string(index=False))
    T.to_csv(__file__.replace("s04_hypotheses.py", "hypotheses.csv"), index=False)
    print("\nfixed family size:", len(H), " Bonferroni level for 0.05:", round(0.05 / len(H), 4))
