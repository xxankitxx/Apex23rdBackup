import sys, time
sys.path.insert(0, r'D:\ApexOptions\data\research\14nov\work')
import arena
A = r'D:\ApexOptions\data\research\14nov\agents\trend_day'
for gen, nm, note in ((A + r'\gen_trend_day.py', "union", "trend-day breadth-divergence fade + range-day edge fade, normal days, default ladder"),
                      (A + r'\gen_td_div.py', "div", "trend-day breadth-divergence fade only"),
                      (A + r'\gen_td_with.py', "with", "theme hypothesis: buy pullbacks with a detected trend day (hw one-sided, VWAP side)")):
    t = time.time()
    R = arena.evaluate(gen, name=nm, splits=("found",), day_types=("normal",), save=A + rf'\trades_found_{nm}.parquet')
    arena.record("trend_day", nm, R, note + " [found]")
    arena.report(R); print(nm, "secs", round(time.time() - t), flush=True)
