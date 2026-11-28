"""
Accurate Current System & Multi-Book Comparative Audit Across All 26 Sessions.
Compares the actual live-tracked production books:
1. conductor (Live Master Pool)
2. c20_9y (Live Champion / Council Leader)
3. c20_8x (Core Benchmark Book)
4. c20_9x (Wide-Trail Champion)
5. conductor_alt (Alternate Shadow Conductor)
6. adv_expand (New Council Expansion Book)

Under strictly:
- Fresh Rs 1,00,000 capital each morning.
- Sizing: strictly 100% all-in whole lots (int(capital // (entry * 65)) * 65).
- Symmetrical Pillar 1 adverse VWAP veto (vwap_z < -2.0 for both CE and PE).
- ZERO hindsight: each book is evaluated purely on its own chronological trades.
- ZERO circuit breakers, ZERO halts, ZERO sizing cuts, ZERO time-of-day blackouts.
"""
import json
from pathlib import Path

files = sorted(Path("data/paper").glob("2026-*.json"))

tracked_books = ["conductor", "c20_9y", "c20_8x", "c20_9x", "conductor_alt", "adv_expand"]

book_daily_data = {b: [] for b in tracked_books}

for f in files:
    day = f.stem
    d = json.load(open(f, encoding="utf-8"))
    
    for b in tracked_books:
        if day in ("2026-10-17", "2026-10-18"):
            book_daily_data[b].append({
                "day": day, "active": False, "trades": 0, "wins": 0, "losses": 0,
                "wr": 0.0, "pts": 0.0, "pnl": 0.0, "cap": 100000.0, "status": "WEEKEND"
            })
            continue
            
        if b not in d or "trades" not in d[b] or len(d[b]["trades"]) == 0:
            book_daily_data[b].append({
                "day": day, "active": False, "trades": 0, "wins": 0, "losses": 0,
                "wr": 0.0, "pts": 0.0, "pnl": 0.0, "cap": 100000.0, "status": "INACTIVE"
            })
            continue
            
        raw_trades = d[b]["trades"]
        cap = 100000.0
        w, l = 0, 0
        tot_pts = 0.0
        admitted_trades = []
        
        for t in raw_trades:
            # Symmetrical Pillar 1 adverse VWAP veto:
            w_trig = t.get("weather_trig") or t.get("weather") or {}
            vz = w_trig.get("vwap_z")
            if vz is not None:
                try:
                    if float(vz) < -2.0:
                        continue
                except (ValueError, TypeError):
                    pass
                    
            entry = float(t.get("entry", 0))
            exit_ = float(t.get("exit", 0))
            pts = exit_ - entry
            if entry <= 0:
                continue
            lots = int(cap // (entry * 65))
            if lots <= 0:
                continue
                
            pnl = lots * 65 * pts
            cap += pnl
            tot_pts += pts
            if pnl > 0:
                w += 1
            elif pnl < 0:
                l += 1
            admitted_trades.append({
                "time_in": t.get("time_in"),
                "time_out": t.get("time_out"),
                "side": t.get("rr"),
                "strike": t.get("strike"),
                "entry": entry,
                "exit": exit_,
                "pts": pts,
                "pnl": pnl,
                "cap": cap,
                "reason": t.get("reason", "")
            })
            
        day_pnl = cap - 100000.0
        n_tr = w + l
        wr = (w / n_tr * 100.0) if n_tr > 0 else 0.0
        book_daily_data[b].append({
            "day": day,
            "active": True,
            "trades": n_tr,
            "wins": w,
            "losses": l,
            "wr": wr,
            "pts": tot_pts,
            "pnl": day_pnl,
            "cap": cap,
            "status": "GREEN" if day_pnl > 0 else "RED" if day_pnl < 0 else "FLAT",
            "trades_list": admitted_trades
        })

# Print summary comparison table
print("=" * 115)
print("MULTI-BOOK COMPARATIVE PERFORMANCE AUDIT ACROSS ALL 26 SESSIONS")
print("=" * 115)
print(f"{'Strategy / Book':<16} | {'Active Days':<11} | {'Green Days':<10} | {'Red Days':<8} | {'Total Trades':<12} | {'Win Rate':<8} | {'Cumulative P&L (Rs)':<19} | {'Mean Day P&L'}")
print("-" * 115)

for b in tracked_books:
    days = book_daily_data[b]
    active_days = [d for d in days if d["active"]]
    green_days = [d for d in days if d["status"] == "GREEN"]
    red_days = [d for d in days if d["status"] == "RED"]
    tot_tr = sum(d["trades"] for d in active_days)
    tot_w = sum(d["wins"] for d in active_days)
    tot_pnl = sum(d["pnl"] for d in active_days)
    wr = (tot_w / tot_tr * 100.0) if tot_tr > 0 else 0.0
    mean_pnl = (tot_pnl / len(active_days)) if active_days else 0.0
    print(f"{b:<16} | {len(active_days):<11} | {len(green_days):<10} | {len(red_days):<8} | {tot_tr:<12} | {wr:>6.1f}%  | Rs {tot_pnl:>15,.2f} | Rs {mean_pnl:>11,.2f}")

json.dump(book_daily_data, open("research/audits/doc105_results/multi_book_comparison.json", "w", encoding="utf-8"), indent=2)
