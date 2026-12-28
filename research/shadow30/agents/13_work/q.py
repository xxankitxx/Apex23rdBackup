import pandas as pd,numpy as np
d=pd.read_pickle('fc.pkl'); d=d[d.role=='sample']; d['tag']=d.tag.astype(object).fillna('near'); print(d.groupby('tag').size()); print(d.groupby('tag').edge.describe(percentiles=[.5,.9,.95,.99]).round(3))
x=d[d.tag=='exe']; print(x.groupby('day',observed=True).size().describe())
