"""One small file with the six books only, so later checks take a second."""
import hdr, time, pandas as pd
t=time.time(); D=pd.read_pickle('D.pkl.gz'); print('read',round(time.time()-t),'s')
for c in ('day','book','key'): D[c]=D[c].astype(str)
S=D[D.book.isin(['apex_edge','spot_orb45','conductor','noise_brk','ts_c20_9y','random_entry'])].copy(); S.to_pickle('six.pkl'); print(len(S))
A=D[['day','book','key','t_in','t_out','hold_s','qty','res','paid_per_unit','sold_per_unit','basis','ok','st','gap','align','share','gapmax','first_s','best_net','hi','real','peak192']].copy()
for c in ('day','book','key','basis','st','gap'): A[c]=A[c].astype('category')
A.to_pickle('all_small.pkl'); print('done',round(time.time()-t),'s')
