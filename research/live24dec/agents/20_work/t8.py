"""Report 11: the 0.5 % rule. A fresh break happens AT the edge of the opening range, so the engine's reading at the signal is (nearly) the edge's own distance from the open. Count from index minute bars only, no rebuilt seconds.
At 10:00 exactly the index may already be outside: then the 10:00 bar's open is used. Also: the live 9-of-29 table by stop era."""
import csv,sqlite3,numpy as np
R='D:/ApexOptions/research/';con=sqlite3.connect("file:D:/ClaudeCodeImproved/mythos/data/history/history.db?mode=ro&immutable=1",uri=True)
A=[r for r in csv.DictReader(open(R+'live23dec/M/trades_hist2.csv')) if r['book']=='spot_orb45' and r['mode']=='path'];o=[]
for r in A:
    sp={int(t[11:13])*60+int(t[14:16])-555:v for t,*v in con.execute("select ts,o,h,l,c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts between ? and ?",(r['day']+' 09:15',r['day']+' 15:30'))}
    if 0 not in sp:continue
    s=1 if r['side']=='CE' else -1;op=sp[0][0];q=[sp[k] for k in range(45) if k in sp];e=(max(x[1] for x in q) if s>0 else min(x[2] for x in q))
    m=int(r['time_in'][:2])*60+int(r['time_in'][3:5])-555;px=e
    if m<=45 and 45 in sp and (sp[45][0]-e)*s>0:px=sp[45][0]
    o.append((s*100*(px/op-1),float(r['net_ret']),s*100*(e/op-1)))
a=np.array(o);print(len(A),'trades, usable',len(a))
for nm,c in(('index at the signal',0),('opening-range edge alone, known at 10:00',2)):
    for x in(.4,.5,.6):
        f=a[:,c]>=x;print(nm,x,'refused',f.sum(),'lost',(a[f,1]<=0).sum(),'mean %+.2f'%a[f,1].mean(),'| kept',(~f).sum(),'lost',(a[~f,1]<=0).sum(),'mean %+.2f'%a[~f,1].mean())
