"""R1: an option limit on every book that has none. Entries fixed, the book's own exit stands unless the limit comes first."""
import sys,re,warnings;warnings.simplefilter('ignore');sys.path.insert(0,'D:/ApexOptions/research/books25dec');import bench as B,numpy as np,pandas as pd
R=pd.read_pickle('rec.pkl');R=R[R.day.isin(B.days())&R.t_out.notna()].copy()
b=R.book
def fam(x):
    if x in('spot_pb45','spot_pb45_r002'): return 'A spot_pb45'
    if x in('spot_dual','spot_dual_rg','spot_dual_lvl','edge_gate_only'): return 'B spot_dual x4'
    if x in('spot_dc12_t12','spot_dc12_t12_first','spot_dc12_t12_1130','spot_dc12_t12_nolock','spot_dc12_t12_r002','spot_dc12_t12_first_r003'): return 'C 12-min breakout x6'
    if x.startswith('fade_switch'): return 'D fade_switch x2'
    if x=='random_entry': return 'Z random_entry'
    if x=='premium_momentum': return 'F premium_momentum'
    if re.match(r'n0|s0',x): return 'E signal books (future 12/10) x13'
    if re.match(r'm\d|gap|straddle|futures_only',x): return 'G domino books (future 12)'
R['fam']=b.map(fam);R=R[R.fam.notna()].copy();R['ti']=R.t_in.round();R['to']=R.t_out.round();R['net']=R.ret_pct-.51;o=[]
for d,g in R.groupby('day'):
    D=B.day(d)
    for r in g.itertuples():
        k=D.ix.get(r.key);i=D.sec(r.t_in);j=D.sec(r.t_out)
        if k is None or not 60<i<B.N-200 or j<=i or j>B.N-15: continue
        P=(D.ltp[k][i+1:j+1]/r.entry-1)*100;A=(D.bid[k][i+1:j+3]/r.entry-1)*100;q=dict(ix=r.Index,own=r.ret_pct-.51,best=np.nanmax(A))
        for L in (10,15,20):
            z=np.flatnonzero(P<=-L)
            if len(z) and z[0]+1<len(P): t=int(z[0])+1;q['l%d'%L]=P[t]-.51;q['b%d'%L]=A[t]-.51;q['t%d'%L]=t
            else: q['l%d'%L]=q['b%d'%L]=r.ret_pct-.51
        # same limit placed at a random moment of the held time (comparison): sold at a random second
        o.append(q)
R=R.join(pd.DataFrame(o).set_index('ix'),how='inner');R['exp']=R.dte_in==0;R.to_pickle('r1.pkl');dl=sorted(B.days());odd=set(dl[::2]);pd.set_option('display.width',260)
def tab(x,L):
    c=x['l%d'%L];h=(c-x.own).abs()>1e-9;g=(c-x.own)
    byday=g.groupby(x.day).sum();return dict(L=L,trades=len(x),days=x.day.nunique(),own=x.own.mean(),new=c.mean(),lost0=(x.own<=0).sum(),lost1=(c<=0).sum(),hit=h.sum(),losers_helped=((g>0)&(x.own<=0)).sum(),losers_hurt=((g<0)&(x.own<=0)).sum(),winners_killed=(h&(x.own>0)).sum(),saved=g[g>0].sum(),cost=g[g<0].sum(),gain=g.sum(),odd=g[x.day.isin(odd)].sum(),even=g[~x.day.isin(odd)].sum(),dup=(byday>0).sum(),ddn=(byday<0).sum(),bidgain=(x['b%d'%L]-x.own).sum(),worst0=x.own.min(),worst1=c.min(),u12=(x.own<-12).sum(),u12c=(x.own[x.own<-12]+12).sum())
o=[]
for n,g in R.groupby('fam'):
    g=g.drop_duplicates(['day','key','ti','to'])
    for L in(10,15,20): o.append(dict(fam=n,**tab(g,L)))
print('DISTINCT, family');print(pd.DataFrame(o).round(2).to_string());o=[]
for n,g in R.groupby('book'): o.append(dict(book=n,**tab(g,10)))
print('BY BOOK -10');print(pd.DataFrame(o).round(2).to_string())
for e in(True,False):
    print('expiry',e);print(pd.DataFrame([dict(fam=n,**tab(g[g.exp==e].drop_duplicates(['day','key','ti','to']),10)) for n,g in R.groupby('fam') if (g.exp==e).any()]).round(2).to_string())
g=R[R.fam.str[0].isin(['A','B'])].drop_duplicates(['day','key','ti','to']).sort_values('own');print(g.head(25)[['day','book','key','entry','best','own','l10','b10','reason']].round(1).to_string());g=g[(g.l10<g.own-.01)].sort_values('own',ascending=False);print(g.head(15)[['day','book','key','entry','best','own','l10','reason']].round(1).to_string())
