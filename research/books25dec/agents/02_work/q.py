import sys; sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B, json, numpy as np, pandas as pd, warnings; warnings.filterwarnings('ignore')
rng=np.random.default_rng(2); R=[]; C=[]; J=[]; G=[]
for d in B.days():
    D=B.day(d); j=json.load(open(f'D:/ApexOptions/data/paper/{d}.json',encoding='utf-8'))
    for t in (j.get('spot_orb45') or {}).get('trades',[]):
        k=D.ix[t['key']]; f=t['t_in']-D.base; i=int(f); tr=int(t['trigger_t']-D.base); s=t['dir']; L,b,a=D.ltp[k],D.bid[k],D.ask[k]; sp=D.spot
        o=t['orb']; edge=o['or_hi'] if s>0 else o['or_lo']; e=t['entry']; mid=(b+a)/2; sprd=(a-b)/mid*100
        q=[(sp[n]-edge)*s for n in range(tr,min(tr+3600,int(t['t_out']-D.base)+1))]; bk=[n for n,x in enumerate(q) if x<=2 and n>5]
        w=slice(i+1,i+121)
        R.append(dict(day=d,tm=t['time_in'],rr=t['rr'],K=int(t['strike']),dte=t['dte_in'],ret=t['ret_pct'],entry=e,over_mid=(e/((t['entry_bid']+t['entry_ask'])/2)-1)*100,
          e_vs_a=(e/t['entry_ask']-1)*100, a1=(a[i+1]/e-1)*100,a2=(a[i+2]/e-1)*100,a3=(a[i+3]/e-1)*100,a5=(a[i+5]/e-1)*100,a10=(a[i+10]/e-1)*100,a30=(a[i+30]/e-1)*100,a60=(a[i+60]/e-1)*100,a120=(a[i+120]/e-1)*100,
          pre120=(t['trigger_ltp']/L[tr-120]-1)*100,pre60=(t['trigger_ltp']/L[tr-60]-1)*100,pre10=(t['trigger_ltp']/L[tr-10]-1)*100,slip=(e/t['trigger_ltp']-1)*100,delay=t['fill_delay_s'],
          sp_now=sprd[i],sp_1=np.nanmax(sprd[i:i+4]),sp_pre=np.nanmedian(sprd[i-300:i-60]),past=(t['spot_in']-edge)*s,dip=(np.nanmin(a[w])/a[i]-1)*100,up=(np.nanmax(b[w])/a[i]-1)*100,
          back=bk[0]/60 if bk else np.nan, deep=min(q[:900]), held=(t['t_out']-t['t_in'])/60, n60=(sp[tr]-sp[tr-60])*s, orw=o['or_hi']-o['or_lo'],lvl=t['lv_ahead'][0][0] if t.get('lv_ahead') else np.nan))
        # controls: random seconds of the same contract and day; and seconds with an equal 60 s jump away from the entry
        for n in rng.integers(1000,21000,40): C.append(((np.nanmin(a[n+1:n+121])/a[n]-1)*100,(np.nanmax(b[n+1:n+121])/a[n]-1)*100,(a[n+120]/a[n]-1)*100))
        p60=(L[60:]/L[:-60]-1)*100; p60=np.r_[np.full(60,np.nan),p60]; me=p60[i]
        c=np.flatnonzero((np.abs(p60-me)<1)&(np.arange(len(p60))>1000)&(np.arange(len(p60))<21000)&(np.abs(np.arange(len(p60))-i)>300)) if me>2 else []
        c=[x for n,x in enumerate(c) if n==0 or x-c[n-1]>1]; c=c[:10]
        for n in c: J.append(((np.nanmin(a[n+1:n+121])/a[n]-1)*100,(np.nanmax(b[n+1:n+121])/a[n]-1)*100,(a[n+120]/a[n]-1)*100))
r=pd.DataFrame(R); r.to_csv('q.csv',index=False)
pd.set_option('display.width',300,'display.max_columns',60,'display.max_rows',99); print(r[['day','tm','rr','K','entry','over_mid','e_vs_a','a1','a2','a3','pre60','pre10','slip','delay','sp_now','sp_1','sp_pre','past','n60','dip','up','back','deep','orw','ret']].round(2).to_string())
print(r.drop(columns=['day','tm','rr']).agg(['mean','median']).round(2).T.to_string())
f=lambda n,x:print(n,len(x),'median cheapest ask %.2f best bid %.2f | mean %.2f %.2f | ask at 120 s mean %.2f'%(*np.nanmedian(np.array(x),0)[:2],*np.nanmean(np.array(x),0)))
f('entries',[(x['dip'],x['up'],(1+x['a120']/100)*0+x['a120']) for x in R]); f('random',C); f('equal jump',J)
g=r[r.over_mid>1]; print('over mid >1:',len(g),'ask 2 s later vs entry',g.a2.mean(),g.a2.median(),' others',r[r.over_mid<=1].a2.mean())
w=r.ret>0.51; print('winners',w.sum(),'came back to edge+2 before sale',r[w].back.notna().sum(),r[w].back.median(),'| losers',(~w).sum(),r[~w].back.notna().sum(),r[~w].back.median())
for m in(5,15,30): print(m,'min: winners back',(r[w].back<=m).sum(),'losers back',(r[~w].back<=m).sum())
