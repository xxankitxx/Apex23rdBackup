"""s18c: is 11:00-13:30 a lucky pair of edges? (1) every 2.5-hour window for lvl_trail_re as a HOLDING guest;
(2) every start hour x length; (3) the random-gate test: the same number of guest trades a day at random."""
import random
import sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a12_t28")
from common import lab, gate_for, row, sod
import pandas as pd

pd.set_option("display.width", 320); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 500)
t0 = time.time()
base = lab.account()


def lab_h(h):
    return f"{int(h):02d}:{int(round((h % 1) * 60)):02d}"


print("=== 1. lvl_trail_re, HOLDING guest, 2.5-hour windows by start ===")
rows = []
for h0 in (9.25, 9.75, 10.25, 10.5, 10.75, 11.0, 11.25, 11.5, 12.0, 12.5, 13.0):
    a, b = h0 * 3600, (h0 + 2.5) * 3600
    resh = lab.account(members=lab.LIVE_POOL + ["lvl_trail_re"], admit=gate_for(["lvl_trail_re"], lambda trig, t, w, taken, a=a, b=b: a <= sod(trig) < b))
    x, c = row(f"{lab_h(h0)}-{lab_h(h0 + 2.5)}", resh, base, ["lvl_trail_re"], n_perm=2000)
    rows.append({k: x[k] for k in ("variant", "sum", "diff", "diff_xbest", "better", "worse", "p", "worst", "x_n", "x_days", "x_win", "x_ret", "disp_n", "disp_ret", "d_exp", "d_norm")})
print(pd.DataFrame(rows).to_string(index=False))

print("\n=== 2. lvl_trail_re, HOLDING guest, one-hour slices (which hours carry it) ===")
rows = []
for h0 in (9.25, 10.0, 11.0, 12.0, 13.0, 14.0):
    a, b = h0 * 3600, (h0 + (0.75 if h0 == 9.25 else 1.0)) * 3600
    resh = lab.account(members=lab.LIVE_POOL + ["lvl_trail_re"], admit=gate_for(["lvl_trail_re"], lambda trig, t, w, taken, a=a, b=b: a <= sod(trig) < b))
    x, c = row(f"{lab_h(a / 3600)}-{lab_h(b / 3600)}", resh, base, ["lvl_trail_re"], n_perm=2000)
    rows.append({k: x[k] for k in ("variant", "sum", "diff", "diff_xbest", "better", "worse", "p", "worst", "x_n", "x_days", "x_win", "x_ret", "disp_n", "disp_ret", "d_exp", "d_norm")})
print(pd.DataFrame(rows).to_string(index=False))
print(f"[{time.time() - t0:.0f} s]")

print("\n=== 3. random-gate test (HOLDING guest, account sum): admit the same NUMBER of lvl_trail_re triggers a day, chosen at random among its triggers ===")
B = lab.books_by_day()
A, Bn = 11 * 3600, 13.5 * 3600
k = {}
for d in lab.DISCOVERY:
    k[d] = sum(1 for t in B[d]["lvl_trail_re"]["trades"] if A <= sod(t.get("trigger_t") or t["t_in"]) < Bn)
obs = lab.summary(lab.account(members=lab.LIVE_POOL + ["lvl_trail_re"], admit=gate_for(["lvl_trail_re"], lambda trig, t, w, taken: A <= sod(trig) < Bn)))["sum_pct"]
rnd = random.Random(21)
sums, better = [], 0
N = 400
for i in range(N):
    keep = set()
    for d in lab.DISCOVERY:
        tr = B[d]["lvl_trail_re"]["trades"]
        for t in rnd.sample(tr, min(k[d], len(tr))):
            keep.add((d, round(float(t["t_in"]))))
    res = lab.account(members=lab.LIVE_POOL + ["lvl_trail_re"],
                      admit=lambda trig, m, t, taken, books, keep=keep: None if m["book"] != "lvl_trail_re" or (time.strftime("%Y-%m-%d", time.gmtime(float(t["t_in"]) + 19800)), round(float(t["t_in"]))) in keep else "not drawn")
    s = sum(res[d]["ret_day_pct"] for d in res)
    sums.append(s); better += s >= obs - 1e-9
sums.sort()
print(f"window: account sum {obs:+.1f} (live {lab.summary(base)['sum_pct']:+.1f}); {N} random same-size admissions: mean {sum(sums) / N:+.1f}, median {sums[N // 2]:+.1f}, "
      f"5 % .. 95 % {sums[int(0.05 * N)]:+.1f} .. {sums[int(0.95 * N)]:+.1f}; share >= the window's {better / N:.3f}")
print(f"[{time.time() - t0:.0f} s]")
