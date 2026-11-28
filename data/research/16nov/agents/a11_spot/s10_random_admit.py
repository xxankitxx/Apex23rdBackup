"""s10: account-level randomisation for 'spot_dc12_t12 only when rv_ratio < 1'.
Null: admit the same NUMBER of the book's trades on each day, chosen at random (300 draws). Where does the real
condition fall in the distribution of the account's sum, of the simple sum of trade returns, and of days better?
Also one cross-check outside the family: does rv_ratio < 1 matter for the c20 pullback book's own trades?"""
import sys, random, statistics, json
from harness import *
import pandas as pd
B = lab.books_by_day()
book = "spot_dc12_t12"
row, _ = run([book], {book: lambda w, trig, taken: w["rv_ratio"] < 1.0})
print("real:", fmt("t12 | rv<1.0", row))
# per day: ids of the book's trades and how many are quiet
ids, nq = {}, {}
for d in lab.DISCOVERY:
    tr = B[d][book]["trades"]
    ids[d] = [t["t_in"] for t in tr]
    nq[d] = sum(1 for t in tr if (t.get("weather_trig") or {}).get("rv_ratio") is not None and t["weather_trig"]["rv_ratio"] < 1.0)
print("quiet trades per day:", {d[5:]: f"{nq[d]}/{len(ids[d])}" for d in ids})
rnd = random.Random(11)
base_r = base()
res = []
for k in range(300):
    pick = {d: set(rnd.sample(ids[d], nq[d])) for d in ids}
    def admit(trig, m, t, taken, books, pick=pick):
        if m["book"] != book:
            return None
        day = None
        return None if t["t_in"] in pick_all else "not picked"
    pick_all = set().union(*pick.values())
    r = lab.account(members=lab.LIVE_POOL + [book], admit=admit)
    s = lab.summary(r)
    diff = [r[d]["ret_day_pct"] - base_r[d]["ret_day_pct"] for d in r]
    simple = sum(t["ret_pct"] for d in r for t in r[d]["trades"]) - sum(t["ret_pct"] for d in base_r for t in base_r[d]["trades"])
    add = [t for d in r for t in r[d]["trades"] if t["src"] == book]
    res.append({"dSum": sum(diff), "dSimple": simple, "better": sum(v > 1e-9 for v in diff), "add_sum": sum(t["ret_pct"] for t in add),
                "add_n": len(add), "add_win": sum(1 for t in add if t["pnl_rs"] > 0) / max(len(add), 1), "noBestDiff": sum(diff) - max(diff)})
R = pd.DataFrame(res)
print(R.describe().round(2).to_string())
for k, real in (("dSum", row["dSum"]), ("dSimple", row["dSimple"]), ("add_sum", row["add_sumret"]), ("noBestDiff", row["dSum_noBestDiff"]),
                ("add_win", row["add_W"] / row["add_n"]), ("better", row["better"])):
    print(f"  {k:10s} real {real:+8.2f}  random mean {R[k].mean():+8.2f}  share of random >= real: {(R[k] >= real - 1e-9).mean():.3f}")
R.to_csv("s10_random_admit.csv", index=False)

print("\ncross-check on the live family's own trades (not my aspect; one test):")
import pandas as pd
for bk in (["c20_9y"],):
    lab.veto_test(lambda r: (r["w_rv_ratio"] >= 1.0) if pd.notna(r["w_rv_ratio"]) else False, books=bk, n_perm=3000)
