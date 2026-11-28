"""s02: anatomy of the losing trades of the live account (conductor) and of c20_9y.
How far each went in favour first (peak %), how fast it closed (hold_s), what closed it.
Then the path-independent arithmetic: a tighter hard stop and a take-profit are fully decided by worst_pts / peak_pts;
a break-even lock is exact on the losers and bracketed on the winners (the order of peak and trough is unknown).
peak_pts / worst_pts are sampled from the last traded price once a second; the engine's stops act on the bid."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import numpy as np
import pandas as pd

pd.set_option("display.width", 250)
pd.set_option("display.max_columns", 60)
pd.set_option("display.max_rows", 400)

df = lab.trades()
df["peak_pct"] = 100.0 * df["peak_pts"] / df["entry"]
df["worst_pct"] = 100.0 * df["worst_pts"] / df["entry"]
df["hold_min"] = df["hold_s"] / 60.0


def show_losers(book):
    b = df[df.book == book].copy()
    lo = b[b.ret_pct <= 0].sort_values(["day", "t_in"])
    print(f"\n=== {book}: {len(b)} trades, {int((b.ret_pct > 0).sum())} winners, {len(lo)} losers "
          f"(sum of losers {lo.ret_pct.sum():+.1f} %, sum of winners {b[b.ret_pct > 0].ret_pct.sum():+.1f} %) ===")
    cols = ["day", "time_in", "rr", "entry", "ret_pct", "reason", "hold_s", "peak_pct", "worst_pct"]
    if book == "conductor":
        cols.append("owner_book")
    x = lo[cols].copy()
    x["reason"] = x["reason"].str.replace("COUNCIL ", "")
    print(x.round(1).to_string(index=False))
    return b


def table(b, name):
    print(f"\n--- {name}: losers, how far in favour first ---")
    rows = []
    for lab_, g in (("all days", b), ("expiry days", b[b.expiry_day]), ("normal days", b[~b.expiry_day])):
        lo, wi = g[g.ret_pct <= 0], g[g.ret_pct > 0]
        r = {"set": lab_, "trades": len(g), "losers": len(lo), "loser_sum": round(lo.ret_pct.sum(), 1), "loser_mean": round(lo.ret_pct.mean(), 2) if len(lo) else None}
        for th in (3, 5, 8, 10, 15):
            r[f"up>={th}%"] = int((lo.peak_pct >= th).sum())
        r["never_up_1%"] = int((lo.peak_pct < 1).sum())
        r["med_hold_s"] = float(lo.hold_s.median()) if len(lo) else None
        r["hold<=2min"] = int((lo.hold_s <= 120).sum())
        r["hold<=5min"] = int((lo.hold_s <= 300).sum())
        r["hold>=15min"] = int((lo.hold_s >= 900).sum())
        rows.append(r)
    print(pd.DataFrame(rows).to_string(index=False))
    print(f"\n--- {name}: losers by exit reason ---")
    lo = b[b.ret_pct <= 0].copy()
    lo["reason"] = lo["reason"].str.replace("COUNCIL ", "")
    print(lo.groupby(["expiry_day", "reason"]).agg(n=("ret_pct", "size"), sum=("ret_pct", "sum"), mean=("ret_pct", "mean"), med_hold_s=("hold_s", "median"),
                                                   med_peak=("peak_pct", "median"), med_worst=("worst_pct", "median")).round(1).to_string())
    print(f"\n--- {name}: winners, how deep under water first / ever (worst %) ---")
    rows = []
    for lab_, g in (("all days", b), ("expiry days", b[b.expiry_day]), ("normal days", b[~b.expiry_day])):
        wi = g[g.ret_pct > 0]
        r = {"set": lab_, "winners": len(wi), "winner_sum": round(wi.ret_pct.sum(), 1)}
        for th in (3, 5, 8, 10, 12):
            r[f"dipped<=-{th}%"] = int((wi.worst_pct <= -th).sum())
        r["med_hold_s"] = float(wi.hold_s.median()) if len(wi) else None
        rows.append(r)
    print(pd.DataFrame(rows).to_string(index=False))


def arithmetic(b, name):
    """exact / bracketed what-ifs from peak and trough alone."""
    print(f"\n--- {name}: a TIGHTER hard stop at -X % (every trade whose trough reached -X is sold at -X; exact up to fill slippage) ---")
    rows = []
    for lab_, g in (("all", b), ("expiry", b[b.expiry_day]), ("normal", b[~b.expiry_day])):
        for X in (5, 8, 10, 12):
            hit = g[g.worst_pct <= -X]
            new = np.where(g.worst_pct <= -X, -float(X), g.ret_pct)
            lo_hit, wi_hit = hit[hit.ret_pct <= 0], hit[hit.ret_pct > 0]
            rows.append({"set": lab_, "stop": -X, "trades_hit": len(hit), "losers_hit": len(lo_hit), "saved_on_losers": round((-X - lo_hit.ret_pct).sum(), 1),
                         "winners_killed": len(wi_hit), "cost_on_winners": round((wi_hit.ret_pct + X).sum(), 1),
                         "net_sum_ret": round(float(new.sum() - g.ret_pct.sum()), 1), "new_win_rate": round(float((new > 0).mean()), 3), "old_win_rate": round(float((g.ret_pct > 0).mean()), 3)})
    print(pd.DataFrame(rows).to_string(index=False))

    print(f"\n--- {name}: a BREAK-EVEN LOCK armed at +A % (exit at entry once the trade has been +A % up). Losers: exact. "
          f"Winners: bracket, the worst case sells every winner that was +A up and ever under entry ---")
    rows = []
    for lab_, g in (("all", b), ("expiry", b[b.expiry_day]), ("normal", b[~b.expiry_day])):
        for A in (3, 5, 8, 10):
            lo = g[(g.ret_pct <= 0) & (g.peak_pct >= A)]
            wi_risk = g[(g.ret_pct > 0) & (g.peak_pct >= A) & (g.worst_pct < 0)]
            wi_risk2 = g[(g.ret_pct > 0) & (g.peak_pct >= A) & (g.worst_pct <= -2)]
            rows.append({"set": lab_, "arm": A, "losers_saved": len(lo), "saved": round(-lo.ret_pct.sum(), 1),
                         "winners_at_risk": len(wi_risk), "worst_case_cost": round(wi_risk.ret_pct.sum(), 1),
                         "winners_dipped_2%": len(wi_risk2), "cost_if_those_go": round(wi_risk2.ret_pct.sum(), 1),
                         "net_best": round(-lo.ret_pct.sum(), 1), "net_worst": round(-lo.ret_pct.sum() - wi_risk.ret_pct.sum(), 1)})
    print(pd.DataFrame(rows).to_string(index=False))

    print(f"\n--- {name}: a TAKE-PROFIT at +T % (every trade whose peak reached +T is sold at +T; exact up to slippage) ---")
    rows = []
    for lab_, g in (("all", b), ("expiry", b[b.expiry_day]), ("normal", b[~b.expiry_day])):
        for T in (8, 10, 15, 20, 30, 40, 60):
            hit = g[g.peak_pct >= T]
            new = np.where(g.peak_pct >= T, float(T), g.ret_pct)
            rows.append({"set": lab_, "tp": T, "trades_hit": len(hit), "hit_that_ended_lower": int((hit.ret_pct < T).sum()), "hit_that_ended_higher": int((hit.ret_pct >= T).sum()),
                         "net_sum_ret": round(float(new.sum() - g.ret_pct.sum()), 1), "new_win_rate": round(float((new > 0).mean()), 3), "old_win_rate": round(float((g.ret_pct > 0).mean()), 3)})
    print(pd.DataFrame(rows).to_string(index=False))


for book in ("conductor", "c20_9y"):
    b = show_losers(book)
    table(b, book)
    arithmetic(b, book)

# the losers of the account by day
c = df[df.book == "conductor"]
print("\n--- conductor: by day ---")
print(c.groupby("day").agg(expiry=("expiry_day", "first"), n=("ret_pct", "size"), winners=("win", "sum"), losers=("win", lambda s: int((~s).sum())),
                           sum_ret=("ret_pct", "sum"), loser_sum=("ret_pct", lambda s: s[s <= 0].sum())).round(1).to_string())
