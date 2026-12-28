"""The books' own entries rebuilt over two years by last night's agents (01 pullback/12-minute, 02 right opening range, 06 t28, 07 Leader, 09 expansion), with the same dearness measures read on the last closed minute BEFORE the buy."""
import sys,glob,json,pickle; src=open('D:/ApexOptions/research/loss30/agents/18_work/two.py').read().split('n=int(sys.argv[1])')[0]; exec(src)
R='D:/ApexOptions/research/shadow30/agents/'; T=[]
for l in open(R+'01_work/hist.jsonl'):
    x=json.loads(l)
    for b in ('apex_edge','spot_pb45','spot_dc12_t12','spot_dual','edge_bracket_only'):
        for t in x['c'].get(b,[]): T.append((x['day'],b,int(t[0]//60)-1,1 if t[2]=='CE' else -1,t[3],t[4]))
for f in glob.glob(R+'02_work/h_*.pkl'):
    for t in pickle.load(open(f,'rb'))[0]['right']: T.append((t['day'],'orb_right',int(t['t_in']//60)-1,t['sg'],float(t['K']),float(t['cost'])))
q=pd.read_pickle(R+'06_work/two.pkl')
for t in q.itertuples(): T.append((t.day,'t28_'+t.kind,int(t.m)-1,int(t.d),None,float(t.base)))
for t in pickle.load(open(R+'07_work/two_exp.pkl','rb'))[0]['base']: T.append((t[0],'leader_expiry',int(t[1])-1,int(t[2]),None,float(t[3])))
z=pickle.load(open(R+'07_work/two_norm.pkl','rb'))[0]; k0='PB'; print('norm keys',list(z)[:8])
for t in z[k0]: T.append((t[0],'leader_normal',int(t[1])-1,int(t[2]),None,float(t[3])))
for t in pickle.load(open(R+'09_work/bench2.pkl','rb'))[0]['sq base']:
    if t[4] is not None and t[3] is not None: T.append((t[0],'sq_expand',int(t[1]//60)-1,int(t[2]),float(t[3]),float(t[4])))
T=pd.DataFrame(T,columns='day book m side K cost'.split()); 
if sys.argv[1]=='count': print(T.groupby('book').cost.agg(['size','mean'])); sys.exit()
def meas(d,g):
    sp=fl(con.execute("select ts,o,h,l,c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts between ? and ?",(d+" 09:15",d+" 15:30"))); S=sp[:,3]; O={}
    a,b=np.nanmin(S)-400,np.nanmax(S)+400
    for k,r,ts,*v in con.execute("select strike,right,ts,o,h,l,c from bars where kind='opt' and expiry=? and strike between ? and ? and interval='1minute' and ts between ? and ?",(EXP[d],a,b,d+" 09:15",d+" 15:30")): O.setdefault((int(k),r),[]).append((ts,*v))
    O={k:fl(v)[:,3] for k,v in O.items() if len(v)>200}; P={k:O[k,'call']-O[k,'put']+k for k,r in O if r=='call' and (k,'put') in O}; dd=(pd.Timestamp(EXP[d])-pd.Timestamp(d)).days; out=[]
    for t in g.itertuples():
        m=t.m; q=dict(day=d,book=t.book,exp=EXP[d]==d,cost=t.cost,m=m)
        if m<11: continue
        K=int(t.K if t.K==t.K and t.K else round(S[m]/50)*50); r='call' if t.side>0 else 'put'; c=O.get((K,r)); near=[k for k in P if abs(k-S[m])<=175]
        if c is None or len(near)<2 or not c[m]>3: continue
        w=slice(m-10,m); p=c[m]; fa=np.median([P[k][m-10:m+1] for k in near],0); sd=t.side; U=lambda x:(dd*1440+376-x)/525600
        q.update(run1=(p/c[m-1]-1)*100,run5=(p/c[m-5]-1)*100,avg10=(p/c[w].mean()-1)*100,ivjump=iv(p,fa[-1],K,U(m),sd>0)-iv(c[m-5],fa[5],K,U(m-5),sd>0),lead=sd*((fa[-1]-S[m])-np.median(fa[:-1]-S[w]))/p*100)
        if K in P: x=P[K][m-10:m+1]-np.median([P[k][m-10:m+1] for k in near if k!=K],0); q['local']=sd*(x[-1]-np.median(x[:-1]))/p*100
        a,b=O.get((K-50,r)),O.get((K+50,r))
        if a is not None and b is not None: x=c[m-10:m+1]-(a[m-10:m+1]+b[m-10:m+1])/2; q['smile']=(x[-1]-np.median(x[:-1]))/p*100; q['unexp']=((p-c[m-1])-(b[m]-a[m])/-100*(S[m]-S[m-1]))/p*100
        out.append(q)
    return out
n=int(sys.argv[1]); A=[]; D=sorted(T.day.unique())[n::4]; G=dict(list(T.groupby('day')))
for d in D:
    if time.time()-t0>225: print('CUT',d); break
    A+=meas(d,G[d])
X=pd.DataFrame(A); X.to_pickle(W+f'fam{n}.pkl'); print(n,len(X),X.day.nunique(),round(time.time()-t0))
