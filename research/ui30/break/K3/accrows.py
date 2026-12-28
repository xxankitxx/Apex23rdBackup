# K3: the account rows of 24 December as the engine would publish them, from the paper record (reads only)
import json,sys
sys.path.insert(0,'D:/ApexOptions')
from apex import config
from apex.engine import truefill
j=json.load(open('D:/ApexOptions/data/paper/2026-12-24.json',encoding='utf-8'));out=[]
for name in config.panel_books('2026-12-28'):
    b=j.get(name)
    if not b: out.append(dict(book=name,label=config.PAIR_LABELS.get(name,name),active=False,accounting=None,holding=None,unavailable=None)); continue
    t=b['trades'];net=[x.get('net_rs') or 0 for x in t];L=truefill.legs(t)
    acct=dict(trades=len(t),wins=sum(n>0 for n in net),losses=sum(n<0 for n in net),flat=0,unknown=0,net_rs=sum(net),ref_rs=sum(x.get('pnl_rs') or 0 for x in t),fees_rs=sum(x.get('fees_rs') or 0 for x in t),legs=L,incomplete=0,estimated=bool(L and (L['touch'] or L['ltp'])),unpriced=0,adj_n=0,adj_rs=0,legacy_n=0,open_rs=100000.0,close_rs=b['capital'],day_rs=sum(net),residual_rs=0,reconciled=True)
    out.append(dict(book=name,label=config.PAIR_LABELS.get(name,name),active=True,policy='pair',trades=len(t),funded_net=None,funded_missing=None,funded_qty=None,accounting=None,fills=L,true_fills=True,depth_priced=0,depth_net=None,holding=False,pending=False,basis='net_estimated' if acct['estimated'] else 'net_order_book',estimated=acct['estimated'],open_fill_in=None,acct=acct,capital_change=round(b['capital']-100000,2),gross=round(b['capital']-100000,2)))
json.dump(out,open('D:/ApexOptions/research/ui30/break/K3/run/accrows.json','w'))
for r in out: print(r['book'],'|',r['label'],'|',r.get('trades'),r.get('gross'),(r.get('acct') or {}).get('wins'),(r.get('acct') or {}).get('losses'))
