import pandas as pd; r=pd.read_csv('rules.csv'); print(r.groupby('idea')[['setting','book']].nunique(),len(r),r.groupby(['idea','setting','book']).size().unique()); b=pd.read_csv('../../books.csv'); 
o=r[r.idea=='6 TREND'].drop_duplicates(['book','day']).groupby('book').old_day_pct.mean(); print(o)
