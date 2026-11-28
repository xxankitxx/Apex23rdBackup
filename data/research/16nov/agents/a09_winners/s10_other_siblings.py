"""s10: the same 48 single conditions for the other 'quick' exit siblings (fx_c20_9y, c20_9e, c20_9h), a history
selector between the live order and 'c20_9t first', and the strict form of the c20_9t arbitration.
Screen with fastacc (an exact copy of the simulator); p = exact sign-flip over the 13 days."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import pandas as pd
import arb
import fastacc as fa
from conds import C

pd.set_option("display.width", 280)
pd.set_option("display.max_columns", 60)
pd.set_option("display.max_rows", 400)

base = fa.account()
bsum = sum(base[d]["ret_day_pct"] for d in base)
allrows = []
for quick, strict in (("c20_9t", False), ("c20_9t", True), ("fx_c20_9y", True), ("c20_9e", True), ("c20_9h", True)):
    mem = lab.LIVE_POOL + ([quick] if quick not in lab.LIVE_POOL else [])
    rows = []
    for name, fn in C.items():
        r = fa.account(members=mem, admit=arb.make_admit(fn, quick=quick, strict=strict))
        c = fa.cmp(r, base)
        rows.append(dict(quick=quick, strict=strict, name=name, change=c["sum_diff"], better=c["better"], worse=c["worse"],
                         p_exact=round(fa.signflip_exact(c["diff"]), 3), d26=round(r["2026-10-26"]["ret_day_pct"], 1),
                         d27=round(r["2026-10-27"]["ret_day_pct"], 1),
                         n_quick=sum(x["src"] == quick for d in r for x in r[d]["trades"])))
    tab = pd.DataFrame(rows)
    allrows += rows
    pos = tab[tab.change > 0]
    print(f"== quick sibling {quick} (strict={strict}): {len(tab)} conditions; {len(pos)} raise the account's sum; "
          f"{int(((tab.change > 0) & (tab.better > tab.worse) & (tab.p_exact <= 0.05)).sum())} clear (sum up, more days better than worse, p <= 0.05); "
          f"median change {tab.change.median():+.1f}; conditions that LOWER the sum with p <= 0.05: {int(((tab.change < 0) & (tab.p_exact <= 0.05)).sum())}")
    print(tab.sort_values("change", ascending=False).head(5).to_string(index=False))
    print()
pd.DataFrame(allrows).to_csv("s10_all.csv", index=False)
print("conditions run in this script:", len(allrows), "(48 of them repeat s05: c20_9t, not strict)")

# ---- history selector: use 'c20_9t first' on day D when it beat the live order over the previous k discovery sessions
print()
print("== history selector between the live order and 'c20_9t first' (uses only earlier discovery days)")
live = base
rt = fa.account(members=["c20_9t", "c20_9y", "c20_9s", "c20_9v", "c20_9x"])
days = lab.DISCOVERY
for k in (1, 2, 3, 5):
    tot, picks = 0.0, []
    for i, d in enumerate(days):
        prev = days[max(0, i - k):i]
        use_rt = bool(prev) and sum(rt[x]["ret_day_pct"] - live[x]["ret_day_pct"] for x in prev) > 0
        tot += (rt if use_rt else live)[d]["ret_day_pct"]
        picks.append(d[5:] if use_rt else None)
    print(f"   k = {k}: sum {tot:+.1f} (live {bsum:+.1f}, change {tot - bsum:+.1f}); days given to the rent trail: {[p for p in picks if p]}")
