"""rows.csv: every closed trade, own record + saved quotes + tape quotes (same second, +2 s) + sizes. Read only on data/."""
import sys,json,glob,os,csv,math; sys.path.insert(0,'D:/ApexOptions/research/books25dec')
import numpy as np,bench as B
out=[];have=set(B.days())
for p in sorted(glob.glob('D:/ApexOptions/data/paper/2026-??-??.json')):
    d=os.path.basename(p)[:10]; J=json.load(open(p,encoding='utf-8')); D=B.Day(d) if d in have else None
    for k,v in J.items():
        for n,t in enumerate(v.get('trades') or []):
            if t.get('adjustment') or not t.get('entry') or t.get('exit') is None or not t.get('t_out') or d=='2026-10-19': continue
            r=dict(day=d,book=k,n=n,key=t['key'],rr=t['rr'],strike=t['strike'],expiry=t['expiry'],t_in=t['t_in'],t_out=t['t_out'],time_in=t['time_in'],time_out=t['time_out'],
              entry=t['entry'],exit=t['exit'],ret=t.get('ret_pct'),qty=t['qty'],lots=t['lots'],pnl=t['pnl_rs'],cap=t.get('capital_after'),reason=str(t.get('reason'))[:40],
              eb=t.get('entry_bid'),ea=t.get('entry_ask'),xb=t.get('exit_bid'),xa=t.get('exit_ask'),stale=bool(t.get('stale_exit')),xage=t.get('exit_quote_age'),
              db=t.get('depth_buy'),ds=t.get('depth_sell'),tf=bool(t.get('true_fill')),fe=t.get('fill_entry'),fx=t.get('fill_exit'),fi=t.get('fill_in'),fo=t.get('fill_out'),fees=t.get('fees_rs'),net=t.get('net_rs'))
            if D is not None and t['key'] in D.ix:
                i=D.ix[t['key']]
                a,b=D.sec(t['t_in']),D.sec(t['t_out'])
                if 0<=a and b+2<B.N:
                    r.update(ta=D.ask[i,a],tbi=D.bid[i,a],taq=D.askq[i,a],tb=D.bid[i,b],tbq=D.bidq[i,b],ta2=D.ask[i,a+2],tb2=D.bid[i,b+2],age_i=D.age[i,a],age_o=D.age[i,b])
            out.append(r)
    del D
f=list(dict.fromkeys(c for r in out for c in r))
w=csv.DictWriter(open('rows.csv','w',newline='',encoding='utf-8'),f); w.writeheader(); w.writerows(out); print(len(out))
