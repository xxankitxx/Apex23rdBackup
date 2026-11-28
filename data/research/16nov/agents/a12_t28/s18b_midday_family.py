"""s18b: the midday window (trigger 11:00 <= t < 13:30) for EVERY t28 / lvl / edge book and the engine's control books,
as a HOLDING guest (argument "hold", the account as it works today) or a YIELDING guest (argument "yield")."""
import sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a12_t28")
from common import lab, gate_for, row, sod
import pandas as pd

pd.set_option("display.width", 320); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 500)
mode = sys.argv[1] if len(sys.argv) > 1 else "hold"
t0 = time.time()
base = lab.account()
A, Bn = 11 * 3600, 13.5 * 3600
bt = lab.books_table()
fam = bt.set_index("book").family
books = bt[bt.family.isin(["t28", "lvl", "edge"])].book.tolist() + ["random_entry", "futures_only", "premium_momentum", "spot_dual_lvl", "spot_pb45", "spot_dc12_t12"]
rows = []
if mode == "hold":
    for b in books:
        resh = lab.account(members=lab.LIVE_POOL + [b], admit=gate_for([b], lambda trig, t, w, taken: A <= sod(trig) < Bn))
        x, c = row(b, resh, base, [b], n_perm=2000)
        rows.append({"book": b, "family": fam.get(b, "?"), "diff": x["diff"], "xbest": x["diff_xbest"], "better": x["better"], "worse": x["worse"], "p": x["p"], "worst": x["worst"],
                     "trades": x["x_n"], "days": x["x_days"], "win": x["x_win"], "ret": x["x_ret"], "disp": x["disp_n"], "disp_ret": x["disp_ret"],
                     "d_exp": x["d_exp"], "d_norm": x["d_norm"], "d_last5": x["d_last5"]})
else:
    import ysim
    for b in books:
        res, info = ysim.run([b], cond=lambda trig, t, w, taken, g: A <= sod(trig) < Bn, base=base)
        r, cy = ysim.line(b, res, base, info, n_perm=2000)
        rows.append({"book": b, "family": fam.get(b, "?"), "diff": r["diff"], "xbest": r["diff_xbest"], "better": r["better"], "worse": r["worse"], "p": r["p"], "worst": r["worst"],
                     "trades": r["g_n"], "days": r["g_days"], "win": r["g_win"], "ret": r["g_sum"], "cut": r["g_cut"], "d_exp": r["d_exp"], "d_norm": r["d_norm"], "d_last5": r["d_last5"]})
o = pd.DataFrame(rows)
print(f"=== every book as a {mode.upper()}ING guest, triggers 11:00-13:30 only ===  [{time.time() - t0:.0f} s]")
print(o.sort_values("diff", ascending=False).to_string(index=False))
o.to_csv(rf"D:\ApexOptions\data\research\16nov\agents\a12_t28\s18b_midday_family_{mode}.csv", index=False)
D46 = ["t28_d46", "t28_core", "t28_core_fill", "t28_all", "t28_d46_fill"]
ok = o[o.family.isin(["t28", "lvl"]) & ~o.book.isin(D46)]
print(f"\nt28 + lvl books that keep |delta| >= 0.52 on every trade: {len(ok)}; diff min {ok['diff'].min():+.1f}, median {ok['diff'].median():+.1f}, max {ok['diff'].max():+.1f}; "
      f"books up {int((ok['diff'] > 0).sum())}; books with more better days than worse {int((ok.better > ok.worse).sum())}; "
      f"books still up without their best day {int((ok.xbest > 0).sum())}; median trades {ok.trades.median():.0f}")
