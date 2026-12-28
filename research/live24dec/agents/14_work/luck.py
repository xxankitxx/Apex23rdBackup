"""Luck test, all books. RULES FIXED BEFORE ANY RESULT WAS SEEN:
result = (exit/entry-1)*100 - 0.51 (the round-trip cost used in research/live23dec/N); day = block; rank needs >=10 trades, >=5 days.
Statistic = mean net % per trade / day-clustered standard error. Copies = same option, entry within 60 s, >80 % of the larger book's
trades on days when both books traded; >=10 trades each there; linked groups. Representative of a group = most trades (then name).
Tests: White (raw mean), Hansen SPA (t, consistent recentring), day resampling 5,000; cross-checks: 5-day runs, whole-day sign flips."""
import pickle,numpy as np,sys
from collections import defaultdict
W='D:/ApexOptions/research/live24dec/agents/14_work/'
COST=float(sys.argv[1]) if len(sys.argv)>1 else .51
B=5000;rng=np.random.default_rng(14)
R=pickle.load(open(W+'rows0.pkl','rb'))+pickle.load(open(W+'rows1.pkl','rb'))
A=1798095808
span=[r for r in R if r['day']=='2026-12-24' and r['t_in']<=A+5 and r['t_out']>=A]
sid=set(map(id,span));raw=len(R);R=[r for r in R if id(r) not in sid]
bad=[r for r in R if not r.get('entry') or r.get('exit') is None];R=[r for r in R if r.get('entry') and r.get('exit') is not None]
print('raw',raw,'cut',len(span),'bad',len(bad),'net_rs rows',sum('net_rs' in r and r['net_rs'] is not None for r in R),
 'ret mismatch',sum(abs(r.get('ret_pct',1e9)-(r['exit']/r['entry']-1)*100)>.05 for r in R),'exit<=0',sum(r['exit']<=0 for r in R))
seen=set();U=[]
for r in R:
    k=(r['book'],r['t_in'],r['strike'],r['rr'])
    if k in seen: continue
    seen.add(k);U.append(r)
print('dupes',len(R)-len(U));R=U
NET=defaultdict(int)
for r in R:
    r['x']=(r['exit']/r['entry']-1)*100-COST
    if r.get('net_rs') is not None and r.get('qty'):
        y=r['net_rs']/(r['entry']*r['qty'])*100;NET[r['book']]+=1;r['gapc']=(r['exit']/r['entry']-1)*100-y;r['x']=y
print('net figure used:',dict(NET),'real cost there: mean %.2f median %.2f'%(np.mean([r['gapc'] for r in R if 'gapc' in r]),np.median([r['gapc'] for r in R if 'gapc' in r])))
def pair(a,b,name):
    T=sorted([dict(r,p=0) for r in R if r['book']==a]+[dict(r,p=1) for r in R if r['book']==b],key=lambda r:(r['t_in'],r['p']))
    o=[];end=0
    for r in T:
        if r['t_in']>=end: o.append(dict(r,book=name));end=r['t_out']
    return o
PAIR=pair('apex_edge','spot_orb45','PAIR')
days=sorted({r['day'] for r in R});di={d:i for i,d in enumerate(days)};D=len(days)
by=defaultdict(list)
for r in R+PAIR: by[r['book']].append(r)
def mats(names):
    S=np.zeros((D,len(names)));N=np.zeros_like(S)
    for j,b in enumerate(names):
        for r in by[b]: S[di[r['day']],j]+=r['x'];N[di[r['day']],j]+=1
    return S,N
allb=sorted(b for b in by if b!='PAIR')
ok=[b for b in allb if len(by[b])>=10 and len({r['day'] for r in by[b]})>=5]
print('sessions',D,days[0],days[-1],'books with a trade',len(allb),'ranked',len(ok),'dropped',len(allb)-len(ok),'trades ranked',sum(len(by[b]) for b in ok))
def stat(S,N):
    n=N.sum(0);m=S.sum(0)/n;g=(N>0).sum(0)
    se=np.sqrt(((S-m*N)**2).sum(0)*g/np.maximum(g-1,1))/n
    return m,se,m/se
S,N=mats(ok);m,se,t=stat(S,N)
# copies
E={b:defaultdict(list) for b in ok}
for b in ok:
    for r in by[b]:E[b][r['day']].append((r['t_in'],r['strike'],r['rr']))
par=list(range(len(ok)))
def f(i):
    while par[i]!=i:i=par[i]
    return i
for i,a in enumerate(ok):
    for j in range(i+1,len(ok)):
        b=ok[j];c=E[a].keys()&E[b].keys();na=sum(len(E[a][d]) for d in c);nb=sum(len(E[b][d]) for d in c)
        if min(na,nb)<10 or min(na,nb)<.8*max(na,nb):continue
        h=0
        for d in c:
            q=list(E[b][d])
            for x in E[a][d]:
                for y in q:
                    if x[1:]==y[1:] and abs(x[0]-y[0])<=60:h+=1;q.remove(y);break
        if h>.8*max(na,nb):par[f(i)]=f(j)
G=defaultdict(list)
for i in range(len(ok)):G[f(i)].append(i)
rep=[max(g,key=lambda i:(len(by[ok[i]]),ok[i])) for g in G.values()]
print('groups',len(G),'sizes',sorted(map(len,G.values()),reverse=True)[:12])
L=np.array([sum(r['x']<=0 for r in by[b]) for b in ok]);gid={i:k for k,g in enumerate(sorted(G.values(),key=len,reverse=True),1) for i in g}
def row(b):
    s,n=mats([b]);mm,ss,tt=stat(s,n);x=np.array([r['x'] for r in by[b]]);ds=s[n>0]
    return f"{b:22s} lost {(x<=0).sum():4d} of {len(x):4d} ({100*(x<=0).mean():3.0f}%) days {len(ds):2d} (losing {(ds<0).sum():2d}) mean {mm[0]:+6.2f}% median {np.median(x):+6.2f} se {ss[0]:5.2f} t {tt[0]:+5.2f} since {min(r['day'] for r in by[b])[5:]}"
o=np.argsort(-t)
with open(W+f'table_{COST}.txt','w') as h:
    h.write('all books, best first by t; g = copy group\n')
    for i in o:h.write(row(ok[i])+f" g{gid[i]}\n")
    h.write('NOT RANKED (under 10 trades or 5 days)\n')
    for b in allb:
        if b not in ok:h.write(row(b)+'\n')
print('books mean>0',(m>0).sum(),'of',len(ok),'| all ranked trades mean %.2f'%(S.sum()/N.sum()),'lost',L.sum(),'| groups reps mean>0',(m[rep]>0).sum(),'| t>2',(t>2).sum(),'t<-2',(t<-2).sum())
for i in o[:20]:print(row(ok[i]),f'g{gid[i]}')
print('bottom');[print(row(ok[i]),f'g{gid[i]}') for i in o[-5:]]
print('top by mean');[print(row(ok[i]),f'g{gid[i]}') for i in np.argsort(-m)[:6]]
print('special')
for b in ['PAIR','apex_edge','spot_orb45','c20_9y','ts_c20_9y','random_entry','noise_brk']:
    if b in by:print(row(b), 'rank',(list(ok[i] for i in o).index(b)+1) if b in ok else '-')
def weights(k,B):
    if k==1:ix=rng.integers(0,D,(B,D))
    else:
        s=rng.integers(0,D,(B,D//k+1));ix=((s[:,:,None]+np.arange(k))%D).reshape(B,-1)[:,:D]
    w=np.zeros((B,D));np.add.at(w,(np.arange(B)[:,None],ix),1);return w
def test(idx,lab):
    s,n=S[:,idx],N[:,idx];mm,ss,tt=stat(s,n);T=tt.max();out=[]
    for k in(1,5):
        w=weights(k,B);nn=w@n;ms=np.where(nn>0,(w@s)/np.maximum(nn,1e-9),mm)
        z=(ms-mm)
        white=(z.max(1)>=mm.max()).mean()
        lo=-np.sqrt(2*np.log(np.log(D)));zc=np.where(tt<lo,mm,0)  # clearly bad books do not count
        spa=(((z+zc)/ss).max(1)>=T).mean();rc=((z/ss).max(1)>=T).mean();exp=(z/ss).max(1).mean()
        out.append(f'k{k}: White {white:.3f} SPA {spa:.3f} studentised White {rc:.3f} luck-t mean {exp:.2f} 95% {np.quantile((z/ss).max(1),.95):.2f}')
    sg=rng.choice([-1.,1.],(B,D));mx=np.empty(B)
    g=(n>0).sum(0);nt=n.sum(0);ssq=s*s;sn=s*n;nsq=(n*n).sum(0)
    mf=sg@s/nt;var=(ssq.sum(0)-2*mf*(sg@sn)+mf**2*nsq)*g/(g-1)/nt**2
    mx=(mf/np.sqrt(np.maximum(var,1e-9))).max(1)
    print(lab,len(idx),'best',ok[idx[int(tt.argmax())]],'t %.2f'%T,'|',' | '.join(out),'| sign flip p %.3f luck-t mean %.2f'%((mx>=T).mean(),mx.mean()))
    return mx.mean(),ss
e,_=test(np.arange(len(ok)),'ALL');e2,_=test(np.array(rep),'GROUP REPS')
b20=np.array([i for i in range(len(ok)) if (N[:,i]>0).sum()>=20]);test(b20,'BOOKS WITH 20+ DAYS (cross-check)')
best=[max(g,key=lambda i:t[i]) for g in G.values()];test(np.array(best),'BEST OF EACH GROUP (chosen after the fact)')
test(np.array([i for i in range(len(ok)) if not ok[i].startswith(('conductor','trial_'))]),'WITHOUT ACCOUNTS')
i=int(t.argmax());print('deflated best',ok[i],'raw %.2f'%m[i],'luck allowance %.2f'%(e*se[i]),'left %.2f'%(m[i]-e*se[i]),'| on reps left %.2f'%(m[i]-e2*se[i]))
s,n=mats(['PAIR','c20_9y']);w=weights(1,B);q=(w@s)/np.maximum(w@n,1e-9)
print('alone, no allowance for choosing: 95% range PAIR',np.round(np.quantile(q[:,0],[.025,.975]),2),'share<=0 %.3f'%(q[:,0]<=0).mean(),'c20_9y',np.round(np.quantile(q[:,1],[.025,.975]),2),'share<=0 %.3f'%(q[:,1]<=0).mean())
def rk(x):return np.argsort(np.argsort(x)).astype(float)
od=np.arange(D)%2==0;fh=np.arange(D)<D//2
for lab,a in(('odd->even',od),('even->odd',~od),('first->second',fh)):
    for nm,idx in(('all',np.arange(len(ok))),('reps',np.array(rep))):
        s1,n1,s2,n2=S[a][:,idx],N[a][:,idx],S[~a][:,idx],N[~a][:,idx]
        k=(n1.sum(0)>=5)&(n2.sum(0)>=5)&((n1>0).sum(0)>=3)&((n2>0).sum(0)>=3)
        x,sx,tx=stat(s1[:,k],n1[:,k]);y,sy,ty=stat(s2[:,k],n2[:,k]);nmz=[ok[j] for j in idx[k]]
        p=np.argsort(-tx);top=p[:10]
        print(f'{lab:13s} {nm:4s} books {k.sum()} rank corr {np.corrcoef(rk(tx),rk(ty))[0,1]:+.2f} (by mean {np.corrcoef(rk(x),rk(y))[0,1]:+.2f}) | winner {nmz[p[0]]} {x[p[0]]:+.2f} -> {y[p[0]]:+.2f} (place {int((ty>ty[p[0]]).sum())+1}) | top10 {x[top].mean():+.2f} -> {y[top].mean():+.2f}, all {x.mean():+.2f} -> {y.mean():+.2f}, bottom10 -> {y[p[-10:]].mean():+.2f}')
        if nm=='all':print('   top10:',' '.join(nmz[j] for j in top))
for b in('PAIR','apex_edge','spot_orb45','edge_gate_trail','c20_9y'):
    s,n=mats([b]);print(b,{l:f'{s[a].sum()/n[a].sum():+.2f}% ({int(n[a].sum())})' for l,a in(('odd',od),('even',~od),('first',fh),('second',~fh))})
print('half boundary',days[D//2])
for b in('PAIR','apex_edge','spot_orb45','c20_9y'):
    x=np.sort([r['x'] for r in by[b]]);s,n=mats([b]);ds=np.sort(s[:,0])
    print(b,'sum of trade % {:.0f}, without best 3 days {:.0f}, without best 5 {:.0f}; best trades'.format(x.sum(),ds[:-3].sum(),ds[:-5].sum()),np.round(x[-5:],0),'last 10 sessions',round(s[-10:].sum(),1),'on',int(n[-10:].sum()))
    print('   group mates:',[ok[j] for j in G[f(ok.index(b))]] if b in ok else '')
a=pair('apex_edge','spot_orb45','z');t24=[r for r in a if r['day']=='2026-12-24'];print('24 Dec pair',[(r['time_in'],round(r['x'],2)) for r in t24])
