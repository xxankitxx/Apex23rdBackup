"""s06: the sibling trades that c20_9y's own IV-rich veto had refused. Photograph item iv_vs_med (the bought option's IV
minus the day's median ATM IV, vol points). c20_9y refuses a buy when the ATM IV is more than 3.5 points over its
median; c20_9s / 9v / 9x / 9t have no such check, so in the pool they take the trigger the leader refused.
Tested: the same line (3.5) as an ACCOUNT-level yes/no on every pool book; neighbours 2.5 .. 6 for a plateau;
and the day-type pool (expiry day: c20_9y's line only)."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import numpy as np
import pandas as pd

pd.set_option("display.width", 260)
pd.set_option("display.max_columns", 60)
pd.set_option("display.max_rows", 300)

df = lab.trades()
POOL = lab.LIVE_POOL
p = df[df.book.isin(POOL)]
print("availability of w_iv_vs_med on the pool books' trades:", int(p.w_iv_vs_med.notna().sum()), "of", len(p))
print(p.groupby("book").apply(lambda g: pd.Series({"n": len(g), "has_item": int(g.w_iv_vs_med.notna().sum()),
                                                    "n_gt3.5": int((g.w_iv_vs_med > 3.5).sum()),
                                                    "gt3.5_winners": int(((g.w_iv_vs_med > 3.5) & (g.ret_pct > 0)).sum()),
                                                    "gt3.5_sum": round(g[g.w_iv_vs_med > 3.5].ret_pct.sum(), 1),
                                                    "gt3.5_days": g[g.w_iv_vs_med > 3.5].day.nunique()}), include_groups=False).to_string())
print()
x = df[(df.book == "c20_9x") & (df.w_iv_vs_med > 3.5)][["day", "expiry_day", "time_in", "rr", "entry", "ret_pct", "reason", "w_iv_vs_med", "w_mins_open", "w_dte"]]
print("c20_9x trades with iv_vs_med > 3.5 (c20_9x has none of c20_9y's vetoes):")
print(x.round(2).to_string(index=False))
y = df[(df.book == "c20_9y") & (df.w_iv_vs_med > 3.5)][["day", "expiry_day", "time_in", "rr", "entry", "ret_pct", "reason", "w_iv_vs_med", "w_mins_open"]]
print("\nc20_9y's OWN trades with iv_vs_med > 3.5 (its ATM-IV veto let these through; the photograph item is the option's own IV):")
print(y.round(2).to_string(index=False))

print("\n--- veto_test on c20_9x's own trades, thresholds 2.5 .. 6 (the line 3.5 is c20_9y's, not fitted here) ---")
for th in (2.5, 3.0, 3.5, 4.0, 5.0, 6.0):
    print(f"iv_vs_med > {th}: ", end="")
    lab.veto_test(lambda r, th=th: r["w_iv_vs_med"] > th, books=["c20_9x"])
print("\n--- the same on the four siblings together (their trades overlap heavily: not independent) ---")
lab.veto_test(lambda r: r["w_iv_vs_med"] > 3.5, books=["c20_9s", "c20_9v", "c20_9x", "c20_9t"])
print("\n--- on every pool book incl. c20_9y ---")
lab.veto_test(lambda r: r["w_iv_vs_med"] > 3.5, books=POOL)
print("\n--- expiry days only / normal days only, c20_9x ---")
lab.veto_test(lambda r: bool(r["expiry_day"]) and r["w_iv_vs_med"] > 3.5, books=["c20_9x"])
lab.veto_test(lambda r: (not bool(r["expiry_day"])) and r["w_iv_vs_med"] > 3.5, books=["c20_9x"])


def iv_admit(th, siblings_only=False):
    def admit(trig, m, t, taken, books):
        if siblings_only and m["book"] == "c20_9y":
            return None
        v = (t.get("weather_trig") or {}).get("iv_vs_med")
        if v is not None and v > th:
            return f"iv_vs_med {v} > {th}"
        return None
    return admit


base = lab.account()
print("\n=== ACCOUNT: the live pool with the IV-rich line on every pool book ===")
for th in (2.5, 3.5, 5.0):
    print(f"\n-- refuse when iv_vs_med > {th} (any pool book; a missing item is let through) --")
    r = lab.account(admit=iv_admit(th))
    lab.summary(r, show=True)
    lab.compare(r, base)
print("\n-- refuse when iv_vs_med > 3.5, siblings only (c20_9y keeps its own ATM-IV veto, nothing more) --")
r = lab.account(admit=iv_admit(3.5, siblings_only=True))
lab.summary(r, show=True)
lab.compare(r, base)
blocked = [(d, e["book"], e["why"]) for d in r for e in r[d]["log"] if e["event"] == "rule_block"]
print("  refused triggers:", len(blocked))
for b in blocked:
    print("   ", b)
