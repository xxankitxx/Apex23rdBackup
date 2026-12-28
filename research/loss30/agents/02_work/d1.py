import sys; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L, pandas as pd, pickle
F=L.facts(); print(list(F.columns)); pd.set_option('display.width',250,'display.max_columns',40,'display.max_rows',200)
bs=['spot_ft_prem10','spot_orb45','spot_orb45_r003','orbfade','mem_brk']
f=F[F.book.isin(bs)]
print(f.groupby(['book','period','how']).cost.agg(['size','sum','mean']).round(2))
print(f.groupby(['book','period','dear']).cost.agg(['size','mean',lambda v:(v<=0).sum()]).round(2))
o=f[f.book.isin(['spot_orb45','orbfade'])].sort_values(['book','t_in'])
o['t']=pd.to_datetime(o.t_in+19800,unit='s').dt.strftime('%H:%M:%S')
print(o[['book','day','t','rr','strike','ask','cost','how','reason','peak_bid','t_peak','low_bid','prem30','prem60','prem120','vs_avg10','pos10','slip_pct','spread_pct','iv_rise','dip60','dear_n']].round(1).to_string())
R=pd.DataFrame(pickle.load(open('orb_right.pkl','rb'))); print(R.to_string())
