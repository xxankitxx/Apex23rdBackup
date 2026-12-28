"""The purchases of the books that buy when NIFTY breaks a range, and four others to compare, from the shared table of the loss study (docs/193). Small extract."""
from hdr import *
import pandas as pd
F=pd.read_pickle(R+'research/loss30/facts.pkl'); print(len(F),'rows'); print(list(F.columns)); 
K=['spot_dc12_t12_first','spot_ft_prem10','spot_dc12_t12','edge_breakout','ch_break','sq_expand','adv_expand','noise_brk','ec_noise_brk','spot_orb45','mem_brk','apex_edge','c20_9y','premium_momentum','straddle_spike','random_entry']
G=F[F.book.isin(K)].copy(); print(G.iloc[0].to_dict()); G.to_pickle(W+'books_raw.pkl')
L=G[G.period=='last30'] if 'period' in G else G
print(L.groupby('book').cost.agg(['size',lambda v:int((v<=0).sum()),'mean']).round(2).to_string())
