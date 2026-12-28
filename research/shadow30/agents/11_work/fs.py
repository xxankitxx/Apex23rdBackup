from lib import *; import lib
P=pd.concat([pd.read_pickle('own30.pkl'),pd.read_pickle('ownE.pkl')]); BR={'fade_switch':(12,12,180,False),'fade_switch_r002':(12,12,180,False)}
W=['fade_switch','fade_switch_r002','premium_momentum','futures_only','random_entry','straddle_spike']; P=P[P.book.isin(W)]
rng=np.random.default_rng(1111); R=[]; YD=[]
RT=pd.read_csv('random_exit_table.csv')
for d,g in P.groupby('day'):
    D=B.day(d); c=C(D); last=SEC(15,0) if c.dte==0 else SEC(15,20)
    for r in g.itertuples():
        i=D.sec(r.t_in); s=1 if r.rr=='CE' else -1; k=D.ix.get(B.key(r)); o=dict(day=d,book=r.book,t_in=r.t_in,ep=r.ep_type,why=r.why,regime=r.regime,rec=r.cost,dte=r.dte,peak_bid=r.peak_bid)
        if k is None or not(300<i<last-5) or not D.ask[k,i]>0: continue
        sl,tg,h,tr=BR.get(r.book,(12,None,99999,True)); p5=D.spot[i-300:i+1:15]; o['m5']=float(p5[-1]-p5[0])*s
        o['same'],o['js']=nifx(D,k,i,s,sl,tg,h,tr,last)
        a=c.atm(i,'PE' if s>0 else 'CE',80)
        if a: o['other'],o['jo']=nifx(D,a[1],i,-s,sl,tg,h,tr,last)
        o['i']=i
        if r.book in BR:
            for nm,q in(('w24',(24,24,600)),('w36',(36,36,1200))): o[nm],o['j'+nm]=nifx(D,k,i,s,*q,False,last)
            if a:
                for nm,q in(('w24',(24,24,600)),('w36',(36,36,1200))): o['o'+nm],_=nifx(D,a[1],i,-s,*q,False,last)
        q=[]                                                        # matched random: same day, same side, same exit, random second
        for _ in range(8):
            ii=int(rng.integers(SEC(9,25),min(SEC(14,55),last-60))); b=c.atm(ii,r.rr)
            if b: q.append(nifx(D,b[1],ii,s,sl,tg,h,tr,last)[0])
        o['rand']=np.mean(q) if q else np.nan; R.append(o)
    for r in RT[RT.day==d].itertuples():                            # random times and sides with the wider brackets
        k=D.ix[f"NIFTY|OPT|{r.expiry}|{int(r.strike)}|{r.rr}"]; s=1 if r.rr=='CE' else -1; o=dict(day=d,rr=r.rr)
        for nm,q in(('b12',(12,12,180,False)),('w24',(24,24,600,False)),('w36',(36,36,1200,False)),('tr12',(12,None,99999,True)),('tr20',(20,None,99999,True)),('tr30',(30,None,99999,True))): o[nm]=nifx(D,k,r.second,s,*q,last)[0]
        YD.append(o)
pd.DataFrame(R).to_pickle('fs.pkl'); pd.DataFrame(YD).to_pickle('yard.pkl'); print(len(R),len(YD))
