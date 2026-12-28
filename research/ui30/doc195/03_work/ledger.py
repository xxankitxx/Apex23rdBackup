"""Agent 03: my own extract of the dated paper ledgers, book by book (never a whole file parsed at once). Read only."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json,glob,csv,sys,re,time
R='D:/ApexOptions/data/paper/'; H=os.path.dirname(os.path.abspath(__file__))+'/'
D=json.JSONDecoder()
def books(path):
    """yield (name, value) for each top-level key, decoding one value at a time"""
    s=open(path,encoding='utf-8').read(); i=s.index('{')+1; n=len(s)
    ws=re.compile(r'[\s,]*')
    while True:
        i=ws.match(s,i).end()
        if i>=n or s[i]=='}': return
        k,i=D.raw_decode(s,i); i=ws.match(s,i).end()
        assert s[i]==':'; i=ws.match(s,i+1).end()
        v,i=D.raw_decode(s,i); yield k,v
F='day book row key rr strike expiry qty lots t_in t_out time_in time_out hold_s entry exit true_fill fill_entry fill_exit fill_in fill_out fees_rs net_rs pnl_rs ret_pct entry_bid entry_ask exit_bid exit_ask trigger_ltp gap stale_exit src reason ep_type peak_pts best_prem capital_after unpriced fill_in_age'.split()
if __name__=='__main__':
    t0=time.time(); want=sys.argv[1:]
    out=open(H+'ledger_all.csv','w',newline='',encoding='utf-8'); w=csv.writer(out); w.writerow(F); N=0
    for p in sorted(glob.glob(R+'20??-??-??.json')):
        day=os.path.basename(p)[:10]; c=0; nb=0
        for k,b in books(p):
            if not isinstance(b,dict): continue
            nb+=1
            for j,t in enumerate(b.get('trades') or [],1):
                w.writerow([day,k,j]+[t.get(x) for x in F[3:]]); c+=1
        N+=c; print(day,nb,c,f'{time.time()-t0:.0f}s',flush=True)
    out.close(); print('rows',N)
