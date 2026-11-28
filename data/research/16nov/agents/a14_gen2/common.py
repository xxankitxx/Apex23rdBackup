"""Shared pieces for agent a14_gen2: the charter's books, the pre-declared coarse scenarios, an admit builder that
applies a condition ONLY to the added book (the c20 pool is left exactly as it is), and small statistics helpers.

The scenario list below was written down BEFORE any result by scenario was looked at (after s01-s03, which only show
the books' day records, the fills and the items' coverage). 13 dimensions, 28 cells. Each is one photograph item with
one round threshold, chosen for a reason given beside it."""
import math
import random
import statistics
import sys

sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab  # noqa: E402

FAM = ["gen2_n", "gen2_p", "gen2_s", "v1_grid", "apex", "control"]
LIVE = list(lab.LIVE_POOL)
# v1_grid has many books with IDENTICAL trades on these 13 sessions (m1.5/m2.0/m2.5 at the same s give the same list):
# one representative of each distinct trade list is enough, the rest are listed in the report as duplicates.
DUP = {"m2.0_s0.4": "m1.5_s0.4", "m2.5_s0.4": "m1.5_s0.4", "m1.5_s0.4_r003": "m1.5_s0.4", "m2.0_s0.5": "m1.5_s0.5",
       "m2.5_s0.5": "m1.5_s0.5", "m2.0_s0.6": "m1.5_s0.6", "m2.5_s0.6": "m1.5_s0.6", "gap3_s0.4_r003": "gap3_s0.4",
       "n01_ctl_price_ind": "n01_ctl_price"}


def f(w, k):
    v = w.get(k)
    if v is None or (isinstance(v, float) and math.isnan(v)):
        raise KeyError(k)
    return v


# name -> (dimension, reason, cond(w) -> True when the trade is in the cell).  w = the photograph at the trigger.
SCEN = {
    # 1 expiry: gamma is highest and theta fastest on expiry day; a 10-pt futures bracket is a far bigger premium move
    "exp":        ("expiry", lambda w: f(w, "dte") == 0),
    "nonexp":     ("expiry", lambda w: f(w, "dte") > 0),
    # 2 clock: the open is fast and one-way, the middle of the day is slow, the afternoon has the late move
    "t_early":    ("clock", lambda w: f(w, "mins_open") < 75),            # before 10:30
    "t_mid":      ("clock", lambda w: 75 <= f(w, "mins_open") < 255),     # 10:30 to 13:30
    "t_late":     ("clock", lambda w: f(w, "mins_open") >= 255),          # after 13:30
    # 3 the day so far: net move / path since the open. Low = the day has gone nowhere (a range day so far)
    "day_range":  ("er_day", lambda w: f(w, "er_day") < 0.10),
    "day_trend":  ("er_day", lambda w: f(w, "er_day") >= 0.10),
    # 4 the engine's own regime label at the trigger
    "rg_quiet":   ("regime", lambda w: f(w, "regime") in ("RANGE", "COMPRESSION")),
    "rg_moving":  ("regime", lambda w: f(w, "regime") in ("DIRECTIONAL", "BREAKOUT")),
    "rg_other":   ("regime", lambda w: f(w, "regime") in ("EXHAUSTION", "UNCERTAIN", "WARMING")),
    # 5 the engine's range-mode flag (a 100-pt day leg, 61.8 % given back)
    "rm_on":      ("range_on", lambda w: bool(f(w, "range_on")) is True),
    "rm_off":     ("range_on", lambda w: bool(f(w, "range_on")) is False),
    # 6 has the day already travelled what the opening straddle priced?
    "rs_lt1":     ("range_vs_strad", lambda w: f(w, "range_vs_strad") < 1.0),
    "rs_ge1":     ("range_vs_strad", lambda w: f(w, "range_vs_strad") >= 1.0),
    # 7 is short-term volatility expanding (last minute against the last fifteen)?
    "vol_calm":   ("rv_ratio", lambda w: f(w, "rv_ratio") < 1.0),
    "vol_expand": ("rv_ratio", lambda w: f(w, "rv_ratio") >= 1.0),
    # 8 the level of 5-minute realised volatility (annualised %, round number near its median 10.3)
    "rv_low":     ("rv5", lambda w: f(w, "rv5") < 10.0),
    "rv_high":    ("rv5", lambda w: f(w, "rv5") >= 10.0),
    # 9 the last 30 minutes: chop or a clean leg
    "l30_chop":   ("er30", lambda w: f(w, "er30") < 0.20),
    "l30_trend":  ("er30", lambda w: f(w, "er30") >= 0.20),
    # 10 where the trade buys inside the day's range, in its own direction (1 = a call at the day's high)
    "pos_low":    ("pos_dir", lambda w: f(w, "pos_dir") < 0.5),
    "pos_high":   ("pos_dir", lambda w: f(w, "pos_dir") >= 0.5),
    # 11 is the trade on the side of VWAP the market is on (with the day) or against it?
    "vwap_with":  ("vwap_ext", lambda w: f(w, "vwap_ext") > 0),
    "vwap_agst":  ("vwap_ext", lambda w: f(w, "vwap_ext") <= 0),
    # 12 the straddle: is premium bleeding (the buyer pays the clock) or not?
    "sd_decay":   ("strad_state", lambda w: f(w, "strad_state") == "DECAYING"),
    "sd_other":   ("strad_state", lambda w: f(w, "strad_state") != "DECAYING"),
    # 13 the VIX level (nearly a constant of the day, so this is really a split of DAYS: 6 against 7)
    "vix_low":    ("vix", lambda w: f(w, "vix") < 16.5),
    "vix_high":   ("vix", lambda w: f(w, "vix") >= 16.5),
}


def in_cell(name, w):
    """True / False, or None when the photograph item is missing."""
    try:
        return bool(SCEN[name][1](w))
    except (KeyError, TypeError):
        return None


def admit_for(book_cond):
    """book_cond = {book: cond(w, t) -> True to take}. Books not named (the c20 pool) are always taken, untouched.
    A missing item refuses the ADDED book's trade."""
    def admit(trig, m, t, taken, books):
        c = book_cond.get(m["book"])
        if c is None:
            return None
        w = t.get("weather_trig") or {}
        try:
            ok = c(w, t)
        except (KeyError, TypeError):
            return "photograph item missing"
        return None if ok else "outside the book's scenario"
    return admit


_BASE = {}


def base():
    if "r" not in _BASE:
        _BASE["r"] = lab.account()
    return _BASE["r"]


def acct(book, cond=None, first=False, days=None):
    """The live pool plus one book (behind the c20 books unless first=True), the book admitted only where cond holds."""
    members = ([book] + LIVE) if first else (LIVE + [book])
    return lab.account(members=members, admit=admit_for({book: cond}) if cond else None, days=days)


def row(new, old=None, book=None):
    """One line of numbers for an account result against the baseline."""
    old = old or base()
    s = lab.summary(new)
    c = lab.compare(new, old, show=False, n_perm=5000)
    nb = sum(1 for d in new for t in new[d]["trades"] if t["src"] == book) if book else None
    nd = sum(1 for d in new if any(t["src"] == book for t in new[d]["trades"])) if book else None
    pb = sum(t["pnl_rs"] for d in new for t in new[d]["trades"] if t["src"] == book) if book else None
    wb = sum(1 for d in new for t in new[d]["trades"] if t["src"] == book and t["pnl_rs"] > 0) if book else None
    best = max(c["by_day"].values())
    return {"sum": s["sum_pct"], "diff": c["sum_diff"], "diff_wo_best": round(c["sum_diff"] - best, 1), "better": c["better"],
            "worse": c["worse"], "p": c["p_signflip"], "trades": s["trades"], "win": s["winners"], "lose": s["losers"],
            "worst_day": s["worst_day"], "book_trades": nb, "book_days": nd, "book_wins": wb,
            "book_pnl_rs": round(pb, 0) if pb is not None else None, "by_day": c["by_day"]}


def signflip_p(vals, n=5000, seed=7, one_sided=True):
    """P(mean of randomly sign-flipped day values >= the observed mean). One-sided: is the cell positive?"""
    if not vals:
        return 1.0
    m = statistics.mean(vals)
    rnd = random.Random(seed)
    hit = 0
    for _ in range(n):
        s = statistics.mean(v if rnd.random() < 0.5 else -v for v in vals)
        hit += (s >= m - 1e-12) if one_sided else (abs(s) >= abs(m) - 1e-12)
    return hit / n
