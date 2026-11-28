import json

with open("data/paper/2026-11-23.json", encoding="utf-8") as f:
    d = json.load(f)

for book_name in ["spot_ft_prem10", "edge_bracket_only", "apex_edge", "spot_dc12_t12_first"]:
    b = d.get(book_name, {})
    trades = b.get("trades", [])
    print(f"\n=================== {book_name} (Trades: {len(trades)}) ===================")
    for i, t in enumerate(trades[:15], 1):
        print(f"{i:02d} | {t.get('time_in')} -> {t.get('time_out')} | {t.get('rr')} {t.get('strike')} | {t.get('lots')} lots @ {t.get('entry')} -> {t.get('exit')} | PnL: Rs {t.get('pnl_rs'):+,.2f} ({t.get('pnl_pts'):+.2f} pts) | {t.get('reason')}")
