# trades whose best reached the level at which the book's own rule promises a floor, and which still lost
from c import *
F=rows('last30'); F=F[F.cost<=0]
P={ 'lock18':(18,10,['spot_dc12_t12','spot_dc12_t12_first','spot_dc12_t12_1130','spot_dual','spot_dual_rg','spot_dual_lvl','spot_pb45','lvl_trail','lvl_trail_re','lvl_trail_rx','t28_gap','t28_d46','t28_ts','t28_mh15','t28_req','t28_core','edge_gate_only','spot_orb45']),
 'be8':(8,0,['lvl_trail_be','lvl_trail_rx_be']),'early4.5':(4.5,0,['t28_fill','t28_all','t28_core_fill','t28_d46_fill','t28_fwd']),'tt8':(8,0,['t28_tt8'])}
Y=['c20_9y','c20_9x','c20_9s','c20_9e','c20_9h','c20_9t','c20_9v','c20_8x','fx_c20_9y','fr_c20_9y','ts_c20_9y','thr_sis','thr_hw','ch_break','noise_brk','orbfade','itm_vw','adv_expand','sq_expand']
pd.set_option('display.width',240,'display.max_rows',300,'display.max_colwidth',70)
for n,(arm,_,bs) in P.items():
    x=F[F.book.isin(bs)&(F.peak_ret>=arm)]; print('==',n,len(x)); print(x.groupby('book').agg(n=('cost','size'),mean=('cost','mean'),worst=('cost','min'),ret=('ret','mean')).round(1)); print(x.sort_values('cost').drop_duplicates('trade').head(10)[['day','book','rr','strike','minute','peak_ret','peak_bid','ret','cost','reason']].to_string())
x=F[F.book.isin(Y)]; x=x[np.where(x.dte==0,x.peak_bid>=15,(x.peak_bid>=8)&(x.day>='2026-11-21'))]; print('== Leader type floors',len(x)); print(x.groupby('book').agg(n=('cost','size'),mean=('cost','mean'),worst=('cost','min'),ret=('ret','mean')).round(1)); print(x.sort_values('cost').drop_duplicates('trade').head(25)[['day','book','dte','rr','strike','minute','peak_ret','peak_bid','ret','cost','reason']].to_string())
