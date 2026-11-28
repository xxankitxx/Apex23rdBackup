import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from apex.conductor import diary, account_sim
from apex.engine import conductor as cond

days_books, _ = diary.load_days("data/paper")
pool = cond.load_pool()
base_sim = account_sim.simulate(days_books, pool, asof="all", policy="regime")

raw_lookup = {}
for day, books in days_books.items():
    for bname, b in books.items():
        if isinstance(b, dict):
            for tr in b.get("trades", []):
                tin = round(float(tr.get("t_in") or 0.0), 1)
                trigt = round(float(tr.get("trigger_t") or 0.0), 1)
                raw_lookup[(day, tr.get("key"), tin)] = tr
                raw_lookup[(day, tr.get("key"), trigt)] = tr

# Let's inspect winning trades
# For each winning trade that ended up > +8%, what was its exit reason, and did it dip below +0.5%?
# Note: In apex replay / tick data, if a trade reached peak >= 4.5%, does t28 trail or lock it?
# In paper.py, let's see how ticks update gt_peak and trail.
print("Checking winning trades...")
runners = []
small_wins = []

for day, dres in base_sim.items():
    for t in dres["trades"]:
        if t["pnl_rs"] > 0:
            tin = round(float(t.get("t_in") or 0.0), 1)
            trigt = round(float(t.get("trigger_t") or 0.0), 1)
            raw = raw_lookup.get((day, t.get("key"), tin)) or raw_lookup.get((day, t.get("key"), trigt)) or t
            ret = t.get("ret_pct", 0.0)
            entry = float(raw.get("entry") or t.get("entry") or 0.0)
            peak_pts = float(raw.get("peak_pts") or 0.0)
            pk_pct = (peak_pts / entry * 100.0) if entry > 0 else float(raw.get("gt_peak") or 0.0)
            
            if ret >= 8.0:
                runners.append((day, t, raw, ret, pk_pct))
            else:
                small_wins.append((day, t, raw, ret, pk_pct))

print(f"Total Winners: {len(runners) + len(small_wins)}")
print(f"  Runners (>= +8%): {len(runners)}, Small Wins (< +8%): {len(small_wins)}")
print(f"  Runners avg return: {sum(r[3] for r in runners)/len(runners):.2f}%, avg peak: {sum(r[4] for r in runners)/len(runners):.2f}%")
