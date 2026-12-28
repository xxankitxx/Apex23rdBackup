import warnings,numpy as np,pandas as pd,bench as B
warnings.filterwarnings('ignore'); d=pd.read_csv(B.H+'trades.csv',low_memory=False); out=[]
for day,g in d.groupby('day'):
    if day not in B.days(): continue
    D=B.day(day)
    for r in g.itertuples():
        k=D.ix.get(B.key(r))
        if k is None or pd.isna(r.t_out): continue
        i,j=D.sec(r.t_in),D.sec(r.t_out); 
        if not (60<i<B.N-200) or j<i: continue
        L,bid,ask,sp=D.ltp[k],D.bid[k],D.ask[k],D.spot; e=r.entry; sg=1 if r.rr=='CE' else -1
        if not L[i]>0: continue
        P=lambda n:(L[i]/L[i-n]-1)*100 if L[i-n]>0 else np.nan
        seg=bid[i:j+1]; pk=np.nanmax(seg); jp=int(np.nanargmax(seg)); w10=L[max(0,i-600):i+1]
        aft=lambda n:(np.nanmin(ask[i+1:i+1+n])/ask[i]-1)*100
        o=dict(idx=r.Index,tape_gap_pct=(L[i]/e-1)*100,prem30=P(30),prem60=P(60),prem120=P(120),prem300=P(300) if i>300 else np.nan,vs_avg10=(L[i]/np.nanmean(w10)-1)*100,pos10=(L[i]-np.nanmin(w10))/max(1e-6,np.nanmax(w10)-np.nanmin(w10)),
          nifty60=sg*(sp[i]-sp[i-60]),dip30=aft(30),dip60=aft(60),dip120=aft(120),t_peak=jp/60,peak_bid=(pk/e-1)*100,low_bid=(np.nanmin(seg)/e-1)*100,real_net=(bid[j]/ask[i]-1)*100-B.FEES,
          after10=(np.nanmax(bid[j:min(j+600,B.N-1)])/bid[j]-1)*100,after10_end=(bid[min(j+600,B.N-1)]/bid[j]-1)*100,max_age=float(np.nanmax(D.age[k,i:j+1])))
        out.append(o)
x=pd.DataFrame(out).set_index('idx').round(3); d=d.join(x,how='inner'); d['net']=(d.ret-.51).round(3); d.to_csv(B.H+'trades_tape.csv',index=False)
print(len(d),'trades on',d.day.nunique(),'days; entry on tape within 1 %:',round((d.tape_gap_pct.abs()<=1).mean()*100,1),'%')
def line(n,x):
    p=x[x.peak_bid>=10]; g=p[p.net<=0]; q=x[x.peak_bid>=5]; h=q[q.net<=0]
    print(f"{n:11} lost {int((x.net<=0).sum()):5}/{len(x):5} net {x.net.mean():+5.2f} real {x.real_net.mean():+5.2f} | was +5: {len(q):5} lost {len(h):5} ({100*len(h)/max(1,len(q)):.0f}%) | was +10: {len(p):4} lost {len(g):4} ({100*len(g)/max(1,len(p)):.0f}%) | before buy 60s {x.prem60.mean():+.2f}% 120s {x.prem120.mean():+.2f}% | cheaper ask within 30s {x.dip30.median():+.2f} 60s {x.dip60.median():+.2f} 120s {x.dip120.median():+.2f}")
line('ALL',d); line('distinct',d.drop_duplicates(['day','rr','strike','t_in','t_out']))
for k in('apex_edge','spot_orb45','c20_9y','ts_c20_9y','noise_brk','conductor','p02_clock','fade_switch','s03_recruit','random_entry'): line(k,d[d.book==k])
