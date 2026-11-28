import json

d = json.load(open("data/paper/2026-10-19.json", encoding="utf-8"))
trades = d.get("m2.0_s0.5", {}).get("trades", [])
print(f"Total trades in m2.0_s0.5: {len(trades)}")
for t in trades[:15]:
    w = t.get("weather_trig") or t.get("weather") or {}
    print(f"[{t.get('time_in')}] {t.get('rr')} {t.get('strike')} | spot: {t.get('spot_in')} | entry: {t.get('entry')} -> {t.get('exit')} | pnl: {t.get('pnl_rs')} | vwap_z: {w.get('vwap_z')}")
