import hdr, pandas as pd
T=pd.read_csv('D:/ApexOptions/docs/194_ALL_RECORDED_TRADES_25DEC.csv',usecols=['session','book','key','t_in','t_out','hold_s','entry','exit','entry_bid','entry_ask','exit_bid','exit_ask','qty','true_fill','fill_entry','fill_exit','net_rs','trade_age_in'],encoding='utf-8-sig',dtype={'session':'category','key':'category','book':'category','true_fill':str})
T.to_pickle('cols.pkl.gz',compression={'method':'gzip','compresslevel':1}); print(len(T))
