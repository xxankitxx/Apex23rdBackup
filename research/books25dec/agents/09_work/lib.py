import json,glob,numpy as np
END=21600; H='D:/ApexOptions/research/books25dec/agents/09_work/'
def two():
    """rows: P from 300 s before the buy, S whole-day Nifty; same.fields as build.py"""
    out=[]
    for f in sorted(glob.glob(H+'m_*.json')):
        z=np.load(f.replace('m_','p_').replace('.json','.npz')); day={}
        for r in json.load(open(f)):
            if r['day'] not in day: day[r['day']]=z['s'+r['day']]
            r['S']=day[r['day']]; r['P']=z[f"p{r['off']}"]; r['e']=float(r['P'][300]); out.append(r)
    return out
def first(c): return int(np.argmax(c)) if c.any() else None
