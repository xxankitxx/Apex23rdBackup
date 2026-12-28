from lib import *
rows=[]
for d in B.days():
    D=B.day(d); c=C(D); r=np.random.default_rng(int(d.replace('-',''))+11); n=0; tries=0
    while n<40 and tries<4000:
        tries+=1; i=int(r.integers(SEC(9,25),SEC(14,55))); rr='CE' if r.random()<.5 else 'PE'; a=c.atm(i,rr)
        if a is None: continue
        K,k=a; o=dict(day=d,set30=d in Q.L30,expiry_day=c.dte==0,second=i,time=f'{9+i//3600:02d}:{i%3600//60:02d}:{i%60:02d}',rr=rr,strike=K,expiry=c.e0,ask=round(float(D.ask[k,i]),2),spot=round(float(D.spot[i]),2))
        for m in(5,15,30): o[f'hold{m}']=round(net(D,k,i,i+60*m),3); o[f'nifty{m}']=round((1 if rr=='CE' else -1)*float(D.spot[i+60*m]-D.spot[i]),2)
        o['bracket30'],j=bracket(D,k,i); o['bracket30']=round(o['bracket30'],3); o['bracket_sold']=j
        o['fault']=(d=='2026-11-13' and i<SEC(12,23) and i+1800>SEC(11,30)) or (d=='2026-12-24' and i<SEC(12,50)+33 and i+1800>SEC(12,33)+28)
        rows.append(o); n+=1
    if n<40: print(d,'only',n)
t=pd.DataFrame(rows); t.to_csv('random_exit_table.csv',index=False)
for nm,x in(('all',t),('30',t[t.set30]),('early',t[~t.set30]),('30 expiry',t[t.set30&t.expiry_day]),('30 normal',t[t.set30&~t.expiry_day])):
    x=x[~x.fault]; print(nm,len(x),{c:(round(x[c].mean(),2),f'{(x[c]<=0).mean():.0%} lost') for c in('hold5','hold15','hold30','bracket30')},'nan',x[['hold5','hold15','hold30','bracket30']].isna().sum().sum())
    q=x.groupby('rr')[['hold5','hold15','hold30','bracket30']].mean().round(2).to_dict('index'); print('   ',q)
