import json
from pathlib import Path

# Evaluate candidate causal rules on 2026-11-23 and all recorded conductor days
def load_session(day):
    p = Path(f"data/paper/{day}.json")
    if not p.exists():
        return None
    d = json.loads(p.read_text(encoding="utf-8"))
    return d.get("conductor", {}).get("trades", [])

days = ["2026-11-09", "2026-11-11", "2026-11-12", "2026-11-13", "2026-11-16", 
        "2026-11-17", "2026-11-18", "2026-11-19", "2026-11-20", "2026-11-23"]

print("=== EMPIRICAL EVALUATION ACROSS ALL 10 CONDUCTOR SESSIONS ===")

for day in days:
    trades = load_session(day)
    if not trades:
        continue
    
    # Analyze CE vs PE under extreme VWAP stretch
    ce_count = sum(1 for t in trades if t.get("rr") == "CE" or "|CE" in str(t.get("key")))
    pe_count = sum(1 for t in trades if t.get("rr") == "PE" or "|PE" in str(t.get("key")))
    ce_pnl = sum(t.get("pnl_rs", 0) for t in trades if t.get("rr") == "CE" or "|CE" in str(t.get("key")))
    pe_pnl = sum(t.get("pnl_rs", 0) for t in trades if t.get("rr") == "PE" or "|PE" in str(t.get("key")))
    
    # Check trades taken when spot is deep below VWAP (vwap_z < -2.0)
    counter_ce = [t for t in trades if (t.get("rr") == "CE" or "|CE" in str(t.get("key"))) 
                  and t.get("weather_trig", {}).get("vwap_z") is not None 
                  and float(t.get("weather_trig", {}).get("vwap_z")) < -2.0]
    counter_ce_pnl = sum(t.get("pnl_rs", 0) for t in counter_ce)
    
    print(f"{day}: Total {len(trades):>2} | CE PnL: Rs {ce_pnl:>9,.2f} | PE PnL: Rs {pe_pnl:>9,.2f} | Deep-CE (vwap_z<-2): {len(counter_ce)} trades (Rs {counter_ce_pnl:>9,.2f})")
