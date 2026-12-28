import sys,os,json; os.environ['APEX_PORT']='9760'; sys.path.insert(0,'D:/ApexOptions'); os.chdir('D:/ApexOptions/research/books25dec/agents/06_work')
from apex import config as C
import pandas as pd
d=pd.read_pickle('rows.pkl'); bs=sorted({b for x in d.books for b in x}); F={}
for b in bs:
    p=C.VARIANTS.get(b.split('#')[0]) or {}
    m=p.get('entry_mode'); g=p.get('gen')
    F[b]=('council' if p.get('council') else 'forecast' if g in C.PRED_BOOKS else f'gen{g}' if g else 'momentum' if p.get('momentum') else 'spike' if p.get('spike') else 'random' if 'random' in b else m if m else 'breakout' if p.get('spot_dc') else 'unknown' if not p else 'older')
json.dump(F,open('fam.json','w')); import collections; x=collections.defaultdict(list); [x[v].append(k) for k,v in F.items()]
for k,v in x.items(): print(k,len(v),v[:8])
print([b for b in bs if (C.VARIANTS.get(b) or {}).get('delta_target') or (C.VARIANTS.get(b) or {}).get('cheap_strike')])
