"""The pre-registered list of timing / calendar / sequence conditions of agent a07_timing.

Every condition is a function of ONE dict x and returns True to BLOCK the trade.
x holds the photograph items by their plain names (mins_open, dte, gap_pts, ...) and the trader's own day so far
(a_*: from tlib.seq_state, i.e. from the account's, or the book's, own earlier CLOSED trades).
A None item never blocks (the first trade of a day has no "last trade").

SCOPES: every base condition is tested on all days, on expiry days only (dte == 0) and on normal days only (dte > 0).
"""


def _lt(v, k):
    return v is not None and v < k


def _le(v, k):
    return v is not None and v <= k


def _ge(v, k):
    return v is not None and v >= k


def _gt(v, k):
    return v is not None and v > k


def _btw(v, a, b):
    return v is not None and a <= v < b


BASE = {}


def reg(name, why=""):
    def deco(fn):
        BASE[name] = (fn, why)
        return fn
    return deco


# ── the clock (mins_open = minutes since 09:15) ───────────────────────────────────────────────────────────────────────
for k in (15, 30, 45, 60):
    BASE[f"clock: first {k} min"] = (lambda x, k=k: _lt(x["mins_open"], k), "opening noise, wide spreads, IV still settling")
for a, b, nm in ((165, 255, "12:00-13:30 (lunch)"), (165, 225, "12:00-13:00"), (255, 315, "13:30-14:30"), (285, 315, "14:00-14:30"),
                 (105, 165, "11:00-12:00"), (45, 105, "10:00-11:00"), (225, 285, "13:00-14:00")):
    BASE[f"clock: {nm}"] = (lambda x, a=a, b=b: _btw(x["mins_open"], a, b), "")
for k, nm in ((255, "13:30"), (285, "14:00"), (300, "14:15"), (315, "14:30"), (330, "14:45")):
    BASE[f"clock: from {nm} on"] = (lambda x, k=k: _ge(x["mins_open"], k), "little time left for the move; theta per minute is highest late")
for k in (30, 45, 60, 90):
    BASE[f"clock: mins_to_flat < {k}"] = (lambda x, k=k: _lt(x["mins_to_flat"], k), "no room to hold before the forced flat")

# ── the sequence of trades in the trader's own day ────────────────────────────────────────────────────────────────────
BASE["seq: any trade after the first (one trade a day)"] = (lambda x: x["a_n"] >= 1, "")
for k in (2, 3, 4, 5, 6, 8, 10):
    BASE[f"seq: max {k} trades a day"] = (lambda x, k=k: x["a_n"] >= k, "")
BASE["seq: right after a loss"] = (lambda x: x["a_last_won"] is False, "")
BASE["seq: right after a loss, same side"] = (lambda x: x["a_last_won"] is False and x["a_last_same_side"] is True, "re-buying the side that just failed")
BASE["seq: right after a loss, opposite side"] = (lambda x: x["a_last_won"] is False and x["a_last_same_side"] is False, "flip after a loss: whipsaw")
BASE["seq: right after a win, same side"] = (lambda x: x["a_last_won"] is True and x["a_last_same_side"] is True, "")
BASE["seq: right after a win, opposite side"] = (lambda x: x["a_last_won"] is True and x["a_last_same_side"] is False, "")
for k in (120, 300, 600, 1800):
    BASE[f"seq: within {k // 60} min of the last loss"] = (lambda x, k=k: _lt(x["a_since_last_loss_s"], k), "revenge trade")
    BASE[f"seq: within {k // 60} min of the last exit"] = (lambda x, k=k: _lt(x["a_since_last_exit_s"], k), "")
for k in (2, 3, 4):
    BASE[f"seq: after {k} losses in a row"] = (lambda x, k=k: x["a_streak"] <= -k, "")
for k in (1, 2, 3, 4, 5, 6):
    BASE[f"daystop: after {k} losing trades"] = (lambda x, k=k: x["a_n_loss"] >= k, "")
for k in (10, 15, 20, 25, 30):
    BASE[f"daystop: day result <= -{k} % (compounded)"] = (lambda x, k=k: x["a_ret_today"] <= -k, "")
for k in (15, 20, 25, 30, 40):
    BASE[f"daystop: {k} % below the day's peak"] = (lambda x, k=k: x["a_dd_now"] <= -k, "")
BASE["seq: 3rd or later trade on a day that is down"] = (lambda x: x["a_n"] >= 2 and x["a_ret_today"] < 0, "")
BASE["seq: 3rd or later trade on a day down 10 %+"] = (lambda x: x["a_n"] >= 2 and x["a_ret_today"] <= -10, "")
BASE["seq: 2nd or later trade on a day that is down"] = (lambda x: x["a_n"] >= 1 and x["a_ret_today"] < 0, "")
BASE["seq: this side already lost today (>=1)"] = (lambda x: x["a_n_loss_same_side"] >= 1, "")
BASE["seq: this side already lost twice today"] = (lambda x: x["a_n_loss_same_side"] >= 2, "")
BASE["seq: this side lost 3+ times today"] = (lambda x: x["a_n_loss_same_side"] >= 3, "")
BASE["seq: the last LOSS today was on this side"] = (lambda x: x["a_last_loss_same_side"] is True, "")
BASE["seq: the last trade on this side lost"] = (lambda x: x["a_last_same_won"] is False, "")
BASE["seq: whipsaw (last two lost, opposite sides, within 60 min)"] = (
    lambda x: x["a_whip"] is True and _lt(x["a_since_last_exit_s"], 3600), "the shadow conductor_wp60")
BASE["daystop: locked profit (day >= +30 %)"] = (lambda x: x["a_ret_today"] >= 30, "")
BASE["daystop: locked profit (day >= +50 %)"] = (lambda x: x["a_ret_today"] >= 50, "")
BASE["daystop: locked profit (day >= +100 %)"] = (lambda x: x["a_ret_today"] >= 100, "")

# ── the gap and the open ──────────────────────────────────────────────────────────────────────────────────────────────
BASE["gap: trade WITH the opening gap (gap_pts > 0)"] = (lambda x: _gt(x["gap_pts"], 0), "")
BASE["gap: trade AGAINST the opening gap (gap_pts < 0)"] = (lambda x: _lt(x["gap_pts"], 0), "")
BASE["gap: with a gap of 20+ pts"] = (lambda x: _gt(x["gap_pts"], 20), "")
BASE["gap: against a gap of 20+ pts"] = (lambda x: _lt(x["gap_pts"], -20), "")
BASE["gap: not filled yet"] = (lambda x: x["gap_filled"] is False, "")
BASE["gap: filled"] = (lambda x: x["gap_filled"] is True, "")
BASE["gap: with the gap and it is not filled"] = (lambda x: _gt(x["gap_pts"], 0) and x["gap_filled"] is False, "")
BASE["gap: with the gap and it is filled"] = (lambda x: _gt(x["gap_pts"], 0) and x["gap_filled"] is True, "gap already failed once")
BASE["gap: against the gap and it is filled"] = (lambda x: _lt(x["gap_pts"], 0) and x["gap_filled"] is True, "")
for k in (5, 30, 90):
    BASE[f"open side: price on this side of the open < {k} min"] = (lambda x, k=k: _lt(x["open_side_min"], k), "")
BASE["open side: price on this side of the open > 90 min"] = (lambda x: _gt(x["open_side_min"], 90), "")
BASE["open side: price on this side of the open > 180 min"] = (lambda x: _gt(x["open_side_min"], 180), "")

# ── the other books' day (items all_*) ────────────────────────────────────────────────────────────────────────────────
for k in (0.35, 0.40, 0.45):
    BASE[f"all books: win share today < {k}"] = (lambda x, k=k: _lt(x["all_win_today"], k), "nothing is working today")
for k in (0.50, 0.55):
    BASE[f"all books: win share today > {k}"] = (lambda x, k=k: _gt(x["all_win_today"], k), "")
BASE["all books: the last trade on this side lost"] = (lambda x: x["all_last_same_won"] is False, "")
BASE["all books: the last trade on this side won"] = (lambda x: x["all_last_same_won"] is True, "")
for k in (0, 1, 2):
    BASE[f"all books: last 5 on this side won <= {k}"] = (lambda x, k=k: _le(x["all_last5_same_win"], k), "")
for k in (4, 5):
    BASE[f"all books: last 5 on this side won >= {k}"] = (lambda x, k=k: _ge(x["all_last5_same_win"], k), "")
for k in (30, 120):
    BASE[f"all books: a trade on this side closed < {k} s ago"] = (lambda x, k=k: _lt(x["all_last_same_s"], k), "")
for k in (300, 600):
    BASE[f"all books: no trade on this side closed for {k} s"] = (lambda x, k=k: _gt(x["all_last_same_s"], k), "")
for k in (50, 150):
    BASE[f"all books: fewer than {k} closed trades today"] = (lambda x, k=k: _lt(x["all_n_today"], k), "")

SCOPES = {"all days": lambda x: True, "expiry": lambda x: x["dte"] == 0, "normal": lambda x: _gt(x["dte"], 0)}

# day-level items: one value a day, so a within-day shuffle cannot test them. They are scored by day only.
DAY_LEVEL = {
    "cal: the day before expiry": lambda x: x["day_before_expiry"] is True,
    "cal: a normal day that is NOT the day before expiry": lambda x: _gt(x["dte"], 0) and x["day_before_expiry"] is False,
    "cal: dte >= 4": lambda x: _ge(x["dte"], 4),
    "cal: dte >= 5": lambda x: _ge(x["dte"], 5),
    "cal: expiry day": lambda x: x["dte"] == 0,
    "cal: first session after a break": lambda x: x["after_break"] is True,
    "cal: not after a break": lambda x: x["after_break"] is False,
    "cal: Monday": lambda x: x["weekday"] == 0, "cal: Tuesday": lambda x: x["weekday"] == 1, "cal: Wednesday": lambda x: x["weekday"] == 2,
    "cal: Thursday": lambda x: x["weekday"] == 3, "cal: Friday": lambda x: x["weekday"] == 4,
    "cal: Wed or Thu": lambda x: x["weekday"] in (2, 3),
}


def all_conditions():
    """{name: fn(x) -> True to block} for every base condition in every scope."""
    out = {}
    for nm, (fn, _why) in BASE.items():
        for sc, sfn in SCOPES.items():
            out[f"{nm} | {sc}"] = (lambda x, fn=fn, sfn=sfn: bool(sfn(x) and fn(x)))
    return out
