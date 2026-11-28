"""s00: self-check of gk.py. (1) my numpy veto statistics agree with lab.veto_test; (2) the per-trade mathematics used
inside an admit function (from the photograph dict) agrees with the DataFrame mathematics; (3) an admit that never
blocks reproduces the baseline account."""
import sys
import time

sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a01_greeks")
import gk
lab = gk.lab

d = gk.load()
y = d[d.book == "c20_9y"]
m = gk.block_mask(y, "opt_iv_chg5 <= -0.5")
print("mine:", gk.veto_stats(y, m))
lab.veto_test(lambda r: r["w_opt_iv_chg5"] <= -0.5)
B = lab.books_by_day()
bad = n = 0
for day, bk in B.items():
    for t in bk["c20_9y"]["trades"]:
        ns = gk.w_namespace(t.get("weather_trig") or {}, t)
        row = y[(y.day == day) & (y.t_in == t["t_in"])]
        if len(row) != 1:
            bad += 1
            continue
        for k in ("m_x10_15", "m_z10_15", "m_xstop", "m_edge15_pct", "m_iv_rv_own", "m_imp_vs_real", "m_gamma_rent", "m_p10_15", "m_zstop5"):
            a, b = ns[k], float(row[k].iloc[0])
            n += 1
            if not (abs(a - b) < 1e-6 * max(1, abs(b)) or (a != a and b != b)):
                bad += 1
                print("MISMATCH", day, k, a, b)
print("maths checked on", n, "values; mismatches:", bad)
t0 = time.time()
base = lab.account()
print("account seconds (pickle already loaded):", round(time.time() - t0, 1))
t0 = time.time()
same = lab.account(admit=gk.veto_admit("premium < 0"))
print("account with a never-blocking admit:", round(time.time() - t0, 1), "s")
lab.compare(same, base)
