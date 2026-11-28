"""gk: shared loader for agent a01_greeks. Adds the buyer's-mathematics columns (m_*) to lab.trades().

Every m_* column is computed ONLY from photograph items taken at the trigger (w_*), so it is known before the trade.

The mathematics (per trade, all at the trigger):
  A        premium paid (w_premium);  s = spread in points (w_spread_pct * A / 100)
  need10   points the MID must rise so that the BID is 10 % above the price paid at the ASK:  0.10*A + s
  x10(t)   index points the forward must move in the trade's favour within t minutes for that, after theta:
             |delta|*x + 0.5*gamma*x^2 = need10 + |theta_min|*t        (solved for x; t = 5 and 15)
  xstop    index points against the trade that take the premium to the -15 % stop:  |delta|*x - 0.5*gamma*x^2 = 0.15*A
  sig1     what the market is delivering: 1-minute standard deviation of the index in points = w_speed15 * sqrt(pi/2)
           (w_speed15 is the mean |1-min move| over the last 15 min)
  z10_5, z10_15   x10(t) / (sig1*sqrt(t)): how many "sigmas of recent movement" the +10 % target is away
  p10_15   2*(1 - Phi(z10_15)): chance a driftless index moving as it has been TOUCHES the target inside 15 minutes
  zstop1, zstop5  xstop / sig1, xstop / (sig1*sqrt(5)): the stop's room in 1- and 5-minute sigmas
  pstop_5  2*(1 - Phi(zstop5)): chance pure noise touches the stop within 5 minutes
  er_need15   x10(15) / (15*w_speed15): the trend efficiency the next 15 minutes must have (net move / path)
  er_gap      er_need15 - w_er30 (the efficiency needed minus the efficiency delivered over the last 30 min)
  x10_rng15   x10(15) / w_range15: the target as a share of the last 15 minutes' high-low range
  theta15_pct  15 minutes of theta as % of premium (= 15 * w_theta_pct);  cost15_pct = theta15_pct + spread %
  iv_rv_own   the option's own IV / realised vol of the last 5 min (w_rv5, same annualisation): > 1 = rich
  iv_rv15     the option's own IV / w_e_rv15
  imp_vs_real  implied 1-min sd of the index (iv * F / sqrt(252*375) / 100) / sig1
  gamma_rent  0.5*gamma*sig1^2 / |theta_min|: what gamma earns per minute from the movement delivered / what theta costs
  edge15_pct  expected 15-min P&L of holding, as % of premium, if the index keeps moving as it has with NO drift:
              (0.5*gamma*15*sig1^2 - 15*|theta| - s) / A
"""
import math
import sys

sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import norm  # noqa: E402

C20 = ["c20_9y", "c20_9s", "c20_9v", "c20_9x", "c20_9t"]
TWINS = ["st15_c20_9y", "tp_c20_9y", "pgb_c20_9y", "pm_c20_9y", "fx_c20_9y", "fr_c20_9y", "rx_c20_9y", "lw_c20_9y"]
OLD = ["c20_8x", "c20_9e", "c20_9h"]

RAW = ["delta_abs", "gamma", "theta_min_abs", "theta_pct", "theta_be15", "theta_be", "theta_ratio", "vega", "vanna_with", "gearing",
       "extrinsic_pct", "intrinsic", "extrinsic", "moneyness_pts", "moneyness_pct", "gamma_theta", "gamma_1pct", "premium", "spread_pct",
       "spread_be_pts", "iv_vs_med", "opt_iv_vs_atm", "e_iv_rv", "e_rv15", "e_iv_atm", "atm_iv_chg1", "atm_iv_chg5", "opt_iv_chg1",
       "opt_iv_chg5", "atm_iv_day_pos", "po_up1", "po_up5", "po_up15", "po_dn15", "po_ever", "po_a", "po_b", "prem_chg1_pct",
       "prem_chg5_pct", "prem_chg15_pct", "prem_off_hi15_pct", "prem_pos15", "prem_rv5", "prem_resp1", "iv_in", "vomma", "svi_res",
       "iv_spot_corr15", "strad_vs_open_pct", "strad_chg5", "strad_excess", "opp_prem_chg5_pct", "opp_iv_chg1", "e_iv_chg5", "vix",
       "skew_atm", "skew_chg5", "term_atm", "term_chg5", "fly100", "rr100", "hrs_to_expiry", "resp_beta10", "resp_beta60", "resp_h_ratio",
       "resp_resid_sd60_pts", "charm_min", "sl_room_up_pct", "sl_room_dn_pct"]
MKT = ["speed15", "range15", "rv1", "rv5", "rv_ratio", "range_vs_strad", "day_move_vs_strad", "rv5_vs_norm", "sigma15", "atr1_15", "range5",
       "range60", "rv15_spot", "kv", "kvt", "range_vs_norm"]
MATH = ["m_need10_pct", "m_x10_5", "m_x10_15", "m_xstop", "m_sig1", "m_z10_5", "m_z10_15", "m_p10_15", "m_zstop1", "m_zstop5", "m_pstop_5",
        "m_er_need15", "m_er_gap", "m_x10_rng15", "m_theta15_pct", "m_cost15_pct", "m_iv_rv_own", "m_iv_rv15", "m_imp_vs_real",
        "m_gamma_rent", "m_edge15_pct", "m_rr_idx"]


def _solve_up(dl, gm, need):
    """x >= 0 with dl*x + 0.5*gm*x^2 = need."""
    dl, gm, need = np.asarray(dl, float), np.asarray(gm, float), np.asarray(need, float)
    disc = dl * dl + 2.0 * gm * need
    with np.errstate(all="ignore"):
        x = np.where(gm > 1e-9, (-dl + np.sqrt(disc)) / gm, need / dl)
    return x


def _solve_dn(dl, gm, loss):
    """x >= 0 with dl*x - 0.5*gm*x^2 = loss (the delta shrinks as the option goes against you)."""
    dl, gm, loss = np.asarray(dl, float), np.asarray(gm, float), np.asarray(loss, float)
    disc = dl * dl - 2.0 * gm * loss
    with np.errstate(all="ignore"):
        x = np.where((gm > 1e-9) & (disc >= 0), (dl - np.sqrt(np.maximum(disc, 0))) / gm, loss / dl)
    return x


def add_math(df):
    d = df.copy()
    A = d["w_premium"].astype(float)
    s = d["w_spread_pct"].astype(float) * A / 100.0
    dl = d["w_delta"].astype(float).abs()
    gm = d["w_gamma"].astype(float)
    th = d["w_theta_min"].astype(float).abs()
    spd = d["w_speed15"].astype(float)
    F = d["fut_in"].astype(float).where(d["fut_in"].notna(), d["spot_in"].astype(float))
    need = 0.10 * A + s
    d["m_need10_pct"] = 100.0 * need / A
    d["m_x10_5"] = _solve_up(dl, gm, need + 5 * th)
    d["m_x10_15"] = _solve_up(dl, gm, need + 15 * th)
    d["m_xstop"] = _solve_dn(dl, gm, 0.15 * A)
    sig1 = spd * math.sqrt(math.pi / 2.0)
    d["m_sig1"] = sig1
    d["m_z10_5"] = d["m_x10_5"] / (sig1 * math.sqrt(5))
    d["m_z10_15"] = d["m_x10_15"] / (sig1 * math.sqrt(15))
    d["m_p10_15"] = 2.0 * (1.0 - norm.cdf(d["m_z10_15"]))
    d["m_zstop1"] = d["m_xstop"] / sig1
    d["m_zstop5"] = d["m_xstop"] / (sig1 * math.sqrt(5))
    d["m_pstop_5"] = 2.0 * (1.0 - norm.cdf(d["m_zstop5"]))
    d["m_er_need15"] = d["m_x10_15"] / (15.0 * spd)
    d["m_er_gap"] = d["m_er_need15"] - d["w_er30"].astype(float)
    d["m_x10_rng15"] = d["m_x10_15"] / d["w_range15"].astype(float)
    d["m_theta15_pct"] = 15.0 * d["w_theta_pct"].astype(float)
    d["m_cost15_pct"] = d["m_theta15_pct"] + d["w_spread_pct"].astype(float)
    iv = d["iv_in"].astype(float)
    d["m_iv_rv_own"] = iv / d["w_rv5"].astype(float)
    d["m_iv_rv15"] = iv / d["w_e_rv15"].astype(float)
    imp1 = iv / 100.0 * F / math.sqrt(252.0 * 375.0)
    d["m_imp_vs_real"] = imp1 / sig1
    d["m_gamma_rent"] = 0.5 * gm * sig1 * sig1 / th
    d["m_edge15_pct"] = 100.0 * (0.5 * gm * 15.0 * sig1 * sig1 - 15.0 * th - s) / A
    d["m_rr_idx"] = d["m_x10_15"] / d["m_xstop"]
    # direction-free versions of the signed raw items
    d["w_delta_abs"] = dl
    d["w_theta_min_abs"] = th
    sgn = np.where(d["rr"] == "CE", 1.0, -1.0)
    d["w_vanna_with"] = d["w_vanna"].astype(float) * sgn
    d["w_iv_in"] = iv
    d["hit10"] = (d["peak_pts"].astype(float) >= 0.10 * d["entry"].astype(float)).astype(float)
    d["stopped"] = d["reason"].astype(str).str.contains(" SL").astype(float)
    d["exp"] = d["day"].isin(lab.EXPIRY)
    return d


def load():
    return add_math(lab.trades())


def fast_books():
    """lab.books_by_day() holds all 124 books (110 MB, a minute to load). The account simulator only reads the pool's
    books, so keep a copy with the c20 family and its twins only in THIS folder and hand it to lab. Same trades, same
    simulator; only the loading time changes. Discovery sessions only (it is cut from lab's own discovery file)."""
    import os
    import pickle
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cache_c20_books.pkl")
    if not os.path.exists(p):
        B = lab.books_by_day()
        keep = set(C20 + TWINS + OLD + ["conductor"])
        slim = {day: {n: v for n, v in bk.items() if n in keep} for day, bk in B.items()}
        with open(p, "wb") as fh:
            pickle.dump(slim, fh, protocol=pickle.HIGHEST_PROTOCOL)
    with open(p, "rb") as fh:
        lab._C["bbd"] = pickle.load(fh)
    assert not (set(lab._C["bbd"]) & set(lab.SEALED))
    return lab._C["bbd"]


def namespace(df):
    """{name: numpy array} for evaluating a condition written as text: photograph items WITHOUT the w_ prefix, the m_*
    mathematics, and is_ce. Non-numeric items are passed as object arrays."""
    ns = {}
    for c in df.columns:
        if c.startswith("w_"):
            v = df[c]
            try:
                ns[c[2:]] = pd.to_numeric(v, errors="raise").astype(float).values
            except (ValueError, TypeError):
                ns[c[2:]] = v.astype(object).values
        elif c.startswith("m_"):
            ns[c] = df[c].values.astype(float)
    ns["is_ce"] = (df["rr"] == "CE").values
    return ns


def block_mask(df, expr, ns=None):
    """True where the veto `expr` (text) blocks. A missing item makes the comparison False: the trade is NOT blocked."""
    with np.errstate(all="ignore"):
        m = eval(expr, {"np": np}, ns if ns is not None else namespace(df))
    return np.asarray(m, bool)


_NUM = (int, float, np.integer, np.floating)
_NAN = float("nan")


def w_namespace(w, t):
    """The same names for ONE trade from its photograph dict (for an admit function). Missing -> nan."""
    ns = {}
    for k, v in w.items():
        if isinstance(v, bool) or isinstance(v, np.bool_):
            ns[k] = float(v)
        elif isinstance(v, _NUM):
            ns[k] = float(v)
        elif v is None:
            ns[k] = _NAN
        else:
            ns[k] = v

    def g(k):
        v = ns.get(k, _NAN)
        return v if isinstance(v, float) else _NAN
    A, sp_pct, dl, gm, th, spd = g("premium"), g("spread_pct"), abs(g("delta")), g("gamma"), abs(g("theta_min")), g("speed15")
    s = sp_pct * A / 100.0
    need = 0.10 * A + s
    sig1 = spd * math.sqrt(math.pi / 2.0)
    ok = sig1 == sig1 and sig1 > 0
    with np.errstate(all="ignore"):
        x5, x15 = float(_solve_up(dl, gm, need + 5 * th)), float(_solve_up(dl, gm, need + 15 * th))
        xs = float(_solve_dn(dl, gm, 0.15 * A))
        ns.update(m_need10_pct=100.0 * need / A if A else _NAN, m_x10_5=x5, m_x10_15=x15, m_xstop=xs, m_sig1=sig1,
                  m_z10_5=x5 / (sig1 * math.sqrt(5)) if ok else _NAN, m_z10_15=x15 / (sig1 * math.sqrt(15)) if ok else _NAN,
                  m_zstop1=xs / sig1 if ok else _NAN, m_zstop5=xs / (sig1 * math.sqrt(5)) if ok else _NAN,
                  m_er_need15=x15 / (15.0 * spd) if ok else _NAN, m_er_gap=(x15 / (15.0 * spd) - g("er30")) if ok else _NAN,
                  m_x10_rng15=x15 / g("range15") if g("range15") else _NAN, m_theta15_pct=15.0 * g("theta_pct"),
                  m_cost15_pct=15.0 * g("theta_pct") + sp_pct, m_rr_idx=x15 / xs if xs else _NAN)
        ns["m_p10_15"] = 2.0 * (1.0 - float(norm.cdf(ns["m_z10_15"]))) if ns["m_z10_15"] == ns["m_z10_15"] else _NAN
        ns["m_pstop_5"] = 2.0 * (1.0 - float(norm.cdf(ns["m_zstop5"]))) if ns["m_zstop5"] == ns["m_zstop5"] else _NAN
        iv = float(t.get("iv_in")) if t.get("iv_in") is not None else _NAN
        ns["m_iv_rv_own"] = iv / g("rv5") if g("rv5") else _NAN
        ns["m_iv_rv15"] = iv / g("e_rv15") if g("e_rv15") else _NAN
        F = float(t.get("fut_in")) if t.get("fut_in") is not None else (float(t.get("spot_in")) if t.get("spot_in") is not None else _NAN)
        ns["m_imp_vs_real"] = (iv / 100.0 * F / math.sqrt(252.0 * 375.0)) / sig1 if ok else _NAN
        ns["m_gamma_rent"] = 0.5 * gm * sig1 * sig1 / th if th else _NAN
        ns["m_edge15_pct"] = 100.0 * (0.5 * gm * 15.0 * sig1 * sig1 - 15.0 * th - s) / A if A else _NAN
    ns["delta_abs"], ns["theta_min_abs"], ns["iv_in"] = dl, th, iv
    ns["vanna_with"] = g("vanna") * (1.0 if t.get("rr") == "CE" else -1.0)
    ns["is_ce"] = t.get("rr") == "CE"
    return ns


class _Miss(dict):
    """a namespace in which an item that is not in the photograph reads as nan (so the veto does not block)."""
    def __missing__(self, k):
        if k == "np":
            raise KeyError(k)
        return _NAN


def veto_admit(expr, books=None, log=None):
    """admit function for lab.account: refuse a trade when the veto text `expr` is True on its photograph. A missing item
    never blocks. books = None applies it to every pool member, else only to the named books. log (a list) collects
    (book, t_in, ret_pct) of every refusal for the report (never used to decide)."""
    code = compile(expr, "<veto>", "eval")

    def admit(trig, m, t, taken, bks):
        if books is not None and m["book"] not in books:
            return None
        ns = _Miss(w_namespace(t.get("weather_trig") or {}, t))
        try:
            with np.errstate(all="ignore"):
                hit = bool(eval(code, {"np": np}, ns))
        except TypeError:
            hit = False
        if hit and log is not None:
            log.append((m["book"], t.get("time_in"), t.get("ret_pct")))
        return "greeks veto" if hit else None
    return admit


def veto_stats(sub, mask, n_perm=5000, seed=7):
    """lab.veto_test's numbers for a boolean mask over the rows of `sub`, in numpy: the same shuffle (the same NUMBER of
    trades blocked at random inside each day; p = share of shuffles whose blocked sum is <= the observed one)."""
    ret = sub["ret_pct"].values.astype(float)
    days = sub["day"].values
    mask = np.asarray(mask, bool)
    out = {"n": int(mask.sum()), "days": int(pd.Series(days[mask]).nunique()), "losers": int((ret[mask] <= 0).sum()),
           "winners": int((ret[mask] > 0).sum()), "sum": round(float(ret[mask].sum()), 1),
           "mean": round(float(ret[mask].mean()), 2) if mask.any() else _NAN,
           "kept_win": round(float((ret[~mask] > 0).mean()), 3) if (~mask).any() else _NAN,
           "kept_mean": round(float(ret[~mask].mean()), 2) if (~mask).any() else _NAN}
    if not mask.any():
        out.update(p=_NAN, z=_NAN)
        return out
    rng = np.random.default_rng(seed)
    tot = np.zeros(n_perm)
    e = v = 0.0
    for dd in np.unique(days):
        ix = np.where(days == dd)[0]
        k = int(mask[ix].sum())
        if not k:
            continue
        r = ret[ix]
        n = len(r)
        e += k * r.mean()
        v += k * r.var() * (n - k) / max(n - 1, 1)
        if k == n:
            tot += r.sum()
            continue
        idx = np.argsort(rng.random((n_perm, n)), axis=1)[:, :k]
        tot += r[idx].sum(axis=1)
    out["p"] = round(float((tot <= ret[mask].sum() + 1e-12).mean()), 4)
    out["z"] = round(float((ret[mask].sum() - e) / math.sqrt(v)), 2) if v > 0 else _NAN
    return out


def col(name):
    return name if name.startswith("m_") else "w_" + name


if __name__ == "__main__":
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 200)
    d = load()
    y = d[d.book == "c20_9y"]
    print(y[MATH].describe().T.round(3))
    print(y.groupby("exp")[MATH + ["w_premium", "w_delta_abs", "w_po_a", "w_po_b", "w_speed15", "w_theta_pct"]].median().T.round(3))
    t = d[(d.book == "conductor") & (d.day == "2026-11-16")]
    print("\n16 Nov live trade:")
    print(t[["time_in", "rr", "strike", "entry", "ret_pct", "reason", "owner_book"] + [col(c) for c in RAW + MKT if col(c) in t] + MATH].T.to_string())
