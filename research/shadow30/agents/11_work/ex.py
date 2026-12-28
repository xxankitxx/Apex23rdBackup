import pandas as pd,datetime as dt
a=pd.read_pickle('own30.pkl'); f=lambda t:(dt.datetime.fromtimestamp(t,dt.timezone(dt.timedelta(hours=5.5)))).strftime('%H:%M:%S')
def sh(x):
    for r in x.itertuples(): print(r.day,r.book,f(r.t_in),f(r.t_out),int(r.strike),r.rr,'entry',r.entry,'exit',r.exit,'cost %.1f'%r.cost,'nif %.1f'%r.nif,'peak %.1f'%r.peak_bid,r.reason[:40],r.regime,'|',r.why[:95])
for b in('straddle_spike','futures_only','premium_momentum','fade_switch','random_entry'):
    x=a[a.book==b]; sh(x.nsmallest(3,'cost')); sh(x.nlargest(1,'cost'))
sh(a[a.book.str.startswith('fade6')|(a.book=='fade20')|(a.book=='fade3x')])
x=a[(a.book=='fade_switch')]; g=x.groupby('day').size(); print(g.describe().round(1).to_dict())
