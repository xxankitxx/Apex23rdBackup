from lib import *; import sqlite3
Y=[]; T=pd.read_csv('random_exit_table.csv'); L=set(Q.L30); PE=[]
A=pd.concat([Q.t30(),Q.early()]); A=A[A.book=='apex_edge']; rng=np.random.default_rng(77)
for d,g in T.groupby('day'):
    D=B.day(d); c=C(D); last=SEC(15,0) if c.dte==0 else SEC(15,20)
    for i in g.second:
        m=float(D.spot[i]-D.spot[i-60])
        if not abs(m)>=3: continue
        s=1 if m>0 else -1; w,a=c.atm(i,'CE' if s>0 else 'PE',80),c.atm(i,'PE' if s>0 else 'CE',80)
        if not w or not a: continue
        Y.append(dict(day=d,t_in=float(D.base+i),peak_bid=0.,with12=nifx(D,w[1],i,s,12,None,99999,True,last)[0],ag12=nifx(D,a[1],i,-s,12,None,99999,True,last)[0],withb=bracket(D,w[1],i,last=last)[0],agb=bracket(D,a[1],i,last=last)[0]))
    for r in A[A.day==d].itertuples():
        k=D.ix.get(B.key(r)); i=D.sec(r.t_in)
        if k is None or not D.ask[k,i]>0: continue
        q=[]
        while len(q)<20:
            b=c.atm(int(ii:=rng.integers(SEC(9,25),SEC(14,45))),r.rr)
            if b: q.append(bracket(D,b[1],int(ii),last=last)[0])
        PE.append(dict(day=d,rec=r.cost,brk=bracket(D,k,i,last=last)[0],rand=np.mean(q)))
Y=pd.DataFrame(Y); P=pd.DataFrame(PE)
v=lambda x,col:x.assign(cost=x[col])
for a,b,n in(('with12','ag12','12-pt trail'),('withb','agb','bracket')):
    log('8 against last minute',n,'random times',v(Y,a),v(Y,b))
    for nm,f in(('30',Y.day.isin(L)),('early',~Y.day.isin(L))): print(n,nm,J(v(Y[f],a),v(Y[f],b)))
for nm,f in(('30',P.day.isin(L)),('early',~P.day.isin(L))): print('Pullback (apex_edge) against matched random entries, same side, same day, +20/-10/30:',nm,len(P[f]),P[f][['rec','brk','rand']].mean().round(2).to_dict())
flush('rules_last1.csv')
og=open('D:/ApexOptions/research/live23dec/N/orb_grid.py',encoding='utf-8').read().split('RULES=')[0]; exec(og); R=[]
for d in days:
    sp=arr(con.execute("select ts,o,h,l,c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts between ? and ?",(d+" 09:15",d+" 15:30")))
    if np.isfinite(sp[:,3]).sum()<300 or d not in EXP: continue
    ff(sp); O={}
    def opt(K,r):
        if (K,r) not in O:
            a=arr(con.execute("select ts,o,h,l,c from bars where kind='opt' and expiry=? and strike=? and right=? and interval='1minute' and ts between ? and ?",(EXP[d],float(K),r,d+" 09:15",d+" 15:30"))); O[(K,r)]=ff(a) if np.isfinite(a[:,3]).sum()>200 else None
        return O[(K,r)]
    for m in range(20,316,15):
        mv=sp[m-1,3]-sp[m-2,3]
        if not abs(mv)>=3: continue
        K=round(sp[m-1,3]/50)*50; x=[]
        for s in(np.sign(mv),-np.sign(mv)):
            o=opt(K,'call' if s>0 else 'put')
            if o is None or not o[m,0]>5: break
            e=o[m,0]; H,Lw=o[m:m+30,1]>=e*1.2,o[m:m+30,2]<=e*.9; h=np.argmax(H) if H.any() else 999; l=np.argmax(Lw) if Lw.any() else 999
            x.append((100*(o[m+29,3]/e-1) if h==l==999 else 20. if h<l else -10.)-.51)
        if len(x)==2: R.append((d,*x))
R=pd.DataFrame(R,columns=['day','w','a']); h=R.day.sort_values().iloc[len(R)//2]
for n,x in(('first half',R[R.day<h]),('second half',R[R.day>=h])): print('two years',n,len(x),'with %.2f against %.2f'%(x.w.mean(),x.a.mean()))
