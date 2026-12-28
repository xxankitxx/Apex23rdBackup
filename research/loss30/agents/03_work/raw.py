import json,sys,glob,numpy as np,pandas as pd,re
rows=[];a,b=int(sys.argv[1]),int(sys.argv[2])
import os; fs=sorted(f for f in glob.glob('D:/ApexOptions/data/paper/2026-*.json') if re.fullmatch(r'\d{4}-\d\d-\d\d\.json',os.path.basename(f)))
print(len(fs)); num=(int,float,bool)
for f in fs[a:b]:
    R=json.load(open(f,encoding='utf8')); seen=set()
    for bk in R:
        if not bk.startswith('spot_dc12'): continue
        for t in R[bk].get('trades') or []:
            k=(t.get('key'),t.get('t_in'))
            if k in seen: continue
            seen.add(k); w=t.get('weather_trig') or {}
            d={'day':os.path.basename(f)[:10],'key':t.get('key'),'t_in':t.get('t_in'),'trig_str':t.get('trig_str'),'gap':t.get('gap')}
            for s,o in (('w_',w),('e_',t.get('edge_trig') or {}),('s_',t.get('signal_trig') or {})):
                d.update({s+x:(float(v) if isinstance(v,num) else None if v is None else str(v)) for x,v in o.items() if not isinstance(v,(dict,list))})
            for x,v in (t.get('advisors') or {}).items(): d['a_'+x]=float(bool(v.get('veto')))
            c=t.get('conviction') or {}; d['c_score']=c.get('score'); d['c_p20']=c.get('p_20'); rows.append(d)
    del R
pd.DataFrame(rows).to_pickle(f'raw_{a}.pkl'); print(len(rows))
