from lib29 import *
import tools as L, itertools, re
M,Z=load(); M=pd.read_pickle(H+'M30b.pkl'); z,o,n,c,P=[Z[k] for k in 'zoncp']; days=list(Z['days'].astype(str)); keep=~np.isin(days,OUT); F=L.facts(); F=F[F.day.isin(days)]
T={b:[g[g.day==d].sort_values('t_in').cost.values/100 for d in days] for b,g in F.groupby('book')}
def ac(pool): r=L.acct(pool,days); return [np.array([t['cost']/100 for t in r['trades'] if t['day']==d]) for d in days]
T['orb_right']=[np.array([t['cost']/100 for t in L.legs('orb_right',d)]) for d in days]; pr=ac(['apex_edge','orb_right'])
for k in('pair','pair:apex_edge','pair:orb_right','PAIR','apex_edge>orb_right'): T[k]=pr
for k,b in(('S4','m1.5_s0.4'),('S5','m2.0_s0.5'),('NV','m2.0_s0.5_novol'),('FO','futures_only')): T[k]=T[b]
fam={}
for l in open('D:/ApexOptions/research/shadow30/ASSIGN.md',encoding='utf8'):
    m=re.match(r'(\d\d)\. (.*?)(?: \(\d+\))?: ([a-z].*)$',l.strip()) or re.match(r'(\d\d)\. (.*) \(\d+\): (.*)$',l.strip())
    if m and int(m[1])<14: fam[m[1]]=re.match(r'(\d\d)\. (.*) \((\d+)\): (.*)$',l.strip())[4].split()
allb=[b for v in fam.values() for b in v]; ndist={}
def famT(name): 
    bs=allb if name=='ALL' else fam.get(name[:2]); return [b for b in bs if b in T] if bs else None
pd_=lambda v,q:np.array([(np.prod(1+q*x)-1)*100 if len(x) else 0 for x in v]); uniq=F.drop_duplicates(['trade']).groupby('book')
def isfilter(v,i):
    good=tot=0
    for d in np.flatnonzero(np.abs(z[i])>1e-3):
        x=v[d]; k=int(round(c[i,d])); N=len(x)
        if k<=0 or k>N: tot+=1; continue
        from math import comb
        if comb(N,k)>4000: continue
        lx=np.log1p(x); tgt=n[i,d]; tot+=1; q=lx.sum()-np.array([sum(s) for s in itertools.combinations(lx,k)]); good+=np.abs((np.expm1(q))*100-tgt).min()<.06
    return good,tot
E=[];I=[];rows=[];why={}
cand=np.flatnonzero((M.use&(M.chdays>=10)).values)
for i in cand:
    r=M.iloc[i]; dy=P[i]
    if r.ag=='18' and (r.book=='ALL' or r.book[:2].isdigit()):
        if not r.idea.startswith('1-5 refuse'): why[r.ag+' not a refusal']=why.get(r.ag+' not a refusal',0)+1; continue
        bs=famT(r.book); g=F[F.book.isin(bs)&F.day.isin([d for d,k in zip(days,dy) if k])]; N=g.trade.nunique(); p=min(1,c[i].sum()/N)
        def fd(q): a=np.array([pd_(T[b],q) for b in bs]); h=np.array([[len(x)>0 for x in T[b]] for b in bs]); return np.where(dy,(a*h).sum(0)/np.maximum(h.sum(0),1),0)
        base=fd(1); err=np.abs(base-o[i])[dy].mean()
        if err>1: why['18 family old off']=why.get('18 family old off',0)+1
        e=fd(1-p)-base+o[i]*dy
    else:
        if r.book not in T: why['no trades: '+r.book[:20]]=why.get('no trades: '+r.book[:20],0)+1; continue
        v=T[r.book]; base=pd_(v,1); err=np.abs(base-o[i])[dy].mean()
        if err>.6: why['old not the real book '+r.ag]=why.get('old not the real book '+r.ag,0)+1; continue
        g,t=isfilter(v,i)
        if t==0 and re.search('refuse|cap|CAP|BURST|LEAN|AGR|spread|overpaid|trapped|stretched|TICK|WIDE|INDEX',r.idea): g,t=1,1
        if t==0 or g/t<.85: why['not a refusal '+r.ag]=why.get('not a refusal '+r.ag,0)+1; continue
        N=sum(len(x) for x,k in zip(v,dy) if k); p=min(1,c[i].sum()/max(1,N)); e=np.where(dy,pd_(v,1-p),o[i])
    E.append(n[i]-e); I.append(i); rows.append((p,N,(e-o[i]).mean(),err))
print({k:v for k,v in sorted(why.items())}); E=np.array(E); lab=M.iloc[I][K+['chg','chdays','old','new','gain']].reset_index(drop=True); lab[['p_drop','N','blind_gain','err']]=rows; lab['better']=E.mean(1)
print('refusals checked',len(lab),lab.groupby('ag').size().to_dict()); print('avg gain',lab.gain.mean().round(2),'blind',lab.blind_gain.mean().round(2),'left',lab.better.mean().round(2),'| share where rule beats blind',(lab.better>0).mean().round(2),'| p_drop over 60%:',(lab.p_drop>.6).sum())
np.savez_compressed(H+'E.npz',E=E.astype('f4')); lab.to_pickle(H+'E.pkl'); pd.to_pickle(I,H+'Ei.pkl')
for nm,k in(('all',np.ones(30,bool)),('no3',keep)):
    for q,f in(('',lambda x:x),(' capped 10',lambda x:np.clip(x,-10,10))):
        r=test(f(E[:,k]),'REFUSALS AGAINST BLIND DROP '+nm+q,lab); print(r.head(12).drop(columns=['blind_gain','err']).round(3).to_string())
        print('   passing:',r[r.pass10].groupby(['ag','book']).size().to_dict(),'| of these new>0',int((r[r.pass10].new>0).sum()))
own=lab.old>-2; r=test(E[own],'REFUSALS AGAINST BLIND DROP, books not losing over 2 a day',lab[own]); print(r.head(8).round(3).to_string())
