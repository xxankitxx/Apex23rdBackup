import pandas as pd
x=pd.read_pickle('12_work/data/new.pkl'); print(type(x),getattr(x,'shape',''))
if hasattr(x,'columns'):
    print(x.head(4).to_string()); 
    for c in x.columns:
        if x[c].nunique()<60: print(c,x[c].unique())
o=pd.read_pickle('13_work/out.pkl'); print(o.groupby(['idea','setting']).book.unique())
f=pd.read_pickle('16_work/F30.pkl'); print(f.fam.unique()); r=pd.read_pickle('16_work/R30.pkl'); print(r.shape,r.columns.tolist())
