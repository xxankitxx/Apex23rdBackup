# One pass over data/evidence/<day>.jsonl -> small table: the six rows, the reading, the support/resistance record.
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json,sys,pickle,time
day=sys.argv[1]; t0=time.time()
F='fut sigma15 sup_level sup_held sup_failed sup_stalled sup_strength sup_depth sup_last sup_dist res_level res_held res_failed res_stalled res_strength res_depth res_last res_dist room_pts room_level room_status room_tested_pts candidates gaps watch_s balance balance_30s balance_5m premiums_tested tests covered value speed sup_source res_source'.split()
rows=[]; bad=0
with open(f'D:/ApexOptions/data/evidence/{day}.jsonl',encoding='utf8') as f:
    for l in f:
        try: r=json.loads(l)
        except Exception: bad+=1; continue
        v=(r.get('votes') or [None]*6)[4]
        d=r['detail']
        rows.append((r['at'],r.get('worker'),r['sequence'],r['trade'][0] if r['trade'] else None,r['trade'][1] if r['trade'] else None,
            r['contract'][0],r['contract'][1],bool(r['halted']),
            [(x[1],x[2],x[3]) for x in d],r['reading'],
            None if v is None else {k:v[k] for k in F if k in v},None if v is None else v.get('scope'),r.get('build')))
pickle.dump(rows,open(f'sr_{day}.pkl','wb'),protocol=4)
print(day,len(rows),'bad',bad,'votes',sum(x[10] is not None for x in rows),round(time.time()-t0,1),'s')
print(rows[len(rows)//2])
