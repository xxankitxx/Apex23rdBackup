import sys,re,numpy as np,pandas as pd
F=pd.read_pickle('D:/ApexOptions/research/loss30/agents/17_work/x.pkl'); F=F[~(F.book.str.startswith('conductor')|F.book.str.startswith('trial_'))].copy()
days=sorted(F.day.unique()); L30=days[-30:]; F['odd']=F.day.map({d:n%2 for n,d in enumerate(L30)})
der=['noise_brk','ec_noise_brk','itm_vw','thr_hw','thr_sis','ch_break','orbfade','fade20','fade60','fade60x','fade3x']
F['bdm']=F.groupby(['book','day']).cost.transform('mean'); F['nbd']=F.groupby(['book','day']).cost.transform('size')
S={}
for c in(1,2,3): S['A move cap',c]=F.move>c
for c in(.5,1,2): S['B spread cap',c]=(F.w_spread.fillna(F.spread_pct))>c
for c in(2.5,3.5,4.5): S['C vol over day median, derived books',c]=F.book.isin(der)&(F.volup>c)
S['D iv_late in every book',8]=F.iv_late==True
z=pd.Series(False,index=F.index)
for (d,b),g in F[F.book.isin(['t28_fill','lvl_trail_rx_c10'])|F.book.str.startswith('t28_')|F.book.str.startswith('lvl_trail_r')].sort_values('t_in').groupby(['day','book']):
    I=list(g.index)
    for p,q in zip(I,I[1:]):
        if g.rr[p]==g.rr[q] and g.trig_t[q]-g.t_out[p]<=1800 and re.search('TRAIL|LOCK',str(g.reason[p])) and g.pay[q]>=g.exit[p]: z[q]=True
S['E buy back dearer than own sale',1]=z
rng=np.random.default_rng(3); R=[]; out=[]
comp=lambda v:((1+v/100).prod()-1)*100
old=F.sort_values('t_in').groupby(['book','day']).cost.apply(comp)
for (n,c),m in S.items():
    for per,mm in(('last30',F.period=='last30'),('odd',(F.period=='last30')&(F.odd==0)),('even',(F.period=='last30')&(F.odd==1)),('early16',F.period=='early16')):
        x=F[m&mm]; u=x.drop_duplicates('trade')
        if not len(u): out.append((n,c,per,0,0,0,0,None,None,None,None)); continue
        ex=(u.bdm-u.cost); dd=ex.groupby(u.day).agg(['sum','size']); s,k=dd['sum'].values,dd['size'].values; ii=rng.integers(0,len(s),(2000,len(s))); bs=s[ii].sum(1)/k[ii].sum(1)
        wb=None if len(s)<2 else round((s.sum()-s.max())/(k.sum()-k[s.argmax()]),2)
        out.append((n,c,per,len(u),u.day.nunique(),int((u.cost<=0).sum()),int((u.cost>0).sum()),round(u.cost.mean(),2),round(ex.mean(),2),f'{np.percentile(bs,5):.1f}..{np.percentile(bs,95):.1f}',wb))
    ch=F[m].groupby(['book','day']).size(); new=F[~m].sort_values('t_in').groupby(['book','day']).cost.apply(comp)
    for (b,d),k in ch.items(): R.append((n,c,b,d,round(old[(b,d)],2),round(new.get((b,d),0.),2),k))
    miss=set(days)-{d for _,d in ch.index}
    for d in sorted(miss): R.append((n,c,'ALL',d,'','',0))
O=pd.DataFrame(out,columns='idea setting period refused days losers winners avg_refused beats_random range90 without_best_day'.split()); print(O.to_string())
pd.DataFrame(R,columns='idea,setting,book,day,old_day_pct,new_day_pct,changed_trades'.split(',')).to_csv('D:/ApexOptions/research/loss30/agents/17_work/rules.csv',index=False)
for b in('apex_edge','spot_orb45'):
    y=F[F.book==b]; y=y.assign(clock=pd.to_datetime(y.t_in+19800,unit='s').dt.strftime('%H:%M:%S')); print(b,len(y),'move mean',y.move.mean().round(3),'>1%',(y.move>1).sum(),'>2%',(y.move>2).sum(),'spread',y.spread_pct.mean().round(2),y.spread_pct.max().round(2),'prem60 med',y.prem60.median().round(2),'order>shown',(y['size']>1).mean().round(2))
    print(y[(y.move>1)|(y.slip_pct>1.5)][['day','clock','strike','rr','trigger_ltp','s_ask','pay','fill_delay','maxgap','move','cost']].round(2).to_string())
