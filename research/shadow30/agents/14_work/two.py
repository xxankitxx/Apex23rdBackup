import sqlite3,numpy as np,pandas as pd
con=sqlite3.connect("file:D:/ClaudeCodeImproved/mythos/data/history/history.db?mode=ro&immutable=1",uri=True)
import json
R=[]
for l in open('D:/ApexOptions/research/live23dec/M/out2/hist.jsonl',encoding='utf-8'):
    r=json.loads(l)
    if 'skip' in r or r['day']>='2026-10-17': continue
    for p,bk in enumerate(('apex_edge','spot_orb45')):
        for q in r[bk+':path']: R.append(dict(day=r['day'],expiry=r['exp'],book=bk,p=p,ti=q['i']+33300,to=q['o']+33300,side=q['rr'],strike=q['K'],entry=q['e'],exit=q['x'],net_ret=q['ret']-.51))
h=pd.DataFrame(R); print('separate book trades',h.book.value_counts().to_dict())
def bar(r,s,col):       # option price: open of minute, or None
    q=con.execute("select "+col+" from bars where kind='opt' and expiry=? and strike=? and right=? and interval='1minute' and ts>=? order by ts limit 1",(r.expiry,float(r.strike),'call' if r.side=='CE' else 'put',f"{r.day} {s//3600:02d}:{s//60%60:02d}")).fetchone()
    return q[0] if q else None
def walk(L,mode,x):
    out=[];free=-1;i=0;used=set()
    while True:
        while i<len(L) and L[i].ti<=free:i+=1
        nx=L[i].ti if i<len(L) else 10**9
        if mode=='late' and free>0:
            hit=None
            for r in L:
                if r.Index in used or not(r.ti<free<r.to-60): continue
                m=(free//60+1)*60
                while m<min(nx,r.ti+x*60,r.to-60):
                    o=bar(r,m,'o')
                    if o and o<=r.entry: hit=(m,r,o); break
                    m+=60
                if hit: break
            if hit:
                m,r,o=hit; used.add(r.Index); out.append(((r.exit/o-1)*100-.51,'late')); free=r.to; continue
        if i>=len(L):break
        r=L[i];i+=1;used.add(r.Index);done=False
        if mode=='switch':
            for q in L[i:]:
                if q.ti>=r.to-1:break
                if q.side==r.side or q.ti<=r.ti:continue
                b=bar(r,(q.ti//60+1)*60,'o')
                if not b or(x=='losing' and b>=r.entry):continue
                out+=[((b/r.entry-1)*100-.51,'cut'),(q.net_ret,'new')];used.add(q.Index);free=q.to;done=True;break
        if not done: out.append((r.net_ret,'own'));free=r.to
    return out
D=[(d,list(g.sort_values(['ti','p']).itertuples())) for d,g in h.groupby('day')]
day=lambda o:(np.prod([1+c/100 for c,_ in o])-1)*100
base=np.array([day(walk(L,None,None)) for _,L in D]); rng=np.random.default_rng(1)
print('two years, days with a trade',len(D),'pair day mean %.2f'%base.mean(),'losing days',(base<=0).sum())
for m,x in [('late',5),('late',15),('late',30),('switch','any'),('switch','losing')]:
    R=[walk(L,m,x) for _,L in D]; n=np.array([day(o) for o in R]); z=n-base; a=[c for o in R for c,k in o if k=='late' or k=='new']; b=[z[rng.integers(0,len(z),len(z))].mean() for _ in range(2000)]
    print(m,x,'changed days',(z!=0).sum(),'added/new trades',len(a),'lost',sum(c<=0 for c in a),'avg %.2f'%np.mean(a) if a else '','| day gain %.3f'%z.mean(),np.percentile(b,[5,95]).round(3),'halves %.3f %.3f'%(z[:len(z)//2].mean(),z[len(z)//2:].mean()),'losing days',(n<=0).sum(), 'sum of changed days %.1f'%z.sum())
