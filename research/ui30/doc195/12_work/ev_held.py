# every row written while a trade was held: was the held contract inside the group of eight (field sel_outside of the AVWAP row, same eight strikes)?
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json,sys,csv,time
dd=sys.argv[1]; t0=time.time(); n=0
w=csv.writer(open(f'ev_held_{dd}.csv','w',newline=''))
w.writerow('at,key,t_in,src,halted,guard,out,fresh_avwap,scope,fut,tested,tests,covered,value,q,v,pts,sup,res,sup_k,res_k,sigma,reason,avwap_pts,score,cover_all'.split(','))
with open(f'D:/ApexOptions/data/evidence/2026-12-{dd}.jsonl','rb') as f:
    for l in f:
        if b'"trade":[' not in l: continue
        r=json.loads(l); n+=1
        v=r.get('votes') or [{}]*6; a,s=v[0] or {},v[4] or {}; d=r['detail'][4]; e=r['detail'][0]
        w.writerow([round(r['at'],3),r['trade'][0],r['trade'][1],r['trade'][3],int(bool(r.get('halted'))),(r.get('guard') or '')[:40],a.get('sel_outside'),a.get('fresh'),s.get('scope'),s.get('fut'),
            s.get('premiums_tested'),s.get('tests'),s.get('covered'),s.get('value'),d[1],d[2],d[3],s.get('sup_strength'),s.get('res_strength'),s.get('sup_level'),s.get('res_level'),s.get('sigma15'),(d[4] or '')[:60],e[3],r['reading'][2],r['reading'][1]])
print(dd,n,round(time.time()-t0,1),'s')
