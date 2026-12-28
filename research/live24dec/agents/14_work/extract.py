"""One pass over data/paper/<day>.json -> compact rows (no big fields). Read-only on data."""
import json,glob,os,pickle,time
os.chdir('D:/ApexOptions')
K=['t_in','t_out','time_in','time_out','strike','rr','expiry','entry','exit','ret_pct','pnl_rs','net_rs','lots','why','reason','side','stale_exit','entry_bid','entry_ask','exit_bid','exit_ask','exit_quote_age','lot','qty']
O='research/live24dec/agents/14_work/rows%d.pkl'
last={};rows=[];t0=time.time()
import sys
P=int(sys.argv[1]);FS=[f for f in sorted(glob.glob('data/paper/2026-??-??.json'))][(0,30)[P]:(30,99)[P]]
for i,f in enumerate(FS):
    day=f.replace('\\','/').split('/')[-1][:10]
    with open(f,'rb') as h: d=json.loads(h.read())
    n=0
    for b,v in d.items():
        if not isinstance(v,dict): continue
        for t in v.get('trades',[]) or []:
            r={k:t[k] for k in K if k in t}
            if 'why' in r: r['why']=str(r['why'])[:60]
            if 'reason' in r: r['reason']=str(r['reason'])[:40]
            r['day']=day;r['book']=b;rows.append(r);n+=1
            last=t
    if i in(5,17): print({k:str(v)[:50] for k,v in last.items()})
    print(day,len(d),n,round(time.time()-t0),flush=True)
    del d
pickle.dump(rows,open(O%P,'wb'))
