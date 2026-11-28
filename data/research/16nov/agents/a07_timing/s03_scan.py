"""s03: the pre-registered scan. Every condition of conds.py in three scopes, scored three ways:
  (A) the LIVE ACCOUNT re-simulated with the veto (lab.account + admit; the account's own state decides) vs today's account;
  (B) the account's 103 trades as a static table: what the veto would have removed + a within-day shuffle test;
  (C) c20_9y's own 88 trades, the book's own state: the same static shuffle (as lab.veto_test).
Nothing is chosen here; the table goes to scan.csv."""
import sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov"); sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a07_timing")
import lab, tlib, conds
import pandas as pd
pd.set_option("display.width", 300); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 600); pd.set_option("display.max_colwidth", 70)
OUT = r"D:\ApexOptions\data\research\16nov\agents\a07_timing"

t0 = time.time()
base = lab.account()
A = tlib.acct_table(base); XA = tlib.x_rows(A)
C = tlib.book_table("c20_9y"); XC = tlib.x_rows(C)
print("account trades", len(A), " c20_9y trades", len(C), " base sum", lab.summary(base)["sum_pct"])
CONDS = conds.all_conditions()
print("conditions to score:", len(CONDS), "(", len(conds.BASE), "base x", len(conds.SCOPES), "scopes )")
rows = []
for nm, fn in CONDS.items():
    mA = [fn(x) for x in XA]; mC = [fn(x) for x in XC]
    if sum(mA) == 0 and sum(mC) == 0:
        rows.append({"cond": nm, "acc_blk": 0}); continue
    sa = tlib.static_shuffle(A, mA, n_perm=2000); sc = tlib.static_shuffle(C, mC, n_perm=2000)
    new = lab.account(admit=tlib.veto_admit(fn))
    s = lab.summary(new); c = lab.compare(new, base, n_perm=2000, show=False)
    rows.append({"cond": nm, "acc_blk": sa["n"], "acc_days": sa["days"], "acc_W": sa["win"], "acc_L": sa["lose"], "acc_blk_sum": sa["sum"], "acc_p": sa["p"],
                 "sim_sum": s["sum_pct"], "sim_d": c["sum_diff"], "sim_exbest": s["sum_without_best_day"], "sim_up": s["days_up"], "sim_worst": s["worst_day"],
                 "sim_tr": s["trades"], "sim_W": s["winners"], "sim_L": s["losers"], "better": c["better"], "worse": c["worse"], "p_flip": c["p_signflip"],
                 "c9_blk": sc["n"], "c9_days": sc["days"], "c9_W": sc["win"], "c9_L": sc["lose"], "c9_blk_sum": sc["sum"], "c9_p": sc["p"]})
R = pd.DataFrame(rows)
R.to_csv(OUT + r"\scan.csv", index=False)
print(f"scored {len(R)} conditions in {time.time() - t0:.0f} s; with at least one blocked trade: {int((R.acc_blk > 0).sum())}")
print("\n== every condition, in the order of conds.py ==")
print(R.to_string())
