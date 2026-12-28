from lb import *
import pickle
rng=np.random.default_rng(3); R={}; ad=lambda n,t:R.setdefault(n,[]).extend(t)
A=pd.read_pickle('D:/ApexOptions/research/loss30/agents/02_work/feat.pkl')
for day in Q.DAYS:
    d=Live(day); S=d.S; hi,lo=float(np.nanmax(S[:OR])),float(np.nanmin(S[:OR])); b=orb(d,hi,lo); ad('orb',b)
    for P in(150,180,210): ad(('J6',P),orb(d,hi,lo,P))
    for s in(5,10,20): ad(('J8',s),orb(d,hi,lo,second=s))
    for s in(5,8,12): ad(('J5',s),orb(d,hi,lo,settle=s))
    for t in b:
        for i in rng.integers(OR,LAST,12):
            c=one(d,int(i),t['sg'],hi,lo,lev=S[i])
            if c is None: continue
            c['src']=t['t_in']; ad('ctl',[c])
            for P in(150,180,210):
                z=one(d,int(i),t['sg'],hi,lo,P,lev=S[i]); 
                if z: c[f'P{P}']=z['cost']
    D=d.D
    for bk in('spot_ft_prem10','random_entry'):
        free=0; g=A[(A.book==bk)&(A.day==day)].sort_values('i')
        for r in g.itertuples():
            q=d.px(r.K,r.rr); i=r.i-900; sg=1 if r.rr=='CE' else -1
            if q is None or i<free or i>21600 or not q[1][i]>0: continue
            lev=r.lev*sg if bk=='spot_ft_prem10' else S[i]
            def run(i):
                seg=q[0][i+1:22200]; m=(seg>=q[0][i]*1.1)|(seg<=q[0][i]*.9); x=f1(m,i+1); j=x if x is not None else 22199; f=lambda j:float((q[2][min(j+1,len(q[2])-1)]/q[1][i]-1)*100-.3); o=dict(cost=f(j),t_out=j+1)
                up=np.fmax.accumulate(q[2][i:j+1])>=q[1][i]*1.01
                for c in(5,10,15): x=f1(((S[i:j+1]-lev)*sg<=-c)&~up,i); o[f'c{c}']=o['cost'] if x is None else f(x)
                return o
            o=run(i); free=o['t_out']+1; ps=[]
            for w in(1800,3600,30000): ps.append(bool(S[i]*sg>=np.nanmax(S[max(0,i-w):max(1,i-3)]*sg)))
            o.update(day=day,t_in=i,sg=sg,peak_bid=0.,rec=r.cost,n300=r.n300,x120=r.x120,p60=r.p60,ex=ps)
            rr=lambda t:(q[0][t]/q[0][max(0,t-60)]-1)*100
            for s in(5,8,12):
                if rr(i)>s:
                    t=next((t for t in range(i+1,i+181) if rr(t)<3 and (S[t]-lev)*sg>0),None); o[f's{s}']=np.nan if t is None else run(t+1)['cost']
                else: o[f's{s}']=o['cost']
            ad(bk,[o])
pickle.dump(R,open('live.pkl','wb')); print({k:len(v) for k,v in R.items()})
o=pd.DataFrame(R['orb']); O=pd.DataFrame(pickle.load(open('D:/ApexOptions/research/loss30/orb_right.pkl','rb'))); print(o.cost.mean(),(o.cost<=0).sum(),O.cost.mean(),(O.cost<=0).sum())
m=o.merge(O,on='day',suffixes=('','_c')); print(m[(m.sg==m.dir)&((m.cost-m.cost_c).abs()>1)][['day','sg','t_in','a','K','strike','cost','cost_c']])
