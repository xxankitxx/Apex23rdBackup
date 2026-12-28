import pandas as pd, sys
if len(sys.argv)>1 and sys.argv[1]=='go': pass
x=pd.read_parquet('D:/ApexOptions/research/tapes3dec/out/avwap_realbars.parquet'); print(x.shape); print(x.iloc[:3].T.to_string())
for c in x.columns:
    if x[c].dtype==object and x[c].nunique()<15: print(c,x[c].value_counts().to_dict())
