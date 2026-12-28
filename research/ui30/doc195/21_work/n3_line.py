"""How often the sale line had a figure, how old, and how far the money moves in the seconds after it (one-second bids)."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import pickle,numpy as np
o=pickle.load(open('sales.pkl','rb'));sell=1.18*.0003563+.0015
allgap=[];rowsout=[]
for d,(T,rows) in o.items():
    z=np.load(f'D:/ApexOptions/research/books25dec/px/{d}.npz');keys=list(z['keys']);base=float(z['base'])
    for t in T:
        c=f"{int(t['strike'])}|{t['rr']}";q=t['qty']
        net=sorted({(r[8],r[9],r[6],r[7]) for r in rows if r[2][0]==t['key'] and abs(r[2][1]-t['t_in'])<1e-3 and r[7] is not None and r[3]==c and r[4]==q})
        at=np.array([min(a,b) for a,b,_,_ in net]);v=np.array([x[3] for x in net])
        sec=np.arange(np.ceil(t['t_in']),np.floor(t['t_out'])+1);i=np.searchsorted(at,sec,'right')-1
        age=np.where(i>=0,sec-at[np.maximum(i,0)],np.inf)
        A=z['a'][keys.index(t['key'])];bid=A[(sec-base).astype(int),1].astype(float);worth=bid*q*(1-sell)-23.6-t['fill_entry']*q-t['buy_fee']
        ok=age<=10;err=np.where(ok,v[np.maximum(i,0)]-worth,np.nan)
        mv={k:np.abs((A[(sec[:-k]-base).astype(int)+k,1]-A[(sec[:-k]-base).astype(int),1])*q) for k in (1,3,5,10) if len(sec)>k}
        rowsout.append((d[5:],t['time_in'],c,q,len(sec),round(100*(age<=3).mean()),round(100*ok.mean()),round(float(np.nanmedian(np.abs(err)))),round(float(np.nanpercentile(np.abs(err),90))),
              *[int(np.percentile(mv[k],80)) for k in (1,3,5,10)],*[int(np.percentile(mv[k],95)) for k in (3,10)]))
        allgap.append((ok.sum(),len(sec),(age<=3).sum(),err[np.isfinite(err)]))
print('day in contract units seconds | %with a figure under 3 s, under 10 s | |line - best bid now| middle, 90th | bid moves in 1,3,5,10 s: 80th | 95th in 3,10 s (rupees, whole position)')
for r in rowsout:print(*r)
a=np.array([x[:3] for x in allgap]).sum(0);print('all: seconds',a[1],'figure under 10 s old',round(100*a[0]/a[1],1),'% under 3 s',round(100*a[2]/a[1],1),'%')
e=np.concatenate([x[3] for x in allgap]);print('line minus worth at the best bid: mean',round(e.mean()),'middle',round(np.median(e)),'10-90',np.percentile(e,[10,90]).round())
