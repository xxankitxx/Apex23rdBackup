from g import *
M,T,bk,ac=pickle.load(open(H+'M.pkl','rb')); J=json.load(open(H+'U.json')); U=J['U']; rng=np.random.default_rng(3); R=[]; ROW=[]
odd,even=L30[::2],L30[1::2]; P1=ser(['apex_edge','orb_right']); PT=traded(['apex_edge','orb_right'])
def mets(X,Tr,ds,G,base=None,bT=None):
    A=X.loc[ds].values; B=Tr.loc[ds].values; g=A[:,G].mean(2); t=B[:,G].any(2)     # days x groups
    if base is not None: g=(g*G.shape[1]+base.loc[ds].values[:,None])/(G.shape[1]+1); t=t|bT.loc[ds].values[:,None]
    return dict(money=np.log(np.maximum(1+g/100,.02)).mean(0),lose=((g<=0)&t).sum(0),steady=g.mean(0)/(g.std(0)+1e-9),fresh=g.mean(0),worst=g.min(0))
def order(m,how): return np.lexsort((-m['money'],m['lose'])) if how=='losing days' else np.argsort(-m['money' if how=='money' else 'steady'])
def pct(v,x): return round(100*np.mean(v<x)+50*np.mean(v==x))
def line(m,i): return '%+.1f a day, x%.2f, %d lost days, worst %.0f'%(m['fresh'][i],np.exp(m['money'][i]*m['n']),m['lose'][i],m['worst'][i])
def study(names,k,lab,days=(odd,even),base=None,bT=None,extra=True):
    X,Tr=M[names],T[names]; G=np.array(list(itertools.combinations(range(len(names)),k)))
    al=sorted(days[0]+days[1]); W=[('all',al),('odd',days[0]),('even',days[1]),('early',E16)]; m={}
    for n,ds in W: m[n]=mets(X,Tr,ds,G,base,bT); m[n]['n']=len(ds)
    early_ok=(Tr.loc[E16].sum().values[G]>=4).all(1)
    for how in ('money','losing days','steady'):
        for a,b in (('odd','even'),('even','odd'),('all','early')):
            i=order(m[a],how)[0]; nm='|'.join(names[j] for j in G[i]); top=order(m[a],how)[:max(5,len(G)//100)]
            if b=='early' and not early_ok[i]: R.append(dict(idea=lab,k=k,by=how,chosen_on=a,group=nm,seen=line(m[a],i),unseen='too few early records')); 
            else: R.append(dict(idea=lab,k=k,by=how,chosen_on=a,group=nm,seen=line(m[a],i),unseen=line(m[b],i),better_than_random_money=pct(m[b]['money'],m[b]['money'][i]),fewer_losing_than_random=100-pct(m[b]['lose'],m[b]['lose'][i]),top1pc_money_rank=round(np.mean([pct(m[b]['money'],m[b]['money'][q]) for q in top[:60]])),typical=round(float(np.median(m[b]['fresh'])),1)))
            s=X.iloc[:,G[i]].mean(axis=1) if base is None else (X.iloc[:,G[i]].sum(axis=1)+base)/(k+1)
            for d in ALL: ROW.append((lab,f'k{k} by {how} on {a}',nm,d,round(P1[d],3),round(s[d],3),sum(len(L.legs(x,d)) for x in names if x in nm.split('|'))))
    rk=lambda x,y:round(pd.Series(x).rank().corr(pd.Series(y).rank()),2)
    print(lab,k,'groups',len(G),'| link odd to even: money',rk(m['odd']['money'],m['even']['money']),'losing days',rk(m['odd']['lose'],m['even']['lose']),'steady',rk(m['odd']['steady'],m['even']['steady']),
      '| share of groups with more shared growth than the pair as one account, 30 days: %.2f %%; and no more losing days: %.2f %%'%(100*np.mean(m['all']['money']>np.log(1+P1[al]/100).mean()),100*np.mean((m['all']['money']>np.log(1+P1[al]/100).mean())&(m['all']['lose']<=((P1[al]<=0)&PT[al]).sum()))))
    return G,m
for n,ds in (('all',L30),('odd',odd),('even',even),('early',E16)): g=P1[ds]; print('PAIR one account',n,'%+.1f a day, x%.2f, %d lost days of %d, worst %.0f'%(g.mean(),(1+g/100).prod(),((g<=0)&PT[ds]).sum(),len(ds),g.min()))
for k in (2,3,4): study(U,k,'C')
V=[b for b in U if b not in('apex_edge','orb_right')]
study(V,1,'B pair + one',base=P1,bT=PT)
# lowest correlation partner
for a,b,na in ((odd,even,'odd'),(even,odd,'even'),(L30,E16,'all')):
    c={x:np.corrcoef(M.loc[a,x],P1[a])[0,1] for x in V if M.loc[a,x].mean()>0}; x=min(c,key=c.get); s=(M[x]+P1)/2
    R.append(dict(idea='B pair + one',k=1,by='low corr, positive',chosen_on=na,group=x,seen='corr %.2f, %+.1f a day'%(c[x],s[a].mean()),unseen='%+.1f a day, x%.2f, %d lost days, worst %.0f'%(s[b].mean(),(1+s[b]/100).prod(),(s[b]<=0).sum(),s[b].min())))
    for d in ALL: ROW.append(('B pair + one',f'low corr on {na}',x,d,round(P1[d],3),round(s[d],3),len(L.legs(x,d))))
A=[b for b in ac if sum(1 for d in L30 if d>='2026-11-17' and T.loc[d,b])>=20]; D27=[d for d in L30 if d>='2026-11-17']
for k in (2,3,4): study(A,k,'E accounts',days=(D27[::2],D27[1::2]))
F=[b for b in bk if '_ctl_' not in b and b not in('spot_orb45','straddle_spike','futures_only','random_entry','premium_momentum') and T.loc[L30,b].sum()>=15]
for k in (2,3): study(F,k,'C all 91')
D=pd.DataFrame(R); D.to_csv(H+'search.csv',index=False); pd.set_option('display.width',300,'display.max_colwidth',90,'display.max_rows',200,'display.max_columns',20); print(D.to_string(index=False)); pickle.dump(ROW,open(H+'row3.pkl','wb'))
