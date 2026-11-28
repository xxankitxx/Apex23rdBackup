"""s00: how long does a fastlab day take to load, and what does the live day hold? (discovery sessions only)"""
import sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import numpy as np
from apex import fastlab as FL

days = lab.fast_days()
print("fast days:", days)
t0 = time.time()
D = FL.load_day(days[0])
t1 = time.time()
L = FL.live_day(D)
t2 = time.time()
print(f"load_day {t1 - t0:.1f}s live_day {t2 - t1:.1f}s")
print("keys", sorted(D.keys()))
print("K", D["K"][:5], "...", D["K"][-5:], len(D["K"]))
print("L.K n", len(L.K), "bnf finite", np.isfinite(L.bnf).mean(), "fin finite", np.isfinite(L.fin).mean(), "spot finite", np.isfinite(L.spot).mean())
print("fwd finite", np.isfinite(L.fwd).mean(), "fut finite", np.isfinite(L.fut).mean())
print("black share", D["black"].mean(), "dte0", D["dte0"], "expiry", D["expiry"])


class Null:
    def on_second(self, i, D, pos):
        return None

t3 = time.time()
tr = lab.play_class(D, L, Null)
print(f"play null {time.time() - t3:.2f}s trades {len(tr)}")
t3 = time.time()
tr = FL.play(D, L, "c20_9y")
print(f"play c20_9y {time.time() - t3:.2f}s trades {len(tr)}", [(t['t_in'], t['side'], round(t['ret'], 1), t['why']) for t in tr])
