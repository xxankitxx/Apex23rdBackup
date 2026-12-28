"""My own extraction: every closed trade with its option levels at the purchase (sr_in), from the ORIGINAL ledgers.
One day at a time, one small packed file a day in my own folder. Usage: levels.py <seconds budget>"""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import csv,gc,glob,gzip,io,json,sys,time
H='D:/ApexOptions/research/ui30/doc195/15_work/lev/'; os.makedirs(H,exist_ok=True); t0=time.time(); left=0
for f in sorted(glob.glob('D:/ApexOptions/data/paper/2026-??-??.json')):
    day=os.path.basename(f)[:-5]; out=H+day+'.csv.gz'
    if os.path.exists(out): continue
    if time.time()-t0>float(sys.argv[1]): left+=1; continue
    js=json.load(open(f,encoding='utf-8')); n=0; s=io.StringIO(newline=''); w=csv.writer(s); w.writerow('day book row key t_in px has_sr sup res'.split())
    for book,b in js.items():
        if not isinstance(b,dict): continue
        for i,t in enumerate(b.get('trades') or []):
            sr=t.get('sr_in') or {}
            if not sr: continue
            n+=1; w.writerow([day,book,i,t.get('key'),t.get('t_in'),sr.get('px'),1,';'.join(f'{a}|{l}' for a,l in (sr.get('sup') or [])),';'.join(f'{a}|{l}' for a,l in (sr.get('res') or []))])
    with gzip.open(out+'.tmp','wt',encoding='utf-8',newline='') as h: h.write(s.getvalue())
    os.replace(out+'.tmp',out); print(day,n,f'{time.time()-t0:.0f}s',end=' | ',flush=True); del js; gc.collect()
print('\nleft',left)
