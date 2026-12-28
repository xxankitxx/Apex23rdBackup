# the two live books and the account straight from the engine's own day files, not from the reviewer's table
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import glob,json,re,time
import pandas as pd
R='D:/ApexOptions/'; W=R+'research/ui30/doc195/05_work/'; T=time.time()
led=pd.read_pickle(W+'ledger.pkl')
acc=led[led.acct].groupby('session').book.first().to_dict()
dec=json.JSONDecoder(); out=[]
for p in sorted(glob.glob(R+'data/paper/20??-??-??.json')):
    day=os.path.basename(p)[:10]; s=open(p,encoding='utf-8').read()
    for b in ['apex_edge','spot_orb45']+([acc[day]] if day in acc and acc[day] not in ('apex_edge','spot_orb45') else []):
        hits=[m for m in re.finditer(r'"%s"\s*:\s*\{'%re.escape(b),s)]
        got=None
        for m in hits:
            o,_=dec.raw_decode(s,m.end()-1)
            if isinstance(o,dict) and 'trades' in o: got=o; break
        if got is None: continue
        for i,t in enumerate(got['trades'],1):
            out.append(dict(session=day,book=b,row=i,acct=acc.get(day)==b,**{k:t.get(k) for k in 'src key expiry strike rr qty lots time_in time_out t_in t_out trigger_t trigger_ltp entry exit entry_bid entry_ask exit_bid exit_ask true_fill fill_entry fill_exit fill_in fill_out buy_fee fees_rs net_rs pnl_rs hold_s gap reason trigger_bid trigger_ask adjustment'.split()}))
    del s
o=pd.DataFrame(out); o.to_pickle(W+'pairjson.pkl.gz')
print(len(o),round(time.time()-T,1),'s'); print(o.groupby('book').size().to_dict(),'account',o.acct.sum())
# same as the reviewer's table?
m=o.merge(led,on=['session','book','row'],suffixes=('','_l'))
print('joined',len(m)); 
for k in ('t_in','entry','exit','qty','net_rs','pnl_rs','entry_ask','exit_bid'):
    a=pd.to_numeric(m[k],errors='coerce'); b=pd.to_numeric(m[k+'_l'],errors='coerce'); print(k,'different',int(((a-b).abs()>1e-3).sum()+(a.isna()!=b.isna()).sum()))
