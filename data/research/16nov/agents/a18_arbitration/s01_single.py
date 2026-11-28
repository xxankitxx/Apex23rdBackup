"""s01: every single-book pool among the c20 books and twins, through lab.account (the engine's offline account)."""
import sys, time, json, os
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
HERE = os.path.dirname(os.path.abspath(__file__))
from apex import config
print("CONDUCTOR_MIN_DELTA", getattr(config, "CONDUCTOR_MIN_DELTA", None))

C20 = ["c20_9y", "c20_9s", "c20_9v", "c20_9x", "c20_9t", "c20_8x", "c20_9e", "c20_9h"]
TW = ["tp_c20_9y", "st15_c20_9y", "pgb_c20_9y", "pm_c20_9y", "fx_c20_9y", "fr_c20_9y", "rx_c20_9y", "lw_c20_9y"]
base = lab.account()
sb = lab.summary(base)
t0 = time.time()
rows = []
for b in C20 + TW:
    r = lab.account(members=[b])
    s = lab.summary(r)
    c = lab.compare(r, base, show=False, n_perm=5000)
    rows.append((b, s, c))
print("seconds per pool:", round((time.time() - t0) / len(rows), 2))
print(f"{'pool':14s} {'sum':>8s} {'noBest':>8s} {'up':>3s} {'worst':>6s} {'n':>4s} {'W':>3s} {'L':>3s} {'exp':>7s} {'norm':>7s} {'last5':>6s} | vs live: {'diff':>7s} {'better':>6s} {'worse':>5s} {'p':>5s}")
print(f"{'LIVE POOL':14s} {sb['sum_pct']:8.1f} {sb['sum_without_best_day']:8.1f} {sb['days_up']:3d} {sb['worst_day']:6.1f} {sb['trades']:4d} {sb['winners']:3d} {sb['losers']:3d} {sb['expiry_sum']:7.1f} {sb['normal_sum']:7.1f} {sum(list(sb['by_day'].values())[-5:]):6.1f}")
out = {}
for b, s, c in sorted(rows, key=lambda x: -x[1]["sum_pct"]):
    last5 = sum(list(s["by_day"].values())[-5:])
    print(f"{b:14s} {s['sum_pct']:8.1f} {s['sum_without_best_day']:8.1f} {s['days_up']:3d} {s['worst_day']:6.1f} {s['trades']:4d} {s['winners']:3d} {s['losers']:3d} {s['expiry_sum']:7.1f} {s['normal_sum']:7.1f} {last5:6.1f} |          {c['sum_diff']:7.1f} {c['better']:6d} {c['worse']:5d} {c['p_signflip']:5.3f}")
    out[b] = {"summary": s, "vs_live": c}
print()
print("day by day (account %, one book alone):")
days = sorted(base)
print(f"{'pool':14s} " + " ".join(f"{d[5:]:>6s}" for d in days))
print(f"{'LIVE POOL':14s} " + " ".join(f"{sb['by_day'][d]:6.0f}" for d in days))
for b, s, c in sorted(rows, key=lambda x: -x[1]["sum_pct"]):
    print(f"{b:14s} " + " ".join(f"{s['by_day'][d]:6.0f}" for d in days))
json.dump(out, open(os.path.join(HERE, "s01_single.json"), "w"), indent=1)
