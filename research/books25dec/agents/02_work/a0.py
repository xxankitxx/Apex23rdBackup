import sys; sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B, pandas as pd, datetime as dt
pd.set_option('display.width',260,'display.max_columns',40,'display.max_rows',200)
d=B.trades(); 
for b in ['spot_orb45','spot_orb45_r002','spot_orb45_r003','spot_orb45_r005']:
    x=d[d.book==b]; print(b,len(x),x.day.nunique(),x.net.mean(),x.real_net.mean())
x=d[d.book.str.startswith('spot_orb45')].copy()
x['tin']=[dt.datetime.fromtimestamp(t).strftime('%H:%M:%S') for t in x.t_in]
print(x.groupby(['day','rr','tin']).size().to_string())
x=x[x.book=='spot_orb45']
print(x[['day','tin','rr','strike','dte','hold_min','entry','over_mid_pct','spread_pct','prem30','prem60','prem120','prem300','dip30','dip60','dip120','peak_bid','low_bid','ret','real_net','reason']].to_string())
r=pd.read_csv(B.H+'trades.csv',low_memory=False); r=r[r.book.str.startswith('spot_orb45')]; print(len(r[r.book=='spot_orb45']), set(r.day)-set(x.day))
import json
j=json.load(open('D:/ApexOptions/data/paper/2026-12-23.json',encoding='utf-8'))['spot_orb45']; print(json.dumps(j['trades'][:1],default=str)[:6000]); print([k for k in j])
