import hdr, pandas as pd
T=pd.read_csv('D:/ApexOptions/docs/194_ALL_RECORDED_TRADES_25DEC.csv',usecols=['session','book','key','t_in','spot_in','delta_in','entry','entry_ask','entry_bid','trigger_t','fill_delay_s'],encoding='utf-8-sig',dtype={'session':'category','key':'category','book':'category'})
T=T.drop_duplicates(['session','key','t_in','book']); T.to_pickle('cols2.pkl.gz',compression={'method':'gzip','compresslevel':1}); print(len(T),T.spot_in.notna().sum(),T.delta_in.notna().sum())
