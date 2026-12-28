# One pass over one day's evidence file, line by line: keep only what this part needs.
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json,sys,gzip,time
day=sys.argv[1]; t0=time.time(); n=bad=0
KEEP=('fut','room_status','room_level','candidates','gaps','watch_s','sup_level','res_level','balance','balance_30s','balance_5m','sup_strength','res_strength','sup_depth','res_depth','sup_found','res_found','sup_source','res_source','sup_held','res_held','sup_failed','res_failed','speed','premiums_tested','room_pts','sigma15')
with open(f'D:/ApexOptions/data/evidence/{day}.jsonl','rb') as f, gzip.open(f'ev_{day[-2:]}.jsonl.gz','wt',compresslevel=5) as g:
    for no,l in enumerate(f):
        try:r=json.loads(l)
        except Exception as e: bad+=1; print('bad line',no,len(l),str(e)[:80]); continue
        n+=1
        v=(r.get('votes') or [None]*6)
        s=v[4]
        d=r['detail'][4]
        g.write(json.dumps([no,r['at'],r['received'],r['sequence'],r['worker'],r.get('gatewayBuild'),r.get('recovery'),r.get('stream'),
            r.get('halted'),r.get('guard'),r.get('trade'),r.get('contract'),d,
            None if not r.get('votes') else {k:s[k] for k in KEEP if s and k in s}, r.get('gaps'),r.get('ageRejected'),r.get('reordered'),r.get('seqResets'),r.get('skipped'),r.get('levels'),r.get('w0')],separators=(',',':'))+'\n')
print(day,'rows',n,'bad',bad,round(time.time()-t0,1),'s')
