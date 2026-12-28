import sys; sys.path[:0]=['D:/ApexOptions/research/loss30','D:/ApexOptions/research/shadow30/agents/16_work','D:/ApexOptions/research/loss30/agents/25_work']
import warnings; warnings.filterwarnings('ignore')
import tools as L, numpy as np, pandas as pd, functools
B=L.B; W='D:/ApexOptions/research/loss30/agents/25_work/'; END=(15*60+15-540)*60; OPEN=900
hm=lambda i:f"{9+int(i)//3600:02d}:{int(i)%3600//60:02d}:{int(i)%60:02d}"
@functools.lru_cache(2)
def D_(d):
    D=B.day(d); z=pd.Series(D.spot).where(lambda v:v>0); z.iloc[:OPEN]=np.nan; D.s=z.ffill().bfill().values
    D.b=pd.DataFrame(np.where(D.bid>0,D.bid,np.nan)).ffill(axis=1).values; D.a=np.where((D.ask>0)&(D.bid>0)&(D.age<=5),D.ask,np.nan)
    o=[(k.split('|'),n) for n,k in enumerate(D.keys) if '|OPT|' in k]; e=min(x[2] for x,_ in o); D.exp=e; D.dte=(pd.Timestamp(e)-pd.Timestamp(d)).days
    D.C={1:[(float(x[3]),n) for x,n in o if x[2]==e and x[4]=='CE'],-1:[(float(x[3]),n) for x,n in o if x[2]==e and x[4]=='PE']}
    return D
def pick(D,i,sg,lo=20):
    """contract on the tape nearest to the money, from 26 points out to 160 in, ask 20 or more"""
    s=D.s[i]; b=None
    for K,n in D.C[sg]:
        itm=sg*(s-K)
        if -26<=itm<=160 and D.a[n,i]>=lo and (b is None or abs(itm)<b[0]): b=(abs(itm),n)
    return None if b is None else b[1]
