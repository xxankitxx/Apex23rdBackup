import json

d = json.load(open("data/paper/2026-10-19.json", encoding="utf-8"))
gap5 = d.get("gap5_s0.4", {}).get("trades", [])
print(f"Total trades in gap5_s0.4 on 19 Oct: {len(gap5)}")
for t in gap5:
    entry = float(t.get("entry", 0))
    exit_ = float(t.get("exit", 0))
    pts = exit_ - entry
    print(f"[{t.get('time_in')} -> {t.get('time_out')}] {t.get('rr')} {t.get('strike')} | @ {entry:.2f} -> {exit_:.2f} | Pts: {pts:+.2f} | Reason: {t.get('reason')} | Trigger: {t.get('why')}")
