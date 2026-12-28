import sys,sqlite3,numpy as np,pandas as pd
con=sqlite3.connect("file:D:/ClaudeCodeImproved/mythos/data/history/history.db?mode=ro&immutable=1",uri=True); EXP=dict(con.execute("select day,expiry from expiries")); NB=375; a,b=int(sys.argv[1]),int(sys.argv[2])
days=sorted(d for d in EXP if '2024-11-14'<=d<'2026-10-17')[a:b]; P=[]
def arr(rows):
    x=np.full((NB,4),np.nan)
    for ts,*v in rows:
        m=int(ts[11:13])*60+int(ts[14:16])-555
        if 0<=m<NB: x[m]=v
    c=pd.Series(x[:,3]).ffill().values
    for q in range(4): x[:,q]=np.where(np.isfinite(x[:,q]),x[:,q],c)
    return x
for d in days:
    t=(d+" 09:15",d+" 15:30"); sp=arr(con.execute("select ts,o,h,l,c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts between ? and ?",t))
    if np.isfinite(sp[:,3]).sum()<300: continue
    O={}
    for k,r,ts,*v in con.execute("select strike,right,ts,o,h,l,c from bars where kind='opt' and expiry=? and interval='1minute' and ts between ? and ?",(EXP[d],*t)): O.setdefault((k,r),[]).append((ts,*v))
    O={k:arr(v) for k,v in O.items() if len(v)>200}
    for m in range(15,316,5):
        k=round(sp[m-1,3]/50)*50.
        for r in('call','put'):
            o=O.get((k,r))
            if o is None or not o[m,0]>30 or not np.isfinite(o[m-10,3]): continue
            e=o[m,0]; v=(e/o[m-10:m,3].mean()-1)*100
            for h,n in((5,'x5'),(30,'x30')):
                H,Lo=o[m:m+h,1]>=e*1.2,o[m:m+h,2]<=e*.9; u=np.argmax(H) if H.any() else 99; l=np.argmax(Lo) if Lo.any() else 99
                x=100*(o[min(m+h,NB-1),0]/e-1) if u==l==99 else (20. if u<l else -10.)
                if n=='x5': x5=x-.51
            P.append((d,EXP[d]==d,m,r,v,x5,x-.51))
pd.DataFrame(P,columns='day ex m r v x5 x30'.split()).to_pickle(f'D:/ApexOptions/research/loss30/agents/12_work/y{a}.pkl'); print(a,len(days),len(P))
