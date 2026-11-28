"""Shared helpers for agent a04_flow (order flow, open interest, the futures book at the entry).

Everything here reads lab only (discovery sessions). No future fields are used in any condition: conditions see the
photograph (w_*), rr and the clock only. ret_pct is used only to SCORE a condition.
"""
import sys

sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

ITEMS = ("oi_own_chg5 oi_own_chg15 oi_own_chg30 oi_other_chg5 oi_other_chg15 oi_other_chg30 oi_net_help5 oi_net_help15 "
         "oi_net_help30 oi_own_chg_open own_oi own_vol_oi own_oi_share own_vs_opp_oi fut_oi_chg5 fut_oi_chg30 fut_buildup "
         "fut_buildup_with pcr pcr_chg30 fut_imb_q fut_imb_o fut_imb_t_chg30 e_fut_imb5 e_fut_ofi60 agg_net agg_with_rs "
         "fut_vol_surge fut_vol_accel fut_vol_vs_norm with_vol_share60 with_vol_share300 cp_vol_tilt60 cp_vol_tilt_chg "
         "opt_book_imb opt_imb_chg30 opt_depth_ratio hk_ratio rest_with_rs rest_opp_rs fut_opp_q fut_opp_o fut_pulled absorb60 "
         "kyle_lambda fut_lead opt_lead basis basis_chg60 e_basis_dev").split()
NUM = [i for i in ITEMS if i not in ("fut_buildup", "fut_buildup_with", "fut_opp_q", "fut_opp_o", "fut_pulled")]
# derived, direction-aware versions of the unsigned items (d = +1 for a call, -1 for a put)
DERIVED = ["pcr_with", "pcr_chg30_with", "basis_with", "rest_ratio", "fut_oi_chg5_abs", "oi_own_minus_other5",
           "oi_own_minus_other15", "oi_own_minus_other30"]
LIVE = ["c20_9y", "c20_9s", "c20_9v", "c20_9x", "c20_9t"]
SIBS = ["c20_9s", "c20_9v", "c20_9x", "c20_9t", "c20_8x", "c20_9e", "c20_9h"]
TWINS = ["tp_c20_9y", "st15_c20_9y", "fx_c20_9y", "pm_c20_9y", "pgb_c20_9y"]
_C = {}


def data():
    """lab.trades() with a few derived columns. One row per closed trade."""
    if "df" in _C:
        return _C["df"]
    df = lab.trades()
    d = np.where(df["rr"] == "CE", 1.0, -1.0)
    df["d"] = d
    df["mode"] = np.where(df["why"].fillna("").str.contains("EXP"), "EXP", np.where(df["why"].fillna("").str.contains("NORM"), "NORM", "?"))
    df["w_pcr_with"] = (df["w_pcr"] - 1.0) * d                 # + = more puts than calls written, for a call buyer
    df["w_pcr_chg30_with"] = df["w_pcr_chg30"] * d             # + = put writing growing faster, for a call buyer
    df["w_basis_with"] = df["w_basis"] * d                     # + = futures premium on our side
    df["w_rest_ratio"] = df["w_rest_opp_rs"] / df["w_rest_with_rs"]   # > 1 = more resting against us at the touch
    df["w_fut_oi_chg5_abs"] = df["w_fut_oi_chg5"].abs()
    for n in ("5", "15", "30"):
        df[f"w_oi_own_minus_other{n}"] = df[f"w_oi_own_chg{n}"] - df[f"w_oi_other_chg{n}"]
    bu = df["w_fut_buildup"].astype("string")
    df["w_fut_fresh_against"] = ((bu == "SHORT-BUILD") & (d > 0)) | ((bu == "LONG-BUILD") & (d < 0))   # fresh positions against us
    df.loc[bu.isna(), "w_fut_fresh_against"] = pd.NA
    df["w_fut_fresh_with"] = ((bu == "LONG-BUILD") & (d > 0)) | ((bu == "SHORT-BUILD") & (d < 0))
    df.loc[bu.isna(), "w_fut_fresh_with"] = pd.NA
    _C["df"] = df
    return df


def book(name, df=None):
    df = data() if df is None else df
    names = [name] if isinstance(name, str) else list(name)
    return df[df["book"].isin(names)].copy()


def shuffle_p(day, ret, mask, n_perm=5000, seed=7):
    """lab.veto_test's shuffle, vectorised: the same NUMBER of trades blocked at random inside each day.
    p = share of shuffles whose blocked sum of ret is <= the observed one."""
    rng = np.random.default_rng(seed)
    day, ret, mask = np.asarray(day), np.asarray(ret, float), np.asarray(mask, bool)
    obs = ret[mask].sum()
    tot = np.zeros(n_perm)
    for dname in np.unique(day):
        sel = day == dname
        k = int(mask[sel].sum())
        if k == 0:
            continue
        v = ret[sel]
        n = len(v)
        if k == n:
            tot += v.sum()
            continue
        idx = np.argsort(rng.random((n_perm, n)), axis=1)[:, :k]
        tot += v[idx].sum(axis=1)
    return float((tot <= obs + 1e-12).mean())


def veto_stats(g, mask, n_perm=5000, seed=7):
    """What blocking `mask` removes from the trades g (one book or several)."""
    mask = np.asarray(pd.Series(mask).fillna(False), bool)
    r = g["ret_pct"].to_numpy(float)
    b = r[mask]
    out = {"n": len(g), "blk": int(mask.sum()), "blk_w": int((b > 0).sum()), "blk_l": int((b <= 0).sum()),
           "blk_sum": round(float(b.sum()), 1), "blk_mean": round(float(b.mean()), 2) if len(b) else np.nan,
           "days": int(g.loc[mask, "day"].nunique()), "kept_mean": round(float(r[~mask].mean()), 2) if (~mask).any() else np.nan,
           "kept_wr": round(float((r[~mask] > 0).mean()), 3) if (~mask).any() else np.nan}
    out["p"] = round(shuffle_p(g["day"].to_numpy(), r, mask, n_perm, seed), 4) if mask.any() else np.nan
    return out


def admit_veto(block, pool_only=None):
    """Account admit from a veto: block(w, t) -> True to BLOCK. A missing item does NOT block (the trade is taken).
    pool_only: if given, the veto applies only to these books."""
    def admit(trig, m, t, taken, books):
        if pool_only is not None and m["book"] not in pool_only:
            return None
        w = t.get("weather_trig") or {}
        try:
            bad = block(w, t)
        except (KeyError, TypeError):
            return None
        return "flow veto" if bad else None
    return admit


def acct(block=None, members=None):
    return lab.account(members=members or LIVE, admit=admit_veto(block) if block else None)


def base():
    if "base" not in _C:
        _C["base"] = lab.account()
    return _C["base"]


def acct_line(res, tag=""):
    s = lab.summary(res)
    c = lab.compare(res, base(), show=False)
    return (f"{tag}: sum {s['sum_pct']:+.1f} (base diff {c['sum_diff']:+.1f}; w/o best {s['sum_without_best_day']:+.1f}), "
            f"days up {s['days_up']}/13, trades {s['trades']} (W {s['winners']} L {s['losers']}), better {c['better']} worse {c['worse']} "
            f"same {c['same']}, signflip p {c['p_signflip']:.3f}"), s, c


# ── trades straight from the account simulator's store, so that a condition written on `w` is evaluated on exactly
#    the dict the engine would see ─────────────────────────────────────────────────────────────────────────────────────
def rows(books):
    """[(day, book, trade dict)] for the named books, in time order inside each day."""
    names = [books] if isinstance(books, str) else list(books)
    B = lab.books_by_day()
    out = []
    for day in lab.DISCOVERY:
        for n in names:
            for t in (B[day].get(n) or {}).get("trades") or []:
                out.append((day, n, t))
    return out


def frame(rws):
    """day, book, ret, mode arrays for scoring (ret is the outcome: scoring only)."""
    return pd.DataFrame({"day": [r[0] for r in rws], "book": [r[1] for r in rws],
                         "ret_pct": [float(r[2].get("ret_pct") or 0.0) for r in rws],
                         "mode": ["EXP" if "EXP" in str(r[2].get("why") or "") else "NORM" for r in rws],
                         "time_in": [r[2].get("time_in") for r in rws]})


def mask(block, rws):
    """block(w, t) -> True to BLOCK, evaluated on each trade's trigger photograph; a missing item does not block."""
    out = []
    for _, _, t in rws:
        w = t.get("weather_trig") or {}
        try:
            out.append(bool(block(w, t)))
        except (KeyError, TypeError):
            out.append(False)
    return np.array(out, bool)


def evaluable(block, rws):
    """how many trades the condition can be evaluated on (no missing item)."""
    k = 0
    for _, _, t in rws:
        w = t.get("weather_trig") or {}
        try:
            block(w, t)
            k += 1
        except (KeyError, TypeError):
            pass
    return k


def D(t):
    """+1 for a call, -1 for a put."""
    return 1.0 if t.get("rr") == "CE" else -1.0
