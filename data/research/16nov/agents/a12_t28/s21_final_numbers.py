"""s21: the numbers quoted in the final answer, in one place, against the README baseline (the live five-c20 account).
 1. the arbitration by itself: lvl_trail_re YIELDING against lvl_trail_re HOLDING, day by day.
 2. book x gate, holding and yielding: lvl_trail_re / t28_gap / t28_dur20 / t28_tt8 / t28_fill under
    no gate, R-022 (vwap_side_with), the 11:00-13:30 window, both.
 3. the simulator's state: file times, baseline."""
import os, sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a12_t28")
from common import lab, gate_for, row, sod
import ysim
import pandas as pd

pd.set_option("display.width", 320); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 500)
t0 = time.time()
base = lab.account()
print("baseline:"); sb = lab.summary(base, show=True)
A, Bn = 11 * 3600, 13.5 * 3600
G = {"no gate": lambda trig, t, w, taken: True,
     "R-022 vwap_side_with": lambda trig, t, w, taken: bool(w["vwap_side_with"]) is True,
     "11:00-13:30": lambda trig, t, w, taken: A <= sod(trig) < Bn,
     "both": lambda trig, t, w, taken: A <= sod(trig) < Bn and bool(w["vwap_side_with"]) is True}

print("\n=== 1. the arbitration by itself: lvl_trail_re yielding - lvl_trail_re holding (no gate) ===")
hold = lab.account(members=lab.LIVE_POOL + ["lvl_trail_re"])
yld, info = ysim.run(["lvl_trail_re"], base=base)
print("holding:"); lab.summary(hold, show=True)
print("yielding:"); lab.summary(yld, show=True)
lab.compare(yld, hold)

print("\n=== 2. book x gate ===")
rows = []
for book in ("lvl_trail_re", "t28_gap", "t28_dur20", "t28_tt8", "t28_fill"):
    for gn, g in G.items():
        resh = lab.account(members=lab.LIVE_POOL + [book], admit=gate_for([book], g))
        xh, ch = row(f"{book} | {gn}", resh, base, [book], n_perm=4000)
        resy, inf = ysim.run([book], cond=lambda trig, t, w, taken, gg, g=g: g(trig, t, w, taken), base=base)
        ry, cy = ysim.line(f"{book} | {gn}", resy, base, inf, n_perm=4000)
        sy = lab.summary(resy); sh = lab.summary(resh)
        rows.append({"book | gate": f"{book} | {gn}",
                     "HOLD_sum": xh["sum"], "h_diff": xh["diff"], "h_b": xh["better"], "h_w": xh["worse"], "h_xbest": xh["diff_xbest"], "h_p": xh["p"], "h_worst": xh["worst"],
                     "h_n": xh["x_n"], "h_days": xh["x_days"], "h_win": xh["x_win"], "h_W": sh["winners"], "h_L": sh["losers"],
                     "YIELD_sum": ry["sum"], "y_diff": ry["diff"], "y_b": ry["better"], "y_w": ry["worse"], "y_xbest": ry["diff_xbest"], "y_p": ry["p"], "y_worst": ry["worst"],
                     "y_n": ry["g_n"], "y_days": ry["g_days"], "y_win": ry["g_win"], "y_gsum": ry["g_sum"], "y_cut": ry["g_cut"], "y_W": sy["winners"], "y_L": sy["losers"],
                     "y_last5": ry["d_last5"], "h_last5": xh["d_last5"]})
o = pd.DataFrame(rows)
print(o.to_string(index=False))
o.to_csv(r"D:\ApexOptions\data\research\16nov\agents\a12_t28\s21_final_numbers.csv", index=False)

print("\n=== 3. state of the bench ===")
for p in (r"D:\ApexOptions\apex\conductor\account_sim.py", r"D:\ApexOptions\apex\engine\conductor.py", r"D:\ApexOptions\apex\config.py",
          r"D:\ApexOptions\data\research\16nov\lab.py", r"D:\ApexOptions\data\research\16nov\disc\trades.parquet"):
    print("  ", p, time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(os.path.getmtime(p))))
print(f"run at {time.strftime('%Y-%m-%d %H:%M:%S')}; baseline sum {sb['sum_pct']:+.1f}, trades {sb['trades']}  [{time.time() - t0:.0f} s]")
