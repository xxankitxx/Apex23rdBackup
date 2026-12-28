import csv,json,re,sys
R='D:/ApexOptions/'
W=list(csv.DictReader(open(R+'docs/194_OBSERVER_WINDOWS_25DEC.csv',encoding='utf-8-sig')))
def w(d,t): return [(float(r['observed_s']),float(r['observer_net_rs'])) for r in W if r['session']==d and r['open_ist']==t]
x=w('2026-12-24','11:45:59');print('11:45 max in 60s',max(v for s,v in x if s<=60))
x=w('2026-12-24','09:28:57');print('09:28 first positive',next(a for a in x if a[1]>0))
for d,b in (('2026-12-23',None),('2026-12-24',None)):
    J=json.load(open(R+f'data/paper/{d}.json',encoding='utf8'));bk=(J.get('books') or J)
    c=bk['conductor'];T=c.get('closed') or c.get('trades')
    for t in T:
        print(d,t['time_in'],t['strike'],t['rr'],t['qty'],t['src'],'paid',t['fill_entry'],'sold',t['fill_exit'],t['fill_in'],t['fill_out'],'|',str(t.get('fill_in_why'))[:70],'|',str(t.get('fill_out_why'))[:90],'| trig',t.get('trigger_ltp'),'b/a',t.get('entry_bid'),t.get('entry_ask'),'fut',t['fut_in'],t['fut_out'],'spot',t.get('spot_in'),'delta',t.get('delta_in'),'iv',t.get('iv_in'),t.get('iv_out'),'peak',t.get('peak_pts'),'entry',t['entry'],t['reason'][:90],'|',str(t.get('why'))[:160])
seen={}
for d in ('2026-12-23','2026-12-24'):
    for l in open(R+f'data/evidence/{d}.jsonl',encoding='utf8'):
        if '"stages": [' not in l and '"stages":[' not in l: continue
        r=json.loads(l)
        for id_,st in r.get('stages') or []:
            seen[d,str(id_)[:90]]={k:((v or {}).get('call') if isinstance(v,dict) else None) for k,v in st.items() if k in('fill','first','decision','close')}
for k,v in seen.items(): print(k,{a:(b and (b['v'],b['b'],b['total'],b['n'],b['of'])) for a,b in v.items()})
