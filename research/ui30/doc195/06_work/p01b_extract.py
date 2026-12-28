"""My own compact extract of every closed trade from data/paper/<day>.json (not from docs/194 or 195)."""
import hdr
import glob,sys,pickle,gzip,os,time,orjson
R='D:/ApexOptions/data/paper/'
F='key rr strike expiry t_in t_out hold_s time_in time_out qty entry exit entry_bid entry_ask exit_bid exit_ask gap reason pnl_rs net_rs fees_rs true_fill fill_entry fill_exit fill_in fill_out trigger_ltp trigger_px src source_instance ep_type capital_after best_prem peak_bid dte_in fill_slip fill_delay_s'.split()
files=sorted(glob.glob(R+'20??-??-??.json')); part=int(sys.argv[1]); a=24+6*(part-1)
rows=[];openpos=[];meta=[];t0=time.time();c0=time.process_time()
for p in files[a:a+6]:
    d=os.path.basename(p)[:10]
    with open(p,'rb') as fh: raw=fh.read()
    j=orjson.loads(raw); del raw
    for b,v in j.items():
        if not isinstance(v,dict): meta.append((d,b,type(v).__name__)); continue
        tr=v.get('trades')
        if tr is None: meta.append((d,b,'no trades field')); continue
        for i,t in enumerate(tr,1):
            sr=t.get('sr_in') or {}
            s=(sr.get('sup') or [[None,None]])[0][:2]; r=(sr.get('res') or [[None,None]])[0][:2]
            rows.append((d,b,i)+tuple(t.get(k) for k in F)+(s[0],s[1],r[0],r[1],bool(sr),None))
        if v.get('pos'): openpos.append((d,b,v['pos'].get('key'),v['pos'].get('time_in'),v['pos'].get('entry')))
    del j
cols=['day','book','row']+F+['sup_name','sup_px','res_name','res_px','has_sr','_']
pickle.dump((cols,rows,openpos,meta),gzip.open(f'extract_{part}.pkl.gz','wb',compresslevel=3))
print(part,[os.path.basename(p)[:10] for p in files[a:a+6]],'rows',len(rows),'books',len({r[1] for r in rows}),'open',len(openpos),'meta',meta[:5],f'cpu {time.process_time()-c0:.0f}s wall {time.time()-t0:.0f}s')
