import pandas as pd,datetime as dt
T=pd.read_pickle('T.pkl'); 
def u(d,h): return pd.Timestamp(f'{d} {h}',tz='Asia/Kolkata').timestamp()
W=[(u('2026-11-13','11:30:00'),u('2026-11-13','12:23:00')),(u('2026-12-24','12:33:28'),u('2026-12-24','12:50:33')),(u('2026-12-24','14:48:06'),u('2026-12-24','14:50:31'))]
T['f']=False
for a,b in W: T['f']|=(T.t_in<b)&(T.t_out>a)
print(T.groupby('book').apply(lambda v:pd.Series(dict(n=len(v),hit=int(v.f.sum()),avg=v.cost.mean(),clean=v[~v.f].cost.mean(),gross=v.mid.mean(),gclean=v[~v.f].mid.mean())),include_groups=False).round(3)); print(T[T.f][['book','day','cost']].to_string())
R=pd.read_pickle('lead.pkl')
B=[('s01_transmit','lost 57.7 % of 411; sold on "gap reversed" 216 times at -1.27 %; its idea adds nothing (-0.13 % before costs)','RETIRE','none; the question it was built for is answered','399-trade same-exit test -0.50 % against +0.14 % for its control and -0.50 % for random times'),
('s01_ctl_cash','costs 0.53 % against 0.41 % made before them','KEEP','none proven; a 20-point target instead of 12 is a weak lead only','+0.54 against +0.14 % same tape; 15 % of random draws as good; two-year stand-in loses'),
('s01_ctl_sfut','costs; near copy of s01_ctl_cash (54 % of buys within 3 s)','RETIRE','none','0.14 % before costs, -0.40 after; 20-point target +0.15, gone without best day'),
('s03_recruit','too many trades: 2,870, nothing before costs, about 50 points of cost a day','RETIRE','none of 18 settings makes it pay','before costs -0.01 % (-0.10 to +0.09); after -0.53 %'),
('p02_clock','forecast lead has no skill, and its buying line cannot cover charges even if right','RETIRE','none; p02_top1 tests the same forecast with a line that could pay','stated lead 0.048 or more: real lead -0.03; -0.44 % a trade, 26 of 30 days lost'),
('p02_top1','no skill at the top of the forecast either','KEEP','none; holding 5 to 15 minutes looks better but random times do as well 15 to 20 % of the time','stated lead 0.10 or more: real lead -0.01, pay -0.25 %'),
('p02_ctl_mom','costs; nothing before them','KEEP','none; only as the comparison for p02_top1','-0.01 % before costs, -0.54 after; two-year stand-in -0.96 to -2.06 % after costs'),
('p05_adaptive','sold on jumps in its own correction table (695 sales, books25dec 17); costs','FIX','already installed 24 Dec evening (apex/predict/models.py); no live day yet','0.17 % before costs, -0.34 after; judge from 28 Dec')]
pd.DataFrame(B,columns='book main_cause verdict change evidence'.split()).to_csv('books.csv',index=False)
