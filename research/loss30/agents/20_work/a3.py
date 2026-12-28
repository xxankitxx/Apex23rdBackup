from sim import *; import time,pickle,json,itertools as it,pandas as pd
t0=time.time(); K,R=pickle.load(open('mat_C.pkl','rb')); n16=16; A=np.arange(46); i30=A[16:]; i16=A[:16]
nm=lambda P,r:'>'.join(K[i] for i in P[r])
print('== accounts (each over the days it ran)'); T=[]
for b in sorted(ACC):
    a=L.acct([b]); x=a['days'].values; tr=[t['cost'] for t in a['trades']]; dd={t['day'] for t in a['trades']}
    if not tr: continue
    e=L.acct([b],L.E16)['days'].values; first=min(t['day'] for t in F[F.book==b].to_dict('records')); o=np.sort(x)[:-3]
    T.append((b,first,len(dd),int(sum(a['days'][d]<=0 for d in dd)),len(tr),sum(c<=0 for c in tr),round(x.sum()*1000),round(np.prod(1+x/100),2),round(o.sum()*1000),round(np.prod(1+o/100),2),round(e.sum()*1000),round(np.prod(1+e/100),2)))
T=pd.DataFrame(T,columns='account first days losing trades lost fresh grow fresh_wo3 grow_wo3 e16fresh e16grow'.split()).sort_values('grow',ascending=False); print(T.head(12).to_string()); print(T.sort_values('fresh').tail(5).to_string()); print('accounts ending above 1 lakh',(T.grow>1).sum(),'of',len(T),'fresh>0',(T.fresh>0).sum()); print(T.iloc[-3:].to_string())
print('== polish: swap in any of the 124 books')
CB=[b for b in BOOKS if not b.startswith('spot_orb45')]; best=json.load(open('best_C.json'))
for k,o in ((1,'grow'),(2,'grow'),(3,'grow'),(4,'grow'),(4,'fresh')):
    p=list(best[f'{k}_{o}']); f=OBJ[o]; cur=f(L.acct(p)['days'].values[None])[0]; imp=True
    while imp:
        imp=False
        for i in range(k):
            for b in CB:
                if b in p: continue
                q=p[:i]+[b]+p[i+1:]; v=f(L.acct(q)['days'].values[None])[0]
                if v>cur+1e-6: p,cur,imp=q,v,True
    print(k,o,L.show(L.acct(p)))
print('== best book each day (hindsight), and best trades in sequence')
M1=R[1][1]; b=M1[:,i30]; w=b.argmax(0); v=b.max(0); s=np.sort(v)[:-3]
print([(L.L30[j][5:],K[w[j]],round(float(v[j]),1),int((b[:,j]>0).sum()),int((b[:,j]!=0).sum())) for j in range(30)]); print('distinct winners',len(set(w)),'fresh',v.sum()*1000,'grow',np.prod(1+v/100),'wo3',s.sum()*1000,np.prod(1+s/100))
v16=M1[:,i16].max(0); print('early16 best each day fresh',v16.sum()*1000,'grow',np.prod(1+v16/100))
def seq(days):
    X=[]
    for d in days:
        S=sorted({(x['a'],x['z'],round(x['cost'],2),x['rr'],x['strike']) for bk in CB for x in L.legs(bk,d)},key=lambda x:x[1]); dp=[(0,None,None)]; zs=[-1]
        import bisect
        for x in S:
            if x[2]<=0: continue
            j=bisect.bisect_right(zs,x[0])-1; c=dp[j][0]+np.log1p(x[2]/100)
            if c>dp[-1][0]: dp.append((c,j,x)); zs.append(x[1])
        i=len(dp)-1; p=[]
        while dp[i][2]: p.append(dp[i][2]); i=dp[i][1]
        X.append((d,(np.exp(dp[-1][0])-1)*100,p[::-1]))
    return X
S=seq(L.L30); g=np.array([x[1] for x in S]); o=np.sort(g)[:-3]; print('sequence: trades',sum(len(x[2]) for x in S),'fresh',g.sum()*1000,'log10 grow',np.log10(1+g/100).sum(),'median day',np.median(g),'min',g.min(),'wo3 fresh',o.sum()*1000,'log10',np.log10(1+o/100).sum()); print([(x[0][5:],round(x[1]),len(x[2])) for x in S])
big=max((y+(x[0],) for x in S for y in x[2]),key=lambda y:y[2]); print('best single trade',big)
one=[max(y[2] for y in x[2]) for x in S]; print('best ONE trade each day: fresh',sum(one)*1000,'grow',np.prod(1+np.array(one)/100))
print('== split tests: choose on X, judge on Y (sum of day %, and growing lakh)'); 
sp={'1-15 -> 16-30':(i30[:15],i30[15:]),'16-30 -> 1-15':(i30[15:],i30[:15]),'odd -> even':(i30[::2],i30[1::2]),'even -> odd':(i30[1::2],i30[::2]),'early16 -> last30':(i16,i30),'last30 -> early16':(i30,i16)}
OUT={}
for name,(x,y) in sp.items():
    if name=='last30 -> early16': continue
    for k,(P,M) in R.items():
        for o,f in OBJ.items():
            sc=f(M[:,x]); r=int(sc.argmax()); a,b2=M[r,x],M[r,y]; al=f(M[:,y])
            print(f'{name} k={k} {o}: {nm(P,r)} | chosen {a.sum():.0f}% x{np.prod(1+a/100):.2f} -> judged {b2.sum():.0f}% x{np.prod(1+b2/100):.2f}, losing days {(b2<0).sum()}/{(b2!=0).sum()}, beats {100*(al<al[r]).mean():.0f}% of groups; ceiling there {FR(M[:,y]).max():.0f}% x{np.exp(GR(M[:,y]).max()/100):.1f}'); OUT[f'{name}|{k}|{o}']=nm(P,r)
print('== 300 random halves'); rg=np.random.default_rng(5)
for k,(P,M) in R.items():
    for o,f in OBJ.items():
        r_=[]
        for _ in range(300 if k<3 else 100):
            q=rg.permutation(i30); x,y=q[:15],q[15:]; r=int(f(M[:,x]).argmax()); r_.append((f(M[r:r+1,x])[0],f(M[r:r+1,y])[0],f(M[:,y]).max()))
        z=np.array(r_); print(k,o,'chosen-days median',np.round(np.median(z[:,0])),'judged median',np.round(np.median(z[:,1])),'mean',np.round(z[:,1].mean()),'range',np.round(np.percentile(z[:,1],[5,95])),'share>0',(z[:,1]>0).mean(),'ceiling there',np.round(np.median(z[:,2])))
print('== walk-forward: each morning the best group of all earlier days'); WF={}
for k,(P,M) in R.items():
    for o,f in OBJ.items():
        d=[]; who=[]
        for j in i30: r=int(f(M[:,:j]).argmax()); d.append(M[r,j]); who.append(nm(P,r))
        d=np.array(d); WF[f'wf{k}_{o}']=d; s=np.sort(d)[:-3]; print(k,o,f'fresh {d.sum()*1000:.0f} grow {np.prod(1+d/100):.2f} losing {(d<0).sum()}/{(d!=0).sum()} wo3 {s.sum()*1000:.0f}',pd.Series(who).value_counts().head(4).to_dict())
pickle.dump((WF,OUT),open('wf.pkl','wb')); print(time.time()-t0)
