from luck import *
import bench30 as Q
T=Q.t30()[['day','book','t_in','cost']].sort_values('t_in'); D30=list(days)
R={b:[g[g.day==x].cost.values/100 for x in D30] for b,g in T.groupby('book')}
X=pd.read_pickle(H+'../16_work/X30.pkl').sort_values(['day','i'])
def walk(x):
    out=[];last=(None,-1)
    for dd,i,j,v in zip(x.day,x.i,x.own_j,x.own):
        if dd!=last[0] or i>last[1]: out.append((dd,v/100)); last=(dd,j)
    o=pd.DataFrame(out,columns=['day','v']); return [o[o.day==q].v.values for q in D30]
F={}; 
for f,g in X.groupby('fam'): R['family:'+f]=walk(g); F['family:'+f]=len(g)
filt={'06':('2_','3_','8_','0_existing_entry'),'07':('G','H'),'08':('2 thr','4 thr'),'09':('5 ','6 ','7 '),'10':('1 trend',),'11':('1 spike','3 same','6 bigger'),'12':('1 strong','6 cheap'),'13':('2 STR','3 AGR','6 TR'),'14':('N4',),'15':('G rest',),'16':('A1','D1')}
rows=[];keepi=[];E=[]; miss={}
for k in np.flatnonzero(use):
    r=M.iloc[k]
    if not r.idea.startswith(filt.get(r.ag,('~',))) or r.setting=='rebuild': continue
    if r.book not in R: miss[(r.ag,r.idea,r.book)]=1; continue
    v=R[r.book]; o=np.array([(np.prod(1+x)-1)*100 if len(x) else 0 for x in v]); err=np.abs(o-old.values[k]).mean()
    if err>.6: miss[(r.ag,r.idea,r.book)]=round(err,1); continue
    n=F.get(r.book,sum(map(len,v))); p=min(1,C[k].sum()/n); e=np.array([(np.prod(1+(1-p)*x)-1)*100 if len(x) else 0 for x in v]); E.append(new.values[k]-e); keepi.append(k); rows.append((p,n,(e-o).mean()))
print('filters that could be checked',len(E),'not matched',len(miss),{a:sum(m[0]==a for m in miss) for a in sorted({m[0] for m in miss})})
E=np.array(E); lab=M.iloc[keepi].reset_index(drop=True); lab[['p','n_old','drop_gain']]=rows; lab['excess']=E.mean(1); lab['new_day']=new.values[keepi].mean(1)
print('average: apparent day gain',round(lab.gain.mean(),2),' what random dropping alone gives',round(lab.drop_gain.mean(),2),' left over',round(lab.excess.mean(),2)); s=lab.chdays>=10
keep=~np.isin(days,['2026-11-17','2026-12-08'])
for nm,dy in(('all days',np.ones(30,bool)),('without 17 Nov and 8 Dec',keep)):
    for q,f in(('',lambda x:x),(' capped +/-10',lambda x:np.clip(x,-10,10))):
        Y=E[s][:,dy]; g=test(f(Y),'FILTERS AGAINST DROPPING THE SAME SHARE, '+nm+q,lab[s].reset_index(drop=True)); L=lab[s].reset_index(drop=True); g['excess']=L.excess[g.index]; g['new_day']=L.new_day[g.index]; g['dropped']=L.p[g.index]; print(g.head(12).drop(columns=['share','alpha']).round(3).to_string())
# per trade
def tab(x,v='v'): 
    g=x.groupby('day')[v]; return g.sum().reindex(D30).fillna(0).values,g.size().reindex(D30).fillna(0).values
S=[]
N=pd.read_pickle(H+'../12_work/data/new.pkl').dropna(subset=['cost']).rename(columns={'cost':'v'}); N=N[N.day.isin(D30)]
RR=T.rename(columns={'cost':'v'})
for (i,st,b),g in N[N.idea.str[0]!='0'].groupby(['idea','set','book']):
    m='rebuilt' if b=='NEW_agree' else 'real'; g=g[g['mode']==m]; S.append(('12',i,str(st),b,tab(g[g.rnd==0]),tab(RR[RR.book==b]),tab(g[g.rnd>0])))
del N
O=pd.read_pickle(H+'../13_work/out.pkl').rename(columns={'cost':'v'}); O=O[O.day.isin(D30)]
for (i,st,b),g in O[(O.book!='RANDOM')&(O.setting!='0.048')&(O.idea.str[0]!='Q')].groupby(['idea','setting','book']): S.append(('13',i,st,b,tab(g),tab(RR[RR.book==b]),tab(O[(O.idea==i)&(O.setting==st)&(O.book=='RANDOM')])))
R3=pd.read_pickle(H+'../16_work/R30.pkl')
for f,g in X.groupby('fam'):
    for c in [c for c in X.columns if c[:1]=='E' and c[-2:]!='_j']: S.append(('16',c[:2],c[3:],'family:'+f,tab(g,c),tab(g,'own'),tab(R3,c)))
def infl(a): s_,n_=a; mu=s_.sum()/max(n_.sum(),1); return mu,(s_-mu*n_)/max(n_.mean(),1e-9)
for nm,which in(('NEW RESULT PER TRADE LESS OLD RESULT PER TRADE',5),('NEW RESULT PER TRADE LESS RANDOM ENTRIES UNDER THE SAME RULE',6),('NEW RESULT PER TRADE ABOVE ZERO',0)):
    for dn,dy in(('all days',np.ones(30,bool)),('without 17 Nov and 8 Dec',keep)):
        Y=[];l=[]
        for r in S:
            cut=lambda a:(a[0][dy],a[1][dy]); a=cut(r[4])
            if a[1].sum()<30 or (a[1]>0).sum()<10: continue
            m1,z1=infl(a); m0,z0=(0,0*z1)
            if which:
                c=cut(r[which])
                if c[1].sum()<30: continue
                m0,z0=infl(c)
            Y.append(z1-z0+m1-m0); l.append(r[:4]+(int(a[1].sum()),(a[1]>0).sum(),m1-m0,m1,m0))
        lb=pd.DataFrame(l,columns=K+['chg','chdays','gain','share','alpha']); g=test(np.array(Y),nm+', '+dn,lb); print(g.head(8).rename(columns={'chg':'trades','share':'new','alpha':'against'}).round(3).to_string())
