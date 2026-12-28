import sys,json,numpy as np,pandas as pd; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L
import warnings; warnings.filterwarnings("ignore")
F=L.facts(); bad=F.book.str.startswith('spot_orb45')&F.day.isin(['2026-11-25','2026-12-01','2026-12-08','2026-12-10'])
F=F[~F.book.str.match(r'conductor|trial_')&~bad]
print('distinct trades incl practice accounts',L.facts().trade.nunique(),'trading books',F.trade.nunique())
F=F.assign(re=F.book=='random_entry',k=F.t_in.round(2)).sort_values(['re','book']); books=F.groupby('trade').book.agg('|'.join)
R=F.drop_duplicates('trade').copy(); R['books']=R.trade.map(books)
SKIP=('v','norm_days','reconnects','gap_s_today','gaps_today','resp_fit60_n','resp_clean_s','v5_missing','save_','eng_','lin_','chain_age','feed_state')
want={(a,b,c):i for i,(a,b,c) in enumerate(zip(R.day,R.book,R.k))}; P=[]; got=0
for d in L.ALL:
    rows=[]; idx=[]
    b=json.loads(open(f'D:/ApexOptions/data/paper/{d}.json','rb').read()); b=b.get('books',b)
    for k,x in b.items():
        if not isinstance(x,dict): continue
        for t in x.get('trades',[]):
            if not t.get('t_in'): continue
            i=want.get((d,k,round(t['t_in'],2)))
            if i is None: continue
            o={}
            for p,src in (('s',t.get('signal_trig') or t.get('signal')),('e',t.get('edge_trig') or t.get('edge_in')),('w',t.get('weather_trig'))):
                for a,v in (src or {}).items():
                    if p=='w' and (a in SKIP or a.startswith(('save_','eng_','lin_','e_'))): continue
                    if isinstance(v,(bool,int,float)): o[p+'.'+a]=float(v)
                    elif isinstance(v,str): o[p+'.'+a]=v
            s=t.get('sr_in') or {}
            for a in ('room_up_pct','room_dn_pct'):
                if isinstance(s.get(a),(int,float)): o['sr.'+a]=float(s[a])
            rows.append(o); idx.append(i); t.clear()
    del b; x=None; got+=len(idx); p=pd.DataFrame(rows,index=idx); del rows
    for c in list(p):
        if p[c].dtype!=object and not str(p[c].dtype).startswith('str'): p[c]=p[c].astype('float32')
        else:
            v=p[c]; m=v.map(lambda z:isinstance(z,str)); p['#'+c]=v.where(m).astype('category'); p[c]=pd.to_numeric(v.where(~m),errors='coerce').astype('float32')
    P.append(p)
print('no record',len(R)-got); C=sorted({c for p in P for c in p}); num=[c for c in C if c[0]!='#']
out={c:np.full(len(R),np.nan,'float32') for c in num}
for p in P:
    for c in p:
        if c[0]!='#': out[c][p.index]=p[c].values
for c in C:
    if c[0]!='#' or 'lin_' in c: continue
    v=np.full(len(R),None,object)
    for p in P:
        if c in p: v[p.index]=p[c].astype(object).values
    v=pd.Series(v); n=v.value_counts()
    for z in n.index[n>300][:8]: out[f'{c[1:]}={z}']=np.where(v.isna(),np.nan,(v==z)).astype('float32')
del P; X=pd.DataFrame(out)
T=['delta','dte','minute','prem30','prem60','prem120','prem300','vs_avg10','pos10','nifty60','slip_pct','spread_pct','over_mid_pct','iv_rise','iv_in','entry','fill_delay']
for c in T: X['t.'+c]=pd.to_numeric(R[c],errors='coerce').values
X['t.ce']=(R.rr=='CE').values.astype(float); X['t.nifty60_with']=X['t.nifty60']*np.where(X['t.ce']>0,1,-1); X['t.absdelta']=X['t.delta'].abs()
X=X.astype('float32'); X=X.loc[:,X.nunique()>1]
M=R[['trade','day','book','books','rr','strike','expiry','t_in','t_out','cost','how','peak_bid','re','period']].reset_index(drop=True)
# uniform exit +20/-10/30 min, on the tape
Y=[]; 
for d,g in M.groupby('day'):
    D=L.B.day(d)
    for i,r in zip(g.index,g.itertuples()):
        k=D.ix.get(L.B.key(r)); a=D.sec(r.t_in)
        if k is None or a<0 or not D.ask[k,a]>0: continue
        e=min(a+1800,D.N-3 if hasattr(D,'N') else L.B.N-3,(15*60+25-540)*60)
        if e<=a: continue
        p=D.bid[k,a+1:e+1]; q=(p/D.ask[k,a]-1)*100; hit=np.flatnonzero((p>0)&((q>=20)|(q<=-10))); s=a+1+(hit[0] if len(hit) else len(q)-1)+1
        while s<L.B.N-1 and not D.bid[k,s]>0: s+=1
        Y.append((i,(D.bid[k,s]/D.ask[k,a]-1)*100-.3))
M['same']=pd.Series(dict(Y)); print('same-exit missing',M.same.isna().mean(),M.same.describe().round(2).to_dict())
o=np.lexsort((M.t_in,M.day)); M=M.iloc[o].reset_index(drop=True); X=X.iloc[o].reset_index(drop=True)
M.to_pickle('M.pkl'); X.to_pickle('X.pkl'); print(M.shape,X.shape,'wide',sum(c.startswith('w.') for c in X)); print(M.groupby('period').agg(n=('cost','size'),lost=('cost',lambda v:(v<=0).sum()),avg=('cost','mean')))
print('random_entry rows',M.re.sum()); print([c for c in X if not c.startswith('w.')])
