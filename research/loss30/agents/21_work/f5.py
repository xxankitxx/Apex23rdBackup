import sys, os, glob, pickle, numpy as np
os.chdir('D:/ApexOptions/research/live23dec/N'); src=open('orb_grid.py',encoding='utf-8').read().split('RULES=')[0]; exec(src)
t=open('D:/ApexOptions/research/shadow30/agents/07_work/two.py',encoding='utf-8').read(); exec(t[t.index('def exN'):t.index('X=[d for d')])
sys.path.insert(0,'D:/ApexOptions/research/loss30/agents/21_work'); from lib21 import *
E={}
for f in glob.glob('D:/ApexOptions/research/shadow30/agents/02_work/h_*.pkl'):
    for x in pickle.load(open(f,'rb'))[0][('I7','mid')]: E[x['day']]=(x['t_in'],x['sg'])
G,D=pickle.load(open(W+'two.pkl','rb')); PR=('apex_edge','orb_right'); r=np.random.default_rng(3); H={}
for d in D:
    if d not in E: continue
    sp=ff(arr(con.execute("select ts,o,h,l,c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts between ? and ?",(d+" 09:15",d+" 15:30")))); C={}
    if sp is None: sp=arr(con.execute("select ts,o,h,l,c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts between ? and ?",(d+" 09:15",d+" 15:30"))); ff(sp)
    def go(m,s):
        k=(float(round(sp[m-1,3]/50)*50-s*50),'call' if s>0 else 'put')
        if k not in C: a=arr(con.execute("select ts,o,h,l,c from bars where kind='opt' and expiry=? and strike=? and right=? and interval='1minute' and ts between ? and ?",(EXP[d],k[0],k[1],d+" 09:15",d+" 15:30"))); C[k]=ff(a) if np.isfinite(a[:,3]).sum()>200 else None
        o=C[k]
        if o is None or not np.isfinite(o[m-1:m+8]).all() or not o[m,0]>5: return None
        x,q=exN(o,sp,m,s); return (m*60,(q+1)*60,100*x-COST)
    a,s=E[d]; m=a//60+1; x=go(m,s)
    if x: H.setdefault('orbfade',{})[d]=[x]
    y=go(m,-s)
    if y: H.setdefault('same time, other side',{})[d]=[y]
    for i in range(5):
        x=go(int(r.integers(16,150)),int(r.choice([1,-1])))
        if x: H.setdefault(f'random{i}',{})[d]=[x]
log=[]
def rep(nm,g):
    v=np.array([x[2] for d in D for x in g.get(d,())]); z=[]
    for d in D: G[('F',d)]=g.get(d,()); b=comp(dayres(PR,G,d)); n=dayres(PR+('F',),G,d); z.append(comp(n)-b); log.append(('F3 orbfade filler, Leader exits (two years)',nm,'orbfade',d,round(b,3),round(b+z[-1],3),sum(q[1]==2 for q in n)))
    z=np.array(z); h=len(z)//2; ci=lambda u:np.percentile([u[r.integers(0,len(u),len(u))].mean() for _ in range(2000)],[5,95]).round(2); print(nm,'trades',len(v),'lost',int((v<=0).sum()),'avg',round(v.mean(),2),ci(v),'no best5',round((v.sum()-np.sort(v)[-5:].sum())/(len(v)-5),2),'| behind pair, day gain',round(z.mean(),2),ci(z),'halves',round(z[:h].mean(),2),round(z[h:].mean(),2),'odd/even',round(z[::2].mean(),2),round(z[1::2].mean(),2))
for k in H: rep(k,H[k])
pd.DataFrame([l for l in log if l[1] in('orbfade','same time, other side')],columns='idea,setting,book,day,old_day_pct,new_day_pct,changed_trades'.split(',')).to_csv(W+'r_f5.csv',index=False)
