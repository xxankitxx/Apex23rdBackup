import sys,json,os; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L,numpy as np,pandas as pd
W='D:/ApexOptions/research/loss30/agents/01_work/'; R=pd.read_pickle(W+'real.pkl'); R['ex']=R.ep_type=='SPOT-RETEST'
def load(s):
    o=[]; J=[json.loads(l) for l in open(W+f'out_{s}.jsonl')] if os.path.exists(W+f'out_{s}.jsonl') else []; J=[j for j in J if 'old' in j]
    for j in J:
        for b,T in j['old'].items():
            for t in T: o.append(dict(day=j['day'],book=b,ex=j['exp'] and b!='spot_pb45',cost=t['net'],t_in=t['i'],**{k:v for k,v in t.items() if k not in('i','net')}))
    return J,pd.DataFrame(o)
JR,SR=load('rec'); JH,SH=load('hist')
I={}
for x in(-3,0,3): I['A',f'dearer than {x}%']=lambda T,x=x:~T.ex&(T.dear_lvl>x)
I['B','not day extreme']=lambda T:~T.ex&(T.dayext==False)
for x in(2,3): I['B',f'leg {x}+']=lambda T,x=x:~T.ex&(T.leg>=x)
for x in(1,2,3): I['D',f'ratio>{x}']=lambda T,x=x:~T.ex&(T.ratio>x)
for x in(.6,.8,1.): I['F',f'stop/origin<{x}']=lambda T,x=x:~T.ex&(T.stop_ratio<x)
for x in(10,15,20): I['G',f'pull>{x}min']=lambda T,x=x:~T.ex&(T.pul>x)
for x in(5,10,15): I['I',f'rise60>{x}%']=lambda T,x=x:T.ex&(T.prem60>x)
rows=[]; rg=np.random.default_rng(3)
def dayr(T,days): return T.sort_values('t_in').groupby('day').cost.apply(lambda v:((1+v/100).prod()-1)*100).reindex(days).fillna(0)
def stat(T,m,days,el):
    a=dayr(T,days); b=dayr(T[~m],days); z=(b-a).values; n=int(m.sum()); x=T.cost[m]; E=T.index[el]
    D=[]
    lr=np.log1p(T.cost.values/100); dc={d:i for i,d in enumerate(days)}; di=T.day.map(dc).values; base=np.bincount(di,lr,len(days)); pos=np.flatnonzero(el.values)
    for _ in range(400):
        q=rg.choice(pos,n,replace=False); w=base-np.bincount(di[q],lr[q],len(days)); D.append((np.expm1(w)*100).mean())
    return dict(ref=n,days=T.day[m].nunique(),losers=int((x<=0).sum()),winners=int((x>0).sum()),ref_avg=round(x.mean(),2) if n else None,kept_avg=round(T.cost[~m].mean(),2),day=round(z.mean(),2),odd=round(z[::2].mean(),2),even=round(z[1::2].mean(),2),nobest=round((z.sum()-z.max())/(len(z)-1),2),rand=round(100*np.mean(np.array(D)>=b.mean())))
def go(nm,S,days,books=('apex_edge','edge_bracket_only','spot_pb45')):
    print('\n##',nm,len(days),'days')
    for b in books:
        T=S[S.book==b].reset_index(drop=True); T=T[T.day.isin(days)].reset_index(drop=True)
        if not len(T): continue
        print(b,'trades',len(T),'lost',int((T.cost<=0).sum()),'avg',round(T.cost.mean(),2),'pullbacks',int((~T.ex.astype(bool)).sum()),round(T.cost[~T.ex.astype(bool)].mean(),2),'expiry breakouts',round(T.cost[T.ex.astype(bool)].mean(),2))
        T['ex']=T.ex.astype(bool)
        for (i,s),f in I.items():
            if i=='I' and b=='spot_pb45': continue
            m=f(T).astype(bool); print(' ',i,s,stat(T,m,days,T.ex if i=='I' else ~T.ex))
            if nm=='REAL last30':
                a,c=dayr(T,days),dayr(T[~m],days); n=T[m].groupby('day').size()
                for d in days: rows.append((i,s,b,d,round(a[d],2),round(c[d],2),int(n.get(d,0))))
go('REAL last30',R,L.L30); go('REAL early16',R,L.E16)
if len(SR): go('SIM rec last30',SR,[d for d in L.L30 if d in {j['day'] for j in JR}],('apex_edge',))
if len(SH): go('TWO YEARS',SH,sorted(j['day'] for j in JH))
def seq(T):
    fr=-1;o=[]
    for t in sorted(T,key=lambda x:x[0]):
        if t[0]>=fr: o.append(t); fr=t[1]
    return o
def dr(o): return ((np.prod([1+t[4]/100 for t in o]) if o else 1)-1)*100
def CE(nm,J):
    print('\n## C and E',nm,len(J))
    for b in('apex_edge','edge_bracket_only'):
        for i,ss in(('C',('30','60','120')),('E',('0.5','0.4','0.25'))):
            for s in ss:
                z=[];lo=hi=0;add=[];miss=[];both=[]
                for j in J:
                    old=[[t['i'],t['u'],t['rr'],t['K'],t['net']] for t in j['old'][b]]; a=dr(old)
                    if j['exp']: new=old
                    elif i=='C':
                        x=j['C'][b][s]; cov={n for n,_ in x}; new=seq([o for n,o in enumerate(old) if n not in cov]+[y for _,y in x if y]); miss+=[old[n][4] for n,y in x if y is None]; both+=[(old[n][4],y[4]) for n,y in x if y]
                    else:
                        x=[y for y in j['E'][b][s] if not any(y[0]<o[1] and y[0]>=o[0] for o in old)]; new=seq(old+x); add+=[y[4] for y in new if y in x]
                    c=dr(new); z.append(c-a)
                    if nm=='last30': rows.append((i,s,b,j['day'],round(a,2),round(c,2),sum(1 for y in new if y not in old)+sum(1 for o in old if o not in new)))
                z=np.array(z); q=np.array([z[rg.integers(0,len(z),len(z))].mean() for _ in range(2000)])
                print(b,i,s,'day %.2f odd %.2f even %.2f nobest %.2f range %.2f %.2f'%(z.mean(),z[::2].mean(),z[1::2].mean(),(z.sum()-z.max())/(len(z)-1),*np.percentile(q,[5,95])),end=' | ')
                if i=='C':
                    B=np.array(both); m=np.array(miss); print('not bought',len(m),'lost',(m<=0).sum(),'avg',m.mean().round(2),'| bought later',len(B),'old',B[:,0].mean().round(2),'new',B[:,1].mean().round(2),'losers',(B[:,0]<=0).sum(),'->',(B[:,1]<=0).sum())
                else: x=np.array(add); print('added',len(x),'lost',(x<=0).sum(),'avg',x.mean().round(2) if len(x) else 0)
        x=[y[4] for j in J if not j['exp'] for y in j['EC'][b]]; w=[y[4] for j in J if not j['exp'] for y in j['CC'][b]]; o=[t['net'] for j in J if not j['exp'] for t in j['old'][b]]
        print(b,'control random time same side',len(x),np.mean(x).round(2),'lost %.0f%%'%(100*np.mean(np.array(x)<=0)),'| control random wait 30-300 s',len(w),np.mean(w).round(2),'| old non-expiry',len(o),np.mean(o).round(2))
CE('last30',[j for j in JR if j['day'] in L.L30]); CE('early16',[j for j in JR if j['day'] in L.E16])
if JH: CE('two years',sorted(JH,key=lambda j:j['day']))
pd.DataFrame(rows,columns='idea setting book day old_day_pct new_day_pct changed_trades'.split()).to_csv(W+'rules.csv',index=False)
