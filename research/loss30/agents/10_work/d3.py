import pandas as pd,numpy as np,sys
sys.path.insert(0,'D:/ApexOptions/research/loss30/agents/10_work'); from ideas import *
U=pd.read_pickle(W+'U.pkl'); fo=T['FO']; pd.set_option('display.width',250); pd.set_option('display.max_columns',60)
# 1 where the money went, losers and winners
def parts(x):
    dl_=x.delta_in.abs().fillna(.65); fut=dl_*x.fend/x.ask*100; fees=.3+x.spread_pct.fillna(.1); basis=dl_*(x.fwend-x.fend)/x.ask*100; tot=x.cost; return pd.DataFrame(dict(futures=fut,futures_vs_options=basis,costs=-fees,rest=tot-fut-basis+fees,total=tot))
for n,x in(('episode30',U[U.period=='last30']),('episode46',U),('FO46',fo)):
    P=parts(x); P['how']=x.how; print(n); print(P.groupby('how').mean().round(2).assign(n=P.groupby('how').size()).to_string())
# 2 straight losers: how fast
for n,x in(('episode30',U[U.period=='last30']),('episode46',U),('FO46',fo)):
    s=x[x.how=='STRAIGHT']; w=x[x.cost>0]; print(n,'straight',len(s),'futures already against after 5/10/30/60s:',[round((s[f'af{k}']<0).mean()*100) for k in(5,10,30,60)],'winners',[round((w[f'af{k}']<0).mean()*100) for k in(5,10,30,60)],'| futures never 3 pts for us',(s.mfe<3).sum(),'| ran +5 yet option never +1%',(s.mfe>=5).sum(),'| hold s med',(s.hold_min*60).median(),'| reasons',s.reason.str[:7].value_counts().to_dict())
    print('   straight: option over futures move >=3% (60s)',(s.over60>=3).sum(),' >=0 ',(s.over60>0).sum(),'futures ran alone >=4',((s.f15-s.fw15)>=4).sum(),'winners',(w.over60>=3).sum(),((w.f15-w.fw15)>=4).sum(),len(w))
# 3 which dearness cost money
for n,x in(('episode46',U),('episode30',U[U.period=='last30']),('FO46',fo)):
    for c in('prem60','vs_avg10','slip_pct','spread_pct','iv_rise','over15','over60','over300','iv60','pos10'):
        v=x[c]; q=v.quantile(.8); a=x[v>=q].cost; b=x[v<q].cost; print(f'{n} {c:10s} worst fifth >= {q:6.2f}: n {len(a)} lost {(a<=0).mean()*100:3.0f}% avg {a.mean():+.2f} | rest lost {(b<=0).mean()*100:3.0f}% avg {b.mean():+.2f}')
    print(n,'dear', x.groupby('dear').cost.agg(['size','mean',lambda v:(v<=0).sum()]).round(2).values.tolist()); print('  expiry/other',x.groupby(x.dte==0).cost.agg(['size','mean',lambda v:(v<=0).sum()]).round(2).values.tolist())
    e=x[x.dte==0]; print('   on expiry day only: prem60>=15%',e[e.prem60>=15].cost.agg(['size','mean',lambda v:(v<=0).sum()]).round(2).tolist(),'below',e[e.prem60<15].cost.agg(['size','mean',lambda v:(v<=0).sum()]).round(2).tolist())
# 4 the present checks: iv rise cap and distance since onset
print('iv_rise at purchase',U.iv_rise.describe().round(2).to_dict(),'>=1',(U.iv_rise>=1).sum()); mv=U.why.str.extract(r'(\d+) pts since onset')[0].astype(float); print('pts since onset',mv.describe().round(1).to_dict())
print('ask against price at signal',U.slip_pct.describe().round(2).to_dict(),'>=1%',U[U.slip_pct>=1].cost.agg(['size','mean',lambda v:(v<=0).sum()]).tolist()); print('dip30/60 (cheapest ask soon after)',U.groupby(U.cost>0)[['dip30','dip60','dip120']].median().round(2).to_string())
# 5 idea C closer look
def ln(x): c=x.cost; return f'n {len(c)} days {x.day.nunique()} lost {(c<=0).sum()} avg {c.mean():+.2f} no best2 {(c.sum()-c.nlargest(2).sum())/max(1,len(c)-2):+.2f} no 8Dec {x[x.day!="2026-12-08"].cost.mean():+.2f}'
for k in('S4','S5','NV','FO'):
    x=T[k]; tr=x.T_trend30.fillna(x.I_trend30)
    for p in('last30','early16'):
        z=x[x.period==p]; t=tr[z.index]>=20; b=z.brk30>=5
        print(k,p,'| break',ln(z[b])); print('      no break',ln(z[~b]));  
        if k!='S5': print('      trend&break',ln(z[b&t]),'\n      trend only',ln(z[~b&t]),'\n      break only',ln(z[b&~t]))
x=pd.concat([T['NV']]); tr=x.T_trend30.fillna(x.I_trend30); print('S rank',np.corrcoef(x.brk30.fillna(-50).clip(-50,50),x.cost)[0,1])
# 6 worst five of each, on the tape
U["period"]=U.period
D30=U[U.period=='last30']; sets=dict(straight=D30[D30.how=='STRAIGHT'].nsmallest(6,'cost'),dear=D30[(D30.dear_n>=3)&(D30.cost<0)].nsmallest(6,'cost'),gaveback=D30[(D30.peak_bid>=5)&(D30.cost<=0)].nlargest(5,'peak_bid'))
for n,x in sets.items():
    for r in x.itertuples():
        D=tape(r.day); i=int(r.t_in)-D['t0']; q=D['o'][:,D['K'].index(int(r.strike)),0 if r.rr=='CE' else 1]; at=(-60,-30,-15,0,5,10,20,30,60,90,120)
        print(n,r.day,r.tm,r.rr,int(r.strike),'paid',r.ask,'cost',round(r.cost,1),'S',r.S,'trend',r.tr,'brk',round(r.brk30,1),'over60',round(r.over60,1),'f-fw15',round(r.f15-r.fw15,1),'iv_rise',r.iv_rise,r.reason[:20]); print('   bid',[round(float(q[i+a,0]),1) for a in at],'fut',[round(float((D['f'][i+a]-D['f'][i])*r.dir),1) for a in at])
