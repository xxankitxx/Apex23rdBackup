"""s18: one line per volatility item for the report, from the csv files written by s03 (scan) and s06 (dose-response)."""
import pandas as pd
from common import ITEMS, book

pd.set_option("display.width", 250); pd.set_option("display.max_rows", 600); pd.set_option("display.max_colwidth", 60)
S = pd.read_csv("scan_c20_9y.csv")
D = pd.read_csv("dose_response.csv").set_index("item")
c = book("c20_9y")
rows = []
for it in ITEMS:
    s = S[(S.item == it) & S.size_ok]
    n = int(c["w_" + it].notna().sum())
    if not len(s):
        rows.append(dict(item=it, known_on=n, rho_within_day=None, best_veto="-", blocks="", p_single=None))
        continue
    b = s.sort_values("p_shuffle").iloc[0]
    rows.append(dict(item=it, known_on=n, rho_within_day=D.rho_within_day.get(it), best_veto=b["cond"], blocks=f'{int(b["n"])} ({int(b["win"])}W/{int(b["lose"])}L, {b["sum"]:+.0f} %, {int(b["days"])}d)',
                     p_single=round(b["p_shuffle"], 3)))
T = pd.DataFrame(rows)
print("| item | known on (of 88) | rank corr. within day | its best veto of 10 | what that blocks | single-test p |")
print("|---|---|---|---|---|---|")
for _, r in T.iterrows():
    rho = "" if pd.isna(r["rho_within_day"]) else f'{r["rho_within_day"]:+.2f}'
    p = "" if pd.isna(r["p_single"]) else f'{r["p_single"]:.3f}'
    print(f'| {r["item"]} | {r["known_on"]} | {rho} | {r["best_veto"]} | {r["blocks"]} | {p} |')
print("\nitems whose best veto has single p <= 0.05:", int((T.p_single <= 0.05).sum()), "of", len(T), "- each is the best of about ten, so about",
      round(len(T) * (1 - 0.95 ** 8), 0), "would be expected by chance if the ten were 8 independent tries")
