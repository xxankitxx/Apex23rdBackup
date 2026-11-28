import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from apex.conductor import diary, account_sim
from apex.engine import conductor as cond

days_books, _ = diary.load_days("data/paper")
pool = cond.load_pool()

# Baseline: Quant Protected
base_sim = account_sim.simulate(days_books, pool, asof="all", policy="regime")

base_pnl = sum(d["pnl_rs"] for d in base_sim.values())
base_trades = sum(len(d["trades"]) for d in base_sim.values())
base_wins = sum(d["wins"] for d in base_sim.values())
base_losses = sum(d["losses"] for d in base_sim.values())

print(f"BASELINE: Trades={base_trades}, Wins={base_wins}, Losses={base_losses}, PnL=Rs {base_pnl:,.2f}")

# Let's inspect each trade under dynamic early cushion:
# If a trade had peak_pct >= 4.5%, what happens if it exits at +0.5% (scratch) instead of taking -7% loss?
raw_lookup = {}
for day, books in days_books.items():
    for bname, b in books.items():
        if isinstance(b, dict):
            for tr in b.get("trades", []):
                tin = round(float(tr.get("t_in") or 0.0), 1)
                trigt = round(float(tr.get("trigger_t") or 0.0), 1)
                raw_lookup[(day, tr.get("key"), tin)] = tr
                raw_lookup[(day, tr.get("key"), trigt)] = tr

for arm_thresh in [4.0, 4.5, 5.0, 5.5]:
    cushion_saved_trades = 0
    cushion_pnl_delta = 0.0
    
    for day, dres in base_sim.items():
        for t in dres["trades"]:
            if t["pnl_rs"] < 0:
                tin = round(float(t.get("t_in") or 0.0), 1)
                trigt = round(float(t.get("trigger_t") or 0.0), 1)
                raw = raw_lookup.get((day, t.get("key"), tin)) or raw_lookup.get((day, t.get("key"), trigt)) or t
                entry = float(raw.get("entry") or t.get("entry") or 0.0)
                peak_pts = float(raw.get("peak_pts") or 0.0)
                pk_pct = (peak_pts / entry * 100.0) if entry > 0 else float(raw.get("gt_peak") or 0.0)
                
                if pk_pct >= arm_thresh:
                    cushion_saved_trades += 1
                    # instead of losing ret_pct (e.g. -7.3%), it exits at +0.5%
                    old_loss_rs = t["pnl_rs"]
                    # new PnL at +0.5%
                    qty = t["qty"]
                    new_exit = entry * 1.005
                    new_pnl_rs = qty * (new_exit - entry)
                    cushion_pnl_delta += (new_pnl_rs - old_loss_rs)
                    
    print(f"Dynamic Cushion (arm >= +{arm_thresh:.1f}% -> floor +0.5%):")
    print(f"  Converts {cushion_saved_trades} losses into scratch/small wins!")
    print(f"  PnL boost: +Rs {cushion_pnl_delta:,.2f} -> Total PnL: Rs {base_pnl + cushion_pnl_delta:,.2f}")
    print(f"  New Losses: {base_losses - cushion_saved_trades} / {base_trades} (Loss Rate: {(base_losses - cushion_saved_trades)/base_trades*100:.1f}%)")
