import sys; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']
import bench30 as Q,bench as B,numpy as np,pandas as pd,re,pickle,gc
BK='s01_transmit s01_ctl_cash s01_ctl_sfut s03_recruit p02_clock p02_top1 p02_ctl_mom p05_adaptive'.split(); SB=BK[:4]
ALL=pd.concat([Q.early(),Q.t30()]); ALL=ALL[ALL.book.isin(BK+['random_entry'])].copy()
rec=pd.read_pickle('rec.pkl')[['day','book','t_in','why']]; ALL=ALL.drop(columns='why').merge(rec,on=['day','book','t_in'],how='left')
def stren(r):
    w=r.why if isinstance(r.why,str) else ''
    try:
        if r.book=='s01_transmit': return abs(float(re.search(r's: ([+-][\d.]+) pts not',w)[1]))
        if r.book=='s03_recruit':
            a=[float(x) for x in re.findall(r'[+-]\d\.\d\d',w)]; return abs(a[3]-a[0])
        if r.book in SB: return abs(float(re.search(r'basket ([+-][\d.]+)',w)[1]))
        if r.book=='p02_ctl_mom': return abs(float(re.search(r'move ([+-][\d.]+)',w)[1]))
        if r.book!='random_entry': return float(re.search(r'edge ([+-][\d.]+)',w)[1])
    except (TypeError,IndexError): return np.nan
ALL['strn']=[stren(r) for r in ALL.itertuples()]; print('strength read',ALL[ALL.book!='random_entry'].groupby('book').strn.apply(lambda v:v.notna().mean()).round(3).to_dict())
ALL['side']=np.where(ALL.rr=='CE',1,-1); ALL['grp']=ALL.book.map(lambda b:'S' if b in SB else 'M' if b=='p02_ctl_mom' else 'R' if b=='random_entry' else 'F'); ALL=ALL.sort_values('t_in').reset_index(drop=True)
print(ALL[(ALL.book=='s03_recruit')&ALL.strn.isna()][['day','why','cost']].head(4).to_string())
rng=np.random.default_rng(13); FC=pd.read_pickle('fc.pkl'); FC=FC[(FC.role=='sample')&(FC.tag.astype(object)=='exe')]; FC=FC.assign(day=FC.day.astype(str),inst=FC.inst.astype(str))
OUT=[]   # idea,setting,book,day,t_in,t_out,cost,mid,peak_bid,ref index
LAST=(15*60+25-540)*60
def add(D,idea,st,bk,k,i,j,why=''):
    s=min(j+1,B.N-2)
    while s<B.N-1 and not D.bid[k,s]>0: s+=1
    a,b=D.ask[k,i],D.bid[k,s]; pk=np.nanmax(D.bid[k,i:s+1])
    OUT.append((idea,st,bk,D.day,i+D.base,s+D.base,(b/a-1)*100-B.FEES,((D.bid[k,s]+D.ask[k,s])/(D.bid[k,i]+a)-1)*100,(pk/a-1)*100)); return s
def first(m,dflt):
    h=np.flatnonzero(m); return h[0] if len(h) else dflt
def hold(D,k,i,n):
    e=min(i+n,LAST); w=D.bid[k,i+1:e+1]; return i+1+first(w<=D.ask[k,i]*.85,len(w)-1) if len(w) else i+1
def run(D,k,i,sd,tp):
    e=min(i+600,LAST); m=(D.spot[i+1:e+1]-D.spot[i])*sd; return i+1+first((m>=tp)|(m<=-10),len(m)-1) if len(m) else i+1
def own(D,k,i,sd,H):   # the controls' own bracket on the index, 12/10/H
    e=min(i+H,LAST); m=(D.spot[i+1:e+1]-D.spot[i])*sd; return i+1+first((m>=12)|(m<=-10),len(m)-1) if len(m) else i+1
def pm5(D,k,i):
    e=min(i+300,LAST); x=D.bid[k,i+1:e+1]/D.ask[k,i]-1; return i+1+first((x>=.05)|(x<=-.05),len(x)-1) if len(x) else i+1
def seq(D,idea,st,bk,ents,ex):
    free=-1
    for i,k,sd in ents:
        if i<=free or i>=LAST-5 or not D.ask[k,i]>0: continue
        free=add(D,idea,st,bk,k,i,ex(k,i,sd))
for day in B.days():
    g=ALL[ALL.day==day]
    D=B.day(day); E={b:[(D.sec(r.t_in),D.ix[B.key(r)],r.side) for r in g[g.book==b].itertuples() if B.key(r) in D.ix] for b in BK+['random_entry']}
    # random pool: 40 times, side by coin, the contract nearest the money among those recorded
    exp=min(k.split('|')[2] for k in D.keys if '|OPT|' in k); C={}
    for k in D.keys:
        p=k.split('|')
        if len(p)==5 and p[2]==exp: C.setdefault(p[4],[]).append((float(p[3]),D.ix[k]))
    RP=[]
    for i in np.sort(rng.integers(20*60+900,LAST-1800,40)):
        sd=int(rng.choice([1,-1])); c=C.get('CE' if sd>0 else 'PE') or []; c=[x for x in c if D.ask[x[1],i]>0 and D.bid[x[1],i]>0]
        if c and D.spot[i]>0: x=min(c,key=lambda x:abs(x[0]-D.spot[i])); RP.append((int(i),x[1],sd)) if abs(x[0]-D.spot[i])<=100 else None
    E['RANDOM']=RP
    for b in BK+['RANDOM']:
        for m in(5,15,30): seq(D,'1 HOLD',f'{m}min',b,E[b],lambda k,i,sd:hold(D,k,i,m*60))
        if b in SB+['RANDOM']:
            for tp in(20,30,1e9): seq(D,'8 RUN','none' if tp>99 else str(tp),b,E[b],lambda k,i,sd:run(D,k,i,sd,tp))
            seq(D,'Q3 same exit 12/10','120s',b,E[b],lambda k,i,sd:own(D,k,i,sd,120))
        if b in('s01_transmit','s03_recruit','RANDOM'):
            H=120 if b=='s01_transmit' else 300
            for p in(3,5,8):
                en=[]
                for i,k,sd in E[b]:
                    if i<1 or i>LAST-70: continue
                    m=(D.spot[i+1:i+61]-D.spot[i])*sd; h=first(m>=p,-1)
                    if h>=0: en.append((i+2+h,k,sd))
                seq(D,'7 CONFIRM',f'{p}pt',b,sorted(en),lambda k,i,sd:own(D,k,i,sd,H))
    # forecast sampler
    f=FC[FC.day==day]
    if len(f):
        K={}
        for k in D.keys:
            p=k.split('|')
            if len(p)==5 and p[2]==exp: K[p[3]+'|'+p[4]]=D.ix[k]
        f=f.assign(sec=(f.t-D.base).round().astype(int),sd=np.where(f.inst.str[-2:]=='CE',1,-1)).sort_values('sec')
        def ents(score,line,side=None):
            q=f.assign(sc=score); q=q[q.sc.notna()]; b=q.loc[q.groupby('sec').sc.idxmax()]; out=[]; armed=True; last=-99
            for r in b.itertuples():
                if r.sc<line: armed=True; continue
                if not armed or r.sec-last<60: continue
                armed=False; last=r.sec
                if r.inst in K and r.sec+1<LAST: out.append((r.sec+1,K[r.inst],r.sd))
            return out
        ex=lambda k,i,sd:pm5(D,k,i)
        for l in(.048,.08,.10,.15): seq(D,'5 FLOOR',f'{l:.3f}' if l<.05 else f'{l:.2f}','p02_clock',ents(f.edge,l),ex)
        for M in(10,30,60):
            sc=[]
            for sd,v in f.groupby('sd'):
                s=pd.Series(v.edge.values,index=pd.to_datetime(v.sec.values,unit='s')); a=s.rolling(f'{M}min',closed='left').mean(); c=s.rolling(f'{M}min',closed='left').count(); z=(s-a).where(c>=M*2); sc.append(pd.Series(z.values,index=v.index))
            seq(D,'4 SIDE',f'{M}min','p02_clock',ents(pd.concat(sc).reindex(f.index),.048),ex)
    if len(RP): seq(D,'Q pm5','5/5','RANDOM',RP,lambda k,i,sd:pm5(D,k,i))
    # facts for filters on recorded trades
    for r in g.itertuples():
        i=D.sec(r.t_in)
        for m in(5,15,30): ALL.at[r.Index,f'tr{m}']=(D.spot[i]-D.spot[i-m*60])*r.side if i-m*60>=900 else np.nan
        q=g[(g.t_in<r.t_in)&(g.side==r.side)&(g.grp!=r.grp)&(g.grp!='R')].t_in; ALL.at[r.Index,'ago']=r.t_in-q.max() if len(q) else 1e9
    gc.collect()
o=pd.DataFrame(OUT,columns='idea setting book day t_in t_out cost mid peak_bid'.split()); o.to_pickle('out.pkl'); ALL.to_pickle('ALL.pkl'); print(len(o)); print(o[o.day.isin(Q.L30)].groupby(['idea','book','setting'])[['cost','mid']].agg(['size','mean']).round(2).to_string())
