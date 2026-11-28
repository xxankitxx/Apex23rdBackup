"""s10: the candidate arbitration / exit changes at the account, alone and together, with leave-one-day-out and a
shuffle test of the expiry-day sibling trades.
  P1  normal days: st15_c20_9y leads the pool (the stall exit owns the shared entries)
  P2  expiry days: the account follows c20_9y's line only (no sibling may take a trigger the leader refused)
  P3  expiry days: the leader's exit is tp_c20_9y's (+60 % take-profit)
One call with an admit function reproduces all of it (see `admit_for`)."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import pandas as pd

pd.set_option("display.width", 260)
POOL = lab.LIVE_POOL
df = lab.trades()
p = df[df.book.isin(POOL)]
print("photograph item dte on the pool books' trades, by day type:")
print(p.groupby(["expiry_day"]).w_dte.agg(["min", "max", "count", lambda s: int(s.isna().sum())]).to_string())

ALL = ["tp_c20_9y", "st15_c20_9y"] + POOL


def admit_for(p1, p2, p3, keep_9t=False):
    """account-level yes/no built from the day type (photograph item dte == 0 on the option's expiry day) and the book."""
    def admit(trig, m, t, taken, books):
        w = t.get("weather_trig") or {}
        exp = w.get("dte") == 0
        b = m["book"]
        if exp:
            if b == "st15_c20_9y":
                return "st15 is c20_9y on expiry days: not needed"
            if b == "tp_c20_9y" and not p3:
                return "take-profit twin not used"
            if b == "c20_9y" and p3:
                return "the take-profit twin leads"
            if p2 and b in ("c20_9s", "c20_9v", "c20_9x") :
                return "expiry day: sibling without the leader's IV veto"
            if p2 and b == "c20_9t" and not keep_9t:
                return "expiry day: sibling without the leader's IV veto"
        else:
            if b == "tp_c20_9y":
                return "tp is c20_9y on normal days: not needed"
            if b == "st15_c20_9y" and not p1:
                return "stall twin not used"
        return None
    return admit


base = lab.account()
bs = lab.summary(base)
rows = []
keep = {}
for name, a in (("baseline through admit (check)", admit_for(False, False, False)),
                ("P1 stall leads on normal days", admit_for(True, False, False)),
                ("P2 expiry: c20_9y's line only", admit_for(False, True, False)),
                ("P2' expiry: c20_9y + c20_9t", admit_for(False, True, False, keep_9t=True)),
                ("P3 expiry: +60% take-profit leads (pool kept)", admit_for(False, False, True)),
                ("P1+P2", admit_for(True, True, False)),
                ("P2+P3 expiry: tp alone", admit_for(False, True, True)),
                ("P1+P2+P3", admit_for(True, True, True)),
                ("P1+P2'+P3 (9t kept on expiry)", admit_for(True, True, True, keep_9t=True))):
    r = lab.account(members=ALL, admit=a)
    keep[name] = r
    s = lab.summary(r)
    c = lab.compare(r, base, show=False)
    d = list(c["by_day"].values())
    rows.append({"account": name, "sum": s["sum_pct"], "wo_best_day": s["sum_without_best_day"], "expiry": s["expiry_sum"], "normal": s["normal_sum"],
                 "last5": round(sum(r[x]["ret_day_pct"] for x in lab.DISCOVERY[-5:]), 1), "up": s["days_up"], "worst": s["worst_day"],
                 "trades": s["trades"], "win": s["winners"], "lose": s["losers"], "diff": c["sum_diff"], "better": c["better"], "worse": c["worse"],
                 "p": c["p_signflip"], "diff_wo_best_diff_day": round(sum(d) - max(d), 1), "diff_wo_27oct": round(sum(v for k, v in c["by_day"].items() if k != "2026-10-27"), 1)})
print()
print(pd.DataFrame(rows).to_string(index=False))
for name in ("P1 stall leads on normal days", "P2 expiry: c20_9y's line only", "P1+P2", "P1+P2+P3"):
    print(f"\n## {name}")
    lab.summary(keep[name], show=True)
    lab.compare(keep[name], base)

print("\n--- shuffle test: the expiry-day trades the account copied from a sibling, against the account's own trades ---")
lab.veto_test(lambda r: bool(r["expiry_day"]) and r["owner_book"] != "c20_9y", books=["conductor"])
print("--- only those copied from c20_9s / 9v / 9x (identical to c20_9y minus the IV veto on expiry days) ---")
lab.veto_test(lambda r: bool(r["expiry_day"]) and r["owner_book"] in ("c20_9s", "c20_9v", "c20_9x"), books=["conductor"])
print("--- normal days, for contrast: sibling-owned trades ---")
lab.veto_test(lambda r: (not bool(r["expiry_day"])) and r["owner_book"] != "c20_9y", books=["conductor"])
