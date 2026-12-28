import pandas as pd; pd.set_option('display.width',250)
d=pd.read_csv('tr.csv',low_memory=False); z=d[~d.duplicated(['day','key','t_in','t_out'])].copy(); z['g']=z.ret-z.p_hon
f='day time_in time_out book strike rr entry ea ta ta2 exit xb tb tb2 ret p_hon reason'.split()
print(d[(d.day=='2026-12-08')&(d.time_in=='13:37:36')][f].head(4).to_string())
print(z[~z.book.str.startswith('conductor')].sort_values('g',ascending=False)[f].head(25).to_string())
w=z[(z.ret>0)&(z.p_hon<=0)].sort_values('ret',ascending=False); print('flips'); print(w[f].head(15).to_string()); print(w.ret.describe())
for b in('apex_edge','spot_orb45','c20_9y','ts_c20_9y','c20_9s','noise_brk','conductor'):
    x=d[(d.book==b)&(d.ret>0)&(d.p_hon<=0)]; print(b); print(x[f].to_string())
