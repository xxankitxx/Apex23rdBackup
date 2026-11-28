import json
from pathlib import Path
from datetime import datetime

paper_files = sorted(Path("data/paper").glob("*.json"))

print(f"Total paper files found: {len(paper_files)}")

results = []

for p in paper_files:
    d_str = p.stem
    if not (d_str.startswith("2026-10-") or d_str.startswith("2026-11-")):
        continue
    
    dt = datetime.strptime(d_str, "%Y-%m-%d")
    dow = dt.strftime("%A")
    
    with open(p, encoding="utf-8") as f:
        data = json.load(f)
        
    # Check for conductor or champion trades
    # Let's inspect the top-level keys to see which book was active
    # If conductor exists and has trades, use conductor.
    # Otherwise, find the book with trades or champion
    
    active_book = "NONE"
    trades = []
    end_cap = 100000.0
    
    # Check if there's a conductor block
    if "conductor" in data and isinstance(data["conductor"], dict) and data["conductor"].get("trades"):
        active_book = "conductor"
        trades = data["conductor"]["trades"]
        end_cap = data["conductor"].get("capital", 100000.0)
    elif "trades" in data and isinstance(data["trades"], list) and data["trades"]:
        # Direct trades list
        trades = data["trades"]
        active_book = data.get("champion", "champion")
        end_cap = data.get("capital", 100000.0)
    else:
        # Search among individual book dictionaries for the champion
        champ_name = data.get("champion")
        if champ_name and champ_name in data and isinstance(data[champ_name], dict) and data[champ_name].get("trades"):
            active_book = champ_name
            trades = data[champ_name]["trades"]
            end_cap = data[champ_name].get("capital", 100000.0)
        else:
            # Look for any book that has trades
            for k, v in data.items():
                if isinstance(v, dict) and v.get("trades") and len(v.get("trades", [])) > 0:
                    if active_book == "NONE" or len(v["trades"]) > len(trades):
                        active_book = k
                        trades = v["trades"]
                        end_cap = v.get("capital", 100000.0)

    # Calculate metrics
    n_trades = len(trades)
    wins = sum(1 for t in trades if float(t.get("pnl_rs", 0)) > 0)
    losses = sum(1 for t in trades if float(t.get("pnl_rs", 0)) < 0)
    scratches = sum(1 for t in trades if float(t.get("pnl_rs", 0)) == 0)
    
    pnl_rs = sum(float(t.get("pnl_rs", 0)) for t in trades)
    pnl_pts = sum(float(t.get("pnl_pts", 0)) for t in trades)
    
    # Max drawdown within day
    cap_curve = [100000.0]
    c = 100000.0
    for t in trades:
        c += float(t.get("pnl_rs", 0))
        cap_curve.append(c)
    
    peak = 100000.0
    max_dd = 0.0
    for cv in cap_curve:
        if cv > peak:
            peak = cv
        dd = (cv - peak) / peak * 100.0
        if dd < max_dd:
            max_dd = dd
            
    win_rate = (wins / n_trades * 100.0) if n_trades > 0 else 0.0
    ret_pct = (pnl_rs / 100000.0) * 100.0
    
    # Spot info if available
    spot_in_vals = [float(t.get("spot_in", 0)) for t in trades if t.get("spot_in")]
    spot_range = (min(spot_in_vals), max(spot_in_vals)) if spot_in_vals else (None, None)
    
    results.append({
        "date": d_str,
        "dow": dow,
        "book": active_book,
        "trades": n_trades,
        "wins": wins,
        "losses": losses,
        "scratches": scratches,
        "win_rate": win_rate,
        "pnl_pts": pnl_pts,
        "pnl_rs": pnl_rs,
        "ret_pct": ret_pct,
        "end_cap": 100000.0 + pnl_rs,
        "max_dd": max_dd,
        "trade_list": trades,
        "spot_range": spot_range
    })

print(f"Successfully processed {len(results)} days.")
