import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import pandas as pd, math
W='D:/ApexOptions/research/ui30/doc195/05_work/'
o=pd.read_pickle(W+'pairjson.pkl.gz'); e=o[o.acct&(o.session>='2026-12-23')]
pd.set_option('display.width',250); pd.set_option('display.max_columns',40)
print(e[['session','src','key','qty','lots','time_in','time_out','t_in','t_out','entry','exit','entry_bid','entry_ask','exit_bid','exit_ask','fill_entry','fill_exit','fill_in','fill_out','buy_fee','fees_rs','net_rs','pnl_rs']].to_string())
def sell(v,q): return 1.18*(20*math.ceil(q/1755)+.0003563*v)+.0015*v
for r in e.itertuples():
    q=r.qty; P=(r.fill_entry*q+r.buy_fee+23.6*math.ceil(q/1755))/(q*(1-.0015-1.18*.0003563)); s=sell(r.fill_exit*q,q)
    n=r.fill_exit*q-s-r.fill_entry*q-r.buy_fee
    print(r.session,r.time_in,q,'paid',r.fill_entry,'break-even sale price %.4f'%P,'rise %.3f = %.3f %%'%(P-r.fill_entry,100*(P/r.fill_entry-1)),'buy charge',r.buy_fee,'sale charge model %.2f booked %.2f'%(s,r.fees_rs-r.buy_fee),'net model %.2f booked %.2f'%(n,r.net_rs),'spread at buy',round((r.entry_ask-r.entry_bid)*q,2),'at sale',round((r.exit_ask-r.exit_bid)*q,2))
