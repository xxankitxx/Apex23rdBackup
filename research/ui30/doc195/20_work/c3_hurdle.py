"""Step 5, 'the spread and depth hurdle': what it was for the pair's trades, and what the whole quantity really cost in the account since 23 Dec."""
from m1_main import *
import statistics as st
X=cohorts()['Both live books']; c=lambda r:fee(r['qty'],r['entry_ask']*r['qty'],True,r['day'])+fee(r['qty'],r['entry_bid']*r['qty'],False,r['day'])
rs=[(r['entry_ask']-r['entry_bid'])*r['qty']+c(r) for r in X]; print('spread and charges in rupees: middle',round(st.median(rs)),'from',round(min(rs)),'to',round(max(rs)),'| spread alone',round(st.median([(r['entry_ask']-r['entry_bid'])*r['qty'] for r in X])),'| in % of the price',round(st.median([100*x/(r['entry_ask']*r['qty']) for x,r in zip(rs,X)]),2))
A=[r for r in cohorts()['Account'] if r['true_fill']]; print(len(A),'account trades with the real order-book price')
for r in A: print(r['day'],r['time_in'],r['src'],r['qty'],'best ask',r['entry_ask'],'paid',r['fill_entry'],'best bid at sale',r['exit_bid'],'sold',r['fill_exit'],'deeper than the best price, rupees',round((r['fill_entry']-r['entry_ask'])*r['qty']+(r['exit_bid']-r['fill_exit'])*r['qty']),'charges',round(r['fees_rs']))
v=[(r['fill_entry']-r['entry_ask'])*r['qty']+(r['exit_bid']-r['fill_exit'])*r['qty'] for r in A]; print('middle',round(st.median(v)),'sum',round(sum(v)))
