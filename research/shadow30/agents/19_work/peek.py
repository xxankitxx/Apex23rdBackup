import pandas as pd,sys
for f in ['12_work/data','13_work/out.pkl','13_work/sum.pkl','13_work/exe.pkl','16_work/X30.pkl','16_work/F30.pkl','16_work/A2_3.pkl','10_work/raw.pkl','15_work/R.pkl','03_work/res.pkl','03_work/rules.pkl','08_work/rows0.pkl']:
    try:
        o=pd.read_pickle(f)
        print('##',f,type(o).__name__, getattr(o,'shape',len(o)))
        if hasattr(o,'columns'): print(o.head(3).to_string()[:900])
        elif isinstance(o,dict):
            k=list(o)[:4]; print(k, str(o[k[0]])[:500])
        else: print(str(o[:1])[:500])
    except Exception as e: print('##',f,repr(e)[:200])
