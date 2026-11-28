import json

data = json.load(open('research/audits/all_26_days_detailed_cache.json', encoding='utf-8'))
print(f'Total sessions in cache: {len(data)}')
for d in data:
    print(f"{d['idx']:02d} | {d['date']} | {d['dow']} | {d['book']:<16} | Tr:{d['trades']} | Net PnL: Rs {d['pnl']:>10,.2f} | CE PnL: Rs {d['ce_pnl']:>9,.0f} | PE PnL: Rs {d['pe_pnl']:>9,.0f}")
