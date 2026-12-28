"""Step 9: the real closed rows of 23 and 24 Dec for the page test (public fields only), and the check that a closed row carries
the same purchase time as the held position the page saw. Reads only."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json
R='D:/ApexOptions/'; H=R+'research/ui30/doc195/04_work/'
F=("time_in time_out t_in trigger_t key adjustment rr strike lots entry exit pnl_pts pnl_rs reason capital_after qty hold_s ret_pct src "
   "lock_armed true_fill fill_entry fill_exit fill_in fill_out buy_fee fees_rs net_rs unpriced best_prem").split()
out={}
for day in ('2026-12-23','2026-12-24'):
    b=json.loads(open(R+f'data/paper/{day}.json','rb').read())
    for book in ('conductor','conductor_pf'):
        ts=(b.get(book) or {}).get('trades') or []
        if ts: out[day+' '+book]=[{k:t.get(k) for k in F} for t in ts]
        for t in ts: print(day,book,t['time_in'],'t_in',t.get('t_in'),'best_prem',t.get('best_prem'),'peak_pts',t.get('peak_pts'),'fees',t.get('fees_rs'),'buy',t.get('buy_fee'),'net',t.get('net_rs'))
    del b
json.dump(out,open(H+'fixture.json','w'),indent=0)
want={round(t['t_in'],3) for t in out['2026-12-24 conductor']}; got=set()
for line in open(R+'data/evidence/2026-12-24.jsonl','rb'):
    if b'"trade":[' not in line: continue
    i=line.index(b'"trade":[')+8; tr=json.loads(line[i:line.index(b']',i)+1])
    got.add((tr[0],round(tr[1],3),tr[3]))
print('purchase times in the closed rows',sorted(want)); print('purchase times the page had while held',sorted(got,key=lambda x:x[1]))
