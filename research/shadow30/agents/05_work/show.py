import pandas as pd,sys
x=pd.read_csv(sys.argv[1]); x['l30']=x.day>='2026-11-12'; x['added']=x.side.isin(['opp','late'])
print(x.groupby(['idea','setting','added','l30'],dropna=False).cost.agg(n='size',avg='mean',sum='sum',lost=lambda v:(v<=0).sum()).round(2).unstack('l30').to_string())
