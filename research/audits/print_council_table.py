import json

data = json.load(open('research/audits/doc105_results/council_loss_reduction_results.json', encoding='utf-8'))
print(f"| {'Date':<10} | {'Status':<8} | {'Trades':<8} | {'W/L':<8} | {'Win Rate':<8} | {'Daily Net P&L':<20} | {'Ending Capital':<20} |")
print("|" + "-"*12 + "|" + ("-"*10 + "|")*4 + ("-"*22 + "|")*2)
for d in data:
    day = d['day']
    st = d['status']
    tr = d['trades']
    w, l = d['wins'], d['losses']
    wr = d['wr']
    pnl = d['pnl']
    cap = d['end_cap']
    print(f"| {day:<10} | 🟢 {st:<5} | {tr:<8} | {w}W/{l}L   | {wr:>5.1f}%  | Rs {pnl:>15,.2f} | Rs {cap:>15,.2f} |")
tot_pnl = sum(d['pnl'] for d in data)
tot_tr = sum(d['trades'] for d in data)
tot_w = sum(d['wins'] for d in data)
tot_l = sum(d['losses'] for d in data)
tot_wr = tot_w / tot_tr * 100
print("|" + "-"*12 + "|" + ("-"*10 + "|")*4 + ("-"*22 + "|")*2)
print(f"| {'TOTAL':<10} | 10G/0R   | {tot_tr:<8} | {tot_w}W/{tot_l}L   | {tot_wr:>5.1f}%  | Rs {tot_pnl:>15,.2f} | {'---':<20} |")
