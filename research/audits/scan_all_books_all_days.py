import json
from pathlib import Path

files = sorted(Path("data/paper").glob("2026-*.json"))

print("AUDIT OF BOOKS ACROSS ALL DAYS:")
for p in files:
    d = json.load(open(p, encoding="utf-8"))
    day_str = p.stem
    profitable_books = []
    losing_books = []
    
    for book_name, b in d.items():
        if not isinstance(b, dict):
            continue
        trades = b.get("trades", [])
        if not trades:
            continue
        
        # Calculate PnL with Whole Lots on 1 Lakh capital
        cap = 100000.0
        w_cnt = 0
        l_cnt = 0
        for t in trades:
            entry = float(t.get("entry", 0))
            exit_ = float(t.get("exit", 0))
            pts = exit_ - entry
            lots = int(cap // (entry * 65))
            if lots > 0:
                pnl = lots * 65 * pts
                cap += pnl
                if pnl > 0:
                    w_cnt += 1
                elif pnl < 0:
                    l_cnt += 1
        day_pnl = cap - 100000.0
        if day_pnl > 0:
            profitable_books.append((book_name, day_pnl, len(trades), w_cnt, l_cnt))
        elif day_pnl < 0:
            losing_books.append((book_name, day_pnl, len(trades), w_cnt, l_cnt))
            
    profitable_books.sort(key=lambda x: x[1], reverse=True)
    losing_books.sort(key=lambda x: x[1])
    
    best = profitable_books[0] if profitable_books else ("NONE", 0, 0, 0, 0)
    print(f"{day_str} | Active Books: {len(profitable_books) + len(losing_books)} | Profitable: {len(profitable_books)} | Losing: {len(losing_books)} | Top Book: {best[0]} (Rs {best[1]:+,.2f}, {best[2]} tr, {best[3]}W/{best[4]}L)")
