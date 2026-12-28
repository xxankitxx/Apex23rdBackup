from lib import *
import glob
s=open('trades.py').read(); exec(s.split("seen=set()")[0].replace("T=T[T.book.isin(FOUR)","T=T[T.book.isin(PAIR)"))
for nm,q in(('PAIR STRAIGHT',T[(T.h=='STRAIGHT')|((T.book=='orb_right')&(T.cost<=0))].nsmallest(6,'cost')),('PAIR DEAR',T[(T.dear==True)&(T.cost<=0)].nsmallest(5,'cost')),('PAIR GAVE BACK',T[T.h.isin(['UP_10','UP_5'])].nsmallest(5,'cost'))): print('==',nm); [show(r) for r in q.itertuples()]
R=mat(FOUR); A=np.array([awake(FOUR,i) for i in range(ND)]); W=adahedge(R,A); p=np.array([dd(tuple(PAIR),d)[0] for d in DAYS]); k=np.array([dd(tuple(FOUR[x] for x in sorted(np.argsort(-W[i])[:2])),DAYS[i]) for i in range(ND)])
for nm,ix in(('last30',I30),('early16',I16)): z=k[ix,0]-p[ix]; print(nm,'top pick day',k[ix,0].mean().round(2),'pair',p[ix].mean().round(2),'better on',(z>0).sum(),'worse on',(z<0).sum(),'without best day',((z.sum()-z.max())/(len(z)-1)).round(2),'lost/trades',k[ix,2].sum(),k[ix,1].sum(),'losing days',(k[ix,0]<0).sum(),'worst day',k[ix,0].min().round(1),'1 lakh carried on',np.prod(1+k[ix,0]/100).round(2),'pair',np.prod(1+p[ix]/100).round(2))
T2,D=pickle.load(open('two.pkl','rb')); X=pd.DataFrame(D).sort_index(); X=X[X.index<'2026-10-17'].fillna(0)
for c in('itm_vw','orb_right','apex_edge'): x=X[c].values; print(c,'two years',x.mean().round(2),boot(x),'without best 3 days',((x.sum()-np.sort(x)[-3:].sum())/len(x)).round(2),'halves',x[:237].mean().round(2),x[237:].mean().round(2),'days traded',(x!=0).sum(),'losing',(x<0).sum())
O=[]
for f in('rules_day.csv','rules_day2.csv','rules_gate_live.csv','rules_gate_two.csv','rules_gate_live5.csv','rules_mirror_live.csv','rules_mirror_two.csv'):
    d=pd.read_csv(f); d['book']=d.book if 'book' in d else 'two-year pool'
    if f=='rules_gate_live.csv': d=d[~d.idea.str.startswith('5')]
    if '_two' in f or f=='rules_day2.csv': d['setting']=d.setting.astype(str)+('' if 'day2' in f else ' (two years)')
    d['changed_trades']=d.get('changed_trades',np.nan); O.append(d['idea setting book day old_day_pct new_day_pct changed_trades'.split()])
O=pd.concat(O); O.to_csv('rules.csv',index=False); print(len(O),O.groupby('idea').setting.nunique().to_dict())
