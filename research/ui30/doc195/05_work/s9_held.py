# held seconds of 23 and 24 December from the observer's own file: what it had for "sell everything now". Text filter first, one line at a time.
import os,sys; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json,time,collections,csv
W='D:/ApexOptions/research/ui30/doc195/05_work/'; T=time.time(); day=sys.argv[1]; n=collections.Counter(); rows=[]; miss=collections.Counter()
keep='exit_verdict exit_source top_bid top_shown top_units top_gross top_fees top_net sweep_avg sweep_units sweep_levels sweep_gross sweep_fees sweep_net unfilled'.split()
with open(f'D:/ApexOptions/data/evidence/{day}.jsonl',encoding='utf-8') as f:
    for line in f:
        n['lines']+=1
        if '"trade":null' in line or '"heldExit"' not in line: continue
        j=json.loads(line); n['held']+=1; t=j['trade']; h=j.get('heldExit') or {}; v=next((x for x in (j.get('votes') or []) if isinstance(x,dict) and 'exit_verdict' in x),{})
        if not v: miss['no breakdown']+=1
        rows.append(dict(day=day,at=j['at'],received=j.get('received'),key=t[0],t_in=t[1],src=t[3],halted=j.get('halted'),dial=(j.get('dials') or ['','',''])[2],**{'h_'+k:h.get(k) for k in ('units','paperEntry','bidSweep','netRs','quoteAt','depthAt','validUntil')},**{k:v.get(k) for k in keep}))
with open(W+f'held_{day}.csv','w',newline='',encoding='utf-8') as g: w=csv.DictWriter(g,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(day,dict(n),dict(miss),'trades',len({(r['key'],r['t_in']) for r in rows}),round(time.time()-T,1),'s')
