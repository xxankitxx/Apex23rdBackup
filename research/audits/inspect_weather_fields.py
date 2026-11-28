import json

with open("data/paper/2026-11-23.json", encoding="utf-8") as f:
    d = json.load(f)

trades = d["conductor"]["trades"]
print("Available weather fields in trade 1:")
w0 = trades[0].get("weather_trig", {})
for k in sorted(w0.keys()):
    print(f"  {k}: {w0[k]}")

print("\n--- SELECTED TRADES WEATHER COMPARISON ---")
for i in [1, 4, 5, 9, 13, 14, 20, 24]:
    t = trades[i]
    w = t.get("weather_trig", {})
    src = t.get("src")
    side = t.get("rr")
    tin = t.get("time_in")
    pnl = t.get("pnl_rs")
    print(f"Trade {i+1:02d} [{tin}] {src} {side} (PnL: Rs {pnl:,.2f}):")
    print(f"  er60: {w.get('er60')}, vwap_dist: {w.get('vwap_dist')}, srng: {w.get('srng')}, pos_in_range: {w.get('pos_in_range')}")
    print(f"  regime_ext_pct: {w.get('regime_ext_pct')}, spot: {t.get('spot_in')}, vwap: {w.get('vwap')}")
