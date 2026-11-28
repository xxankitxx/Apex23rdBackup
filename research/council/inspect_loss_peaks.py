import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from apex.conductor import diary, account_sim
from apex.engine import conductor as cond

days_books, _ = diary.load_days("data/paper")
pool = cond.load_pool()
quant_sim = account_sim.simulate(days_books, pool, asof="all", policy="regime")

raw_trade_lookup = {}
for day, books in days_books.items():
    for bname, b in books.items():
        if isinstance(b, dict):
            for tr in b.get("trades", []):
                k = (day, round(float(tr.get("trigger_t") or tr.get("t_in") or 0.0), 1), tr.get("key"))
                raw_trade_lookup[k] = tr

losses = []
for day, rec in quant_sim.items():
    for t in rec["trades"]:
        if t["pnl_rs"] < 0:
            trig_k = (day, round(float(t.get("trigger_t") or t.get("t_in") or 0.0), 1), t.get("key"))
            raw = raw_trade_lookup.get(trig_k) or t
            losses.append((day, t, raw))

print(f"Total Losses Analyzed: {len(losses)}")

# Check peak points / peak return reached before stop out
peak_returns = []
for day, t, raw in losses:
    entry = float(raw.get("entry") or 0.0)
    best_prem = float(raw.get("best_prem") or raw.get("peak_pts", 0.0) + entry or 0.0)
    peak_pts = float(raw.get("peak_pts") or 0.0)
    if entry > 0 and peak_pts > 0:
        peak_ret = (peak_pts / entry) * 100.0
        peak_returns.append((day, t, peak_ret, peak_pts, entry))

print(f"Losses with recorded positive peak: {len(peak_returns)} / {len(losses)}")
print(f"Average Peak Gain Reached Before Stopping Out: {sum(r[2] for r in peak_returns)/len(peak_returns):.2f}%")
print(f"Losses that reached >= +4.0% gain before stopping out: {sum(1 for r in peak_returns if r[2] >= 4.0)} / {len(peak_returns)}")
print(f"Losses that reached >= +5.0% gain before stopping out: {sum(1 for r in peak_returns if r[2] >= 5.0)} / {len(peak_returns)}")

print("\nSample of Losses and their Peak Gains:")
for day, t, peak_ret, peak_pts, entry in peak_returns[:15]:
    ret = t.get("ret_pct", 0.0)
    src = t["src"]
    tin = t["time_in"]
    print(f"  {day} | {src} {tin} | PEAK GAIN: +{peak_ret:5.2f}% (+{peak_pts:.1f} pts) -> FINAL EXIT: {ret:+5.2f}%")
