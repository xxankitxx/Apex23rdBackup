"""
Causal All-Days Account Replay Script.
Evaluates production books across all 26 taped sessions with:
- Starting capital: fresh Rs 1,00,000 every single morning.
- Sizing: strictly 100% all-in whole lots (int(capital // (entry * 65)) * 65).
- Symmetrical Pillar 1 adverse VWAP veto (vwap_z < -2.0 for both CE and PE).
- NO circuit breakers, NO pauses, NO daily loss limits, NO position sizing changes, NO time-of-day bans.
- Zero hindsight: no post-hoc sorting or book switching.
"""
import json
from pathlib import Path

files = sorted(Path("data/paper").glob("2026-*.json"))

books_to_test = ["conductor", "c20_9y", "adv_expand", "c20_8x", "c20_9x", "conductor_alt"]

results = {b: [] for b in books_to_test}

for f in files:
    day = f.stem
    d = json.load(open(f, encoding="utf-8"))
    
    for b in books_to_test:
        if b not in d:
            results[b].append({"day": day, "trades": 0, "wins": 0, "losses": 0, "pnl": 0.0, "status": "NO_BOOK"})
            continue
            
        trades = d[b].get("trades", [])
        cap = 100000.0
        w = 0
        l = 0
        tot_pts = 0.0
        admitted = 0
        vetoed = 0
        
        for t in trades:
            # Pillar 1 adverse VWAP veto:
            w_trig = t.get("weather_trig") or t.get("weather") or {}
            vz = w_trig.get("vwap_z")
            if vz is not None:
                try:
                    vz_val = float(vz)
                    if vz_val < -2.0:
                        vetoed += 1
                        continue
                except:
                    pass
                    
            entry = float(t.get("entry", 0))
            exit_ = float(t.get("exit", 0))
            p = exit_ - entry
            if entry <= 0:
                continue
            lots = int(cap // (entry * 65))
            if lots <= 0:
                continue
            admitted += 1
            pnl = lots * 65 * p
            cap += pnl
            tot_pts += p
            if pnl > 0:
                w += 1
            elif pnl < 0:
                l += 1
                
        day_pnl = cap - 100000.0
        results[b].append({
            "day": day,
            "trades": admitted,
            "wins": w,
            "losses": l,
            "pts": round(tot_pts, 2),
            "pnl": round(day_pnl, 2),
            "cap": round(cap, 2),
            "vetoed": vetoed,
            "status": "GREEN" if day_pnl > 0 else "RED" if day_pnl < 0 else "FLAT"
        })

print(f"{'Book':<15} | {'Active Days':<11} | {'Green Days':<10} | {'Red Days':<8} | {'Flat Days':<9} | {'Total Trades':<12} | {'Win Rate':<8} | {'Total Net P&L (Rs)':<18}")
print("-" * 105)

for b in books_to_test:
    day_res = results[b]
    active = [r for r in day_res if r["status"] != "NO_BOOK" and r["trades"] > 0]
    green = [r for r in day_res if r["status"] == "GREEN"]
    red = [r for r in day_res if r["status"] == "RED"]
    flat = [r for r in day_res if r["status"] in ("FLAT", "NO_BOOK") or r["trades"] == 0]
    tot_tr = sum(r["trades"] for r in day_res)
    tot_w = sum(r["wins"] for r in day_res)
    tot_pnl = sum(r["pnl"] for r in day_res)
    wr = (tot_w / tot_tr * 100.0) if tot_tr > 0 else 0.0
    print(f"{b:<15} | {len(active):<11} | {len(green):<10} | {len(red):<8} | {len(flat):<9} | {tot_tr:<12} | {wr:>6.1f}%  | Rs {tot_pnl:>14,.2f}")

json.dump(results, open("research/audits/doc105_results/causal_all_days_replay.json", "w", encoding="utf-8"), indent=2)
