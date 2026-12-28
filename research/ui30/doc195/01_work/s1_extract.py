"""One pass over data/paper/<day>.json. Read only. Writes a small table of every closed trade."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json,sys,csv,gc,glob,time
P="D:/ApexOptions/data/paper/"
F="t_in t_out time_in time_out key qty lots entry exit pnl_rs ret_pct hold_s fees_rs net_rs true_fill fill_entry fill_exit gap stale_exit reason why src exit_plan ep_type capital_after entry_bid entry_ask exit_bid exit_ask".split()
lo,hi=int(sys.argv[1]),int(sys.argv[2])
days=sorted(glob.glob(P+"20??-??-??.json"))
mode="w" if lo==0 else "a"
t0=time.time()
with open("all_trades.csv",mode,newline="",encoding="utf-8") as f, open("books.csv",mode,newline="",encoding="utf-8") as g:
    w=csv.writer(f); wb=csv.writer(g)
    if lo==0: w.writerow(["day","book","row"]+F); wb.writerow("day book n capital pos open_key open_t_in extra_keys".split())
    for p in days[lo:hi]:
        d=p[-15:-5]
        js=json.loads(open(p,"rb").read()); n=0
        for k,b in js.items():
            if not isinstance(b,dict): wb.writerow([d,k,"notdict",str(b)[:100],"","","",""]); continue
            tr=b.get("trades") or []
            pos=b.get("pos")
            wb.writerow([d,k,len(tr),b.get("capital"),int(bool(pos)),(pos or {}).get("key") if isinstance(pos,dict) else "",(pos or {}).get("t_in") if isinstance(pos,dict) else "", " ".join(sorted(x for x in b if x not in ("trades","fired")))[:300]])
            for i,t in enumerate(tr,1):
                n+=1
                w.writerow([d,k,i]+[(str(t.get(x))[:160] if x in("why","reason") else t.get(x)) for x in F])
        print(d,len(js),n,round(time.time()-t0,1),flush=True)
        del js; gc.collect()
        if time.time()-t0>50: print("STOP after",d,"index",days.index(p)); break
