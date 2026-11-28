"""s17: the side lock written as a condition on the photograph (the owner's format), normal days only.
The photograph has the other books' same-side record at the trigger:
  all_last_same_won   did the last closed same-side trade of the other books win
  all_last5_same_win  winners among their last five closed same-side trades (missing until there are five)
Three forms, declared before looking: (a) last same-side trade lost; (b) at most 1 of the last 5 won; (c) none of 5 won.
A missing item lets the trade through."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import pandas as pd

pd.set_option("display.width", 260)
df = lab.trades()
POOL = lab.LIVE_POOL
c = df[df.book == "conductor"]
print("availability on the account's 103 trades: all_last_same_won", int(c.w_all_last_same_won.notna().sum()), " all_last5_same_win", int(c.w_all_last5_same_win.notna().sum()))
n = c[~c.expiry_day]
print("\nthe account's NORMAL-day trades by all_last5_same_win at the trigger:")
print(n.groupby(n.w_all_last5_same_win.fillna(-1)).agg(n=("ret_pct", "size"), winners=("win", "sum"), sum=("ret_pct", "sum"), mean=("ret_pct", "mean"), days=("day", "nunique")).round(1).to_string())
e = c[c.expiry_day]
print("\nthe account's EXPIRY-day trades by all_last5_same_win at the trigger:")
print(e.groupby(e.w_all_last5_same_win.fillna(-1)).agg(n=("ret_pct", "size"), winners=("win", "sum"), sum=("ret_pct", "sum"), mean=("ret_pct", "mean"), days=("day", "nunique")).round(1).to_string())

FORMS = {"(a) dte>=1 and all_last_same_won == False": lambda w: w.get("all_last_same_won") is False,
         "(b) dte>=1 and all_last5_same_win <= 1": lambda w: w.get("all_last5_same_win") is not None and w["all_last5_same_win"] <= 1,
         "(c) dte>=1 and all_last5_same_win == 0": lambda w: w.get("all_last5_same_win") is not None and w["all_last5_same_win"] == 0}
MASKS = {"(a) dte>=1 and all_last_same_won == False": lambda r: r["w_dte"] >= 1 and r["w_all_last_same_won"] is False or (r["w_dte"] >= 1 and r["w_all_last_same_won"] == False),  # noqa: E712
         "(b) dte>=1 and all_last5_same_win <= 1": lambda r: r["w_dte"] >= 1 and r["w_all_last5_same_win"] <= 1,
         "(c) dte>=1 and all_last5_same_win == 0": lambda r: r["w_dte"] >= 1 and r["w_all_last5_same_win"] == 0}
base = lab.account()
for name, f in FORMS.items():
    print(f"\n=== veto {name} ===")
    for bk in (["c20_9y"], ["conductor"]):
        try:
            lab.veto_test(MASKS[name], books=bk)
        except Exception as ex:      # a pandas NA in a boolean test
            print("  veto_test failed on", bk, type(ex).__name__, ex)

    def admit(trig, m, t, taken, books, f=f):
        w = t.get("weather_trig") or {}
        if w.get("dte") == 0:
            return None
        return "side not working today" if f(w) else None
    r = lab.account(admit=admit)
    lab.summary(r, show=True)
    lab.compare(r, base)
