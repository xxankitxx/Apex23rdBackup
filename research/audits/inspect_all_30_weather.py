import json

with open("data/paper/2026-11-23.json", encoding="utf-8") as f:
    d = json.load(f)

trades = d["conductor"]["trades"]

print(f"{'#':<3} | {'Time':<8} | {'Src':<10} | {'Side':<4} | {'Strike':<6} | {'Entry':<6} | {'Exit':<6} | {'PnL (Rs)':<11} | {'pos_in_rng':<10} | {'reg_ext':<7} | {'dist_hi':<7} | {'dist_lo':<7} | {'vwap_z':<6} | {'Reason'}")
print("-" * 125)

for i, t in enumerate(trades, 1):
    w = t.get("weather_trig", {})
    side = t.get("rr")
    tin = t.get("time_in")
    src = t.get("src")
    k = t.get("strike")
    entry = float(t.get("entry", 0))
    exit_ = float(t.get("exit", 0))
    pnl = float(t.get("pnl_rs", 0))
    pos_rng = f"{float(w.get('pos_in_range', 0)):.4f}" if w.get('pos_in_range') is not None else "None"
    reg_ext = f"{float(w.get('regime_ext_pct', 0)):.1f}" if w.get('regime_ext_pct') is not None else "None"
    dist_hi = f"{float(w.get('dist_hi', 0)):.1f}" if w.get('dist_hi') is not None else "None"
    dist_lo = f"{float(w.get('dist_lo', 0)):.1f}" if w.get('dist_lo') is not None else "None"
    vwap_z = f"{float(w.get('vwap_z', 0)):.2f}" if w.get('vwap_z') is not None else "None"
    reason = str(t.get("reason", ""))[:25]
    print(f"{i:02d}  | {tin:<8} | {src:<10} | {side:<4} | {k:<6} | {entry:>6.2f} | {exit_:>6.2f} | Rs {pnl:>8,.2f} | {pos_rng:<10} | {reg_ext:<7} | {dist_hi:<7} | {dist_lo:<7} | {vwap_z:<6} | {reason}")
