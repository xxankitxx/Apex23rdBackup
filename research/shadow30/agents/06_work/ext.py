import json,glob,pandas as pd,sys
sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B
out=[]
for day in B.days():
    d=json.load(open(f'D:/ApexOptions/data/paper/{day}.json',encoding='utf8'))
    for b,v in d.items():
        if not (b.startswith('t28_') or b in('random_entry','apex_edge')) or not isinstance(v,dict): continue
        for t in v.get('trades') or []:
            pb=t.get('pb') or {}
            out.append(dict(day=day,book=b,t_in=t['t_in'],spot_in=t.get('spot_in'),trig_t=t.get('trigger_t'),origin=pb.get('origin'),ext_px=pb.get('ext_px'),rng=pb.get('rng'),f=pb.get('f'),lv=json.dumps(t.get('lv_ahead') or []),why_full=t.get('why')))
    del d
x=pd.DataFrame(out); x.to_pickle('meta.pkl'); print(len(x),x.origin.notna().sum(),(x.lv!='[]').sum())
