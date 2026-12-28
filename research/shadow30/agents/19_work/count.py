import pandas as pd,glob
for f in sorted(glob.glob('*_work/rules.csv')):
    d=pd.read_csv(f); g=d.groupby(['idea','setting','book'],dropna=False)
    s=g.agg(n=('day','size'),nd=('day','nunique'),old=('old_day_pct','sum'),new=('new_day_pct','sum'),ch=('changed_trades','sum'))
    s['gain']=(s.new-s.old)/30
    print('==',f,'rows',len(d),'settings',len(s),'nan',int(d.isna().sum().sum()),'not30',int((s.nd!=30).sum()),'dup',int((s.n!=s.nd).sum()),'zero-change',int((s.ch==0).sum()))
    print(s.reset_index().to_string(max_rows=45,float_format='%.1f'))
