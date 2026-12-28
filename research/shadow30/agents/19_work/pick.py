import sys; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']
import numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore'); pd.set_option('display.width',250)
H='D:/ApexOptions/research/shadow30/agents/19_work/'; M=pd.read_pickle(H+'M.pkl'); z=np.load(H+'Z.npz'); Z,A,new,old=z['Z'],z['A'],z['new'],z['old']; res=pd.read_pickle(H+'res.pkl'); K=['ag','idea','setting','book']
r=res['day gain'] if 'day gain' in res else res['all days']; M['newday']=new.mean(1); M['nodd'],M['neven']=new[:,::2].mean(1),new[:,1::2].mean(1); M['oldday']=old.mean(1)
r=r.merge(M[K+['newday','oldday','odd','even','kind']],on=K); s=r[r.pass10]
print('survivors day gain',len(s),'by agent',s.groupby('ag').size().to_dict(),'by kind',s.kind.value_counts().to_dict()); print('old book lost more than 5 a day in',int((s.oldday<-5).sum()),'| new book average day still negative',int((s.newday<0).sum()))
print(s.groupby('book').size().sort_values(ascending=False).head(25).to_dict())
print('survivors whose changed book has a positive day'); print(s[s.newday>0][K+['chdays','gain','oldday','newday','share','alpha','p','pmax']].round(3).head(40).to_string())
a2=res['without 17 Nov and 8 Dec']; a3=res['a all days']; a4=res['a without 17 Nov and 8 Dec']; 
f=lambda x:set(map(tuple,x[x.pass10][K].values)); both=f(r)&f(a2)&f(a3)&f(a4); print('on all four lists',len(both)); [print('  ',b,round(float(M.set_index(K).newday[b]),1)) for b in both]
# named leads
print('NAMED LEADS'); L=[('07','H','c20_9y + refuse impulse older than 11 min','c20_9y'),('08','9 fx on ordinary days only','as built','c20_9y'),('14','N2_switch','losing','rebuilt_L3'),('10','1 trend','>=20','futures_only'),('10','1 trend','>=20','m2.0_s0.4'),('10','5 exit shape','12/6','futures_only'),('02','I8','40/20','spot_ft_prem10'),('05','2 room','k 1','t28_gap'),('05','6 two together','room1+high2','t28_gap'),('06','1_exit_same_entries','tt8','t28_gap'),('06','1_exit_same_entries','mh15','t28_gap'),('06','6_two_exits','tt8+ts','t28_gap'),('06','0_existing_entry_check','t28_ivfall','t28_gap'),('06','2_swing_rule_fillers','on','t28_fill'),('09','5 CH-RENT','1.5','ch_break'),('09','3 FB-MORE','10 min old','rev_fbreak'),('12','2 longer','1','n06_lead'),('13','8 RUN','20','s01_ctl_cash'),('15','D no late Opening range','pl 0.5','conductor_pl'),('04','A','A2','lvl_trail'),('01','A','full','spot_pb45')]
from luck import test
X=Z; n=30; t=X.mean(1)/np.maximum(X.std(1,ddof=1)/np.sqrt(n),1e-9); M['t']=t; mi=M.set_index(K); u=M.use.values; rng=np.random.default_rng(3); Xs=X[u]; s_=np.maximum(Xs.std(1,ddof=1)/np.sqrt(n),1e-9); Xc=((Xs-Xs.mean(1)[:,None])/s_[:,None]).astype('f4'); mb=np.concatenate([(rng.multinomial(n,[1/n]*n,10000).astype('f4')/n@Xc.T).max(1) for _ in range(3)])
for k in L:
    if k not in mi.index: print('  missing',k); continue
    i=np.flatnonzero((M[K]==list(k)).all(axis=1))[0]; b=rng.multinomial(n,[1/n]*n,40000)/n; p1=((b@(X[i]-X[i].mean()))>=X[i].mean()).mean(); q=M.iloc[i]; print(f"  {' | '.join(k)}: gain {q.gain:+.2f} odd {q.odd:+.2f} even {q.even:+.2f} days {q.chdays} score {t[i]:.2f}; alone {p1:.3f}; best of all this good by luck {np.mean(mb>=t[i]):.2f}")
# pick and check
def pick(nm,a,sel):
    o,e=a[:,::2].mean(1),a[:,1::2].mean(1); rows=[]
    for ag,g in M[sel].groupby('ag'):
        ix=g.index.values; i,j=ix[o[ix].argmax()],ix[e[ix].argmax()]; rows.append((ag,len(ix),f'{M.idea[i][:14]}|{M.setting[i][:18]}|{M.book[i][:18]}',o[i],e[i],np.median(e[ix]),f'{M.idea[j][:14]}|{M.setting[j][:18]}|{M.book[j][:18]}',e[j],o[j],np.median(o[ix])))
    T=pd.DataFrame(rows,columns='ag n odd_pick odd then_even typical_even even_pick even then_odd typical_odd'.split()); print('\nPICK AND CHECK',nm); print(T.round(1).to_string()); p=np.r_[T.odd,T.even]; c=np.r_[T.then_even,T.then_odd]; ty=np.r_[T.typical_even,T.typical_odd]
    print(f'picked avg {p.mean():+.2f} median {np.median(p):+.2f} -> other half avg {c.mean():+.2f} median {np.median(c):+.2f}; positive {int((c>0).sum())} of {len(c)}; typical setting {ty.mean():+.2f}; kept {c.sum()/p.sum():.0%}; correlation odd/even over settings {np.corrcoef(pd.Series(o[sel]).rank(),pd.Series(e[sel]).rank())[0,1]:.2f}')
sel=(M.use&(M.chdays>=10)).values
pick('day gain',Z,sel); pick('beyond trading less',A,sel); pick('average day of the changed book itself',new,sel)
calm=sel&(np.abs(M.oldday)<5).values; pick('day gain, only books that did not lose/gain over 5 a day',Z,calm)
