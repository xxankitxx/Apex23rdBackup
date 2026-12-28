import hdr, pandas as pd
T=pd.read_csv('D:/ApexOptions/docs/194_ALL_RECORDED_TRADES_25DEC.csv',usecols=['session','time_in','key','t_in','t_out','hold_s','book'],encoding='utf-8-sig',dtype={'session':'category','key':'category','book':'category','time_in':str})
print(len(T)); T.to_pickle('tin.pkl.gz',compression={'method':'gzip','compresslevel':1})
