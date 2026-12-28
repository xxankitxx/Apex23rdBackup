import pandas as pd
W='D:/ApexOptions/research/shadow30/agents/12_work/data/'
T=pd.read_csv(W+'table.csv')
for i,g in T.groupby('idea'):
    print('\n##',i)
    for r in g.sort_values(['book','set']).itertuples(): print(f"{r.book:18}{r.set:>5} n {r.n_old}>{r.n_new} avg {r.avg_old:+.2f}>{r.avg_new:+.2f} ctl {r.ctl_avg:+.2f} p{r.p} | day {r.day_old:+.1f}>{r.day_new:+.1f} gain {r.gain:+.1f}({r.lo:+.1f},{r.hi:+.1f}) o{r.odd:+.1f} e{r.even:+.1f} nb{r.nobest:+.1f} | early n{r.early_n} avg {r.early_avg:+.2f} gain{r.early:+.1f} | wl {r.winlost} up {r.newdays_up}")
