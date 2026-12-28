import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import glob,numpy as np,pandas as pd
W='research/ui30/doc195/02_work/'; L=pd.read_pickle(W+'all.pkl.gz')[['day','key','t_in','trigger_t','trigger_ltp','fill_delay_s','true_fill','fill_entry','fill_in','book','entry','qty','time_in']]
X=pd.concat([pd.read_csv(f) for f in glob.glob(W+'exact_2026*.csv')]); X['k']=X.day+X.key+X.t_in.round(3).astype(str); L['k']=L.day+L.key+L.t_in.round(3).astype(str)
T=L[L.trigger_t.notna()].drop_duplicates('k').set_index('k'); X=X.join(T[['trigger_t','fill_delay_s']],on='k'); X['wait']=X.t_in-X.trigger_t
print('purchases checked packet by packet',len(X),'; with a stored trigger time',int(X.wait.notna().sum()))
Y=X[X.wait.notna()]; print('bid/ask already on the screen before the signal:',int((Y.age_quote>Y.wait).sum()),f'= {100*(Y.age_quote>Y.wait).mean():.0f} %; last print older than the signal:',int((Y.age_packet>Y.wait).sum()))
X['lead']=100*(X.last_exact/((X.bid+X.ask)/2)-1); print('quote older than the last packet (a price-only packet came after it):',f'{100*(X.age_quote>X.age_packet+.001).mean():.0f} %; quote age median {X.age_quote.median():.2f} s, 90 % under {X.age_quote.quantile(.9):.2f} s, longest {X.age_quote.max():.1f} s')
z=X[X.age_quote>X.age_packet+.001]; y=X[X.age_quote<=X.age_packet+.001]; print('next real ask against the written ask, absolute %: quote older than print',round(z.ask_move.abs().mean(),2),'; quote and print together',round(y.ask_move.abs().mean(),2))
F=L[(L.true_fill.astype(str)=='True')].drop_duplicates('k').set_index('k'); q=X[X.k.isin(F.index)].copy(); q['paid']=q.k.map(F.fill_entry); q['basis']=q.k.map(F.fill_in); print('\ntrue-fill purchases in the checked stretch of 23 Dec:',len(q)); print(q[['key','t_in','wait','age_packet','age_quote','entry','ask','paid','basis','next_ask','next_quote_s']].round(2).to_string())
