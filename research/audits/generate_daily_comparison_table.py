import json

data = json.load(open('research/audits/doc105_results/multi_book_comparison.json', encoding='utf-8'))
books = ['conductor', 'c20_9y', 'c20_8x', 'c20_9x', 'conductor_alt', 'adv_expand']

all_days = [d['day'] for d in data['conductor']]

header = f"| {'Date':<10} | {'conductor':<17} | {'c20_9y':<17} | {'c20_8x':<17} | {'c20_9x':<17} | {'conductor_alt':<17} | {'adv_expand':<17} |"
print(header)
print("|" + "-"*12 + "|" + ("-"*19 + "|")*6)

for i, day in enumerate(all_days):
    row = [f"{day:<10}"]
    for b in books:
        day_info = data[b][i]
        if not day_info['active']:
            row.append(f"{'--':^17}")
        else:
            pnl = day_info['pnl']
            tr = day_info['trades']
            w = day_info['wins']
            s = f"Rs {pnl:>8,.0f} ({w}/{tr})"
            row.append(f"{s:<17}")
    print("| " + " | ".join(row) + " |")

print("|" + "-"*12 + "|" + ("-"*19 + "|")*6)
# Totals row
row_tot = [f"{'TOTAL':<10}"]
for b in books:
    tot_pnl = sum(d['pnl'] for d in data[b] if d['active'])
    tot_tr = sum(d['trades'] for d in data[b] if d['active'])
    tot_w = sum(d['wins'] for d in data[b] if d['active'])
    s = f"Rs {tot_pnl:>8,.0f} ({tot_w}/{tot_tr})"
    row_tot.append(f"{s:<17}")
print("| " + " | ".join(row_tot) + " |")
