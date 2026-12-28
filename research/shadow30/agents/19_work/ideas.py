import pandas as pd,glob
R=[]
for f in sorted(glob.glob('*_work/rules.csv')):
    d=pd.read_csv(f); d['ag']=f[:2]; R.append(d)
d=pd.concat(R); d.to_pickle('19_work/all.pkl')
print(d.day.nunique(),d.day.min(),d.day.max(), d.groupby('ag').day.nunique().to_dict())
for a in ['10','11','12','13','14','15','16']:
    x=d[d.ag==a]; print('##',a)
    for (i,s),g in x.groupby(['idea','setting']):
        b=g.book.unique(); print(f'{i} | {s} | {len(b)} books: {" ".join(map(str,b[:9]))} | ch {int(g.changed_trades.sum())}')
