"""Agent 25: the account's purchases and sales booked from the order book on 23 and 24 December, against the best offer / bid saved for the seconds after. Archive, last value of each second."""
import hdr, sys, math, numpy as np, pandas as pd
sys.stdout.reconfigure(encoding='utf-8'); C=pd.read_pickle('cols.pkl.gz'); C['session']=C.session.astype(str); C['key']=C.key.astype(str); C['book']=C.book.astype(str)
X=C[(C.book=='conductor')&(C.true_fill.astype(str)=='True')].sort_values('t_in'); B=[];S=[]; H=[-1,0,1,2,3,4]
for d,G in X.groupby('session'):
    f=np.load(f"D:/ApexOptions/research/books25dec/px/{d}.npz",allow_pickle=False); K={k:i for i,k in enumerate(map(str,f["keys"]))}; A=f["a"]; b0=int(f["base"])
    for r in G.itertuples():
        k=K[r.key]; i=int(math.floor(r.t_in-b0)); j=int(math.floor(r.t_out-b0)); q=float(r.qty); a=A[k,[i+h for h in H],3].astype(float); b=A[k,[j+h for h in H],1].astype(float); fe=float(r.fill_entry); fx=float(r.fill_exit)
        B.append(q*(a-fe)); S.append(q*(fx-b)); print(d,r.key[-8:],'units',int(q),'| paid',round(fe,2),'offer -1..+4 s',np.round(a,2).tolist(),'| sold',round(fx,2),'bid -1..+4 s',np.round(b,2).tolist(),flush=True)
B=np.array(B); S=np.array(S); print('trades',len(B),'net booked',round(float(X.net_rs.sum()),2)); print('purchases: rupees below the offer at -1..+4 s',np.round(np.nansum(B,0)).tolist(),'| cheaper than it in',(B>.5).sum(0).tolist()); print('sales: rupees above the bid at -1..+4 s',np.round(np.nansum(S,0)).tolist(),'| dearer in',(S>.5).sum(0).tolist())
