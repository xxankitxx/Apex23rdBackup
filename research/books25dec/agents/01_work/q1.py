import json,glob,os,numpy as np,pandas as pd
R=[]
for p in sorted(glob.glob('D:/ApexOptions/data/paper/2026-??-??.json')):
    J=json.load(open(p,encoding='utf-8'))
    for k in J:
        if k in('apex_edge','edge_bracket_only','spot_pb45','edge_clock','random_entry') or k.startswith('t28_'):
            for t in (J[k].get('trades') or [] if isinstance(J[k],dict) else []):
                R.append(dict(day=os.path.basename(p)[:10],book=k,t_in=t.get('t_in'),t_out=t.get('t_out'),rr=t.get('rr'),strike=t.get('strike'),entry=t.get('entry'),trig=t.get('trigger_ltp'),trig_t=t.get('trigger_t'),delay=t.get('fill_delay_s'),slip=t.get('fill_slip'),ep=t.get('ep_type'),late=t.get('late_entry'),bid=t.get('entry_bid'),ask=t.get('entry_ask'),ret=t.get('ret_pct'),reason=t.get('reason')))
d=pd.DataFrame(R); d.to_csv('D:/ApexOptions/research/books25dec/agents/01_work/journal.csv',index=False)
d['sl']=(d.entry/d.trig-1)*100; d['oa']=(d.entry/d.ask-1)*100
d['g']=d.book.where(~d.book.str.startswith('t28'),'t28')
f=d.drop_duplicates(['g','day','rr','strike','t_in'])
for g,x in f.groupby('g'):
    print(g,len(x),x.day.nunique(),x.ep.value_counts().to_dict()); print('  delay med/95/max',x.delay.quantile([.5,.95,1]).round(2).tolist(),'slip% mean/med/5/95',x.sl.mean().round(3),x.sl.quantile([.5,.05,.95]).round(2).tolist(),'dearer',(x.sl>0).mean().round(2),'cheaper',(x.sl<0).mean().round(2),'| fill vs ask mean/med/5/95',x.oa.mean().round(3),x.oa.quantile([.5,.05,.95]).round(2).tolist(),'late',x.late.notna().sum())
