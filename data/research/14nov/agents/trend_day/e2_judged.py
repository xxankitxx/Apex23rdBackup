"""the finalists, ONCE each on judged and window, after tuning on found was finished."""
import sys, time
sys.path.insert(0, r'D:\ApexOptions\data\research\14nov\work')
import arena
A = r'D:\ApexOptions\data\research\14nov\agents\trend_day'
for gen, nm in ((A + r'\gen_trend_day.py', "union"), (A + r'\gen_td_div.py', "div")):
    t = time.time()
    R = arena.evaluate(gen, name=nm, splits=("judged", "window"), day_types=("normal",), save=A + rf'\trades_jw_{nm}.parquet')
    arena.record("trend_day", nm, R, "finalist, judged + window, once")
    arena.report(R); print(nm, "secs", round(time.time() - t), flush=True)
