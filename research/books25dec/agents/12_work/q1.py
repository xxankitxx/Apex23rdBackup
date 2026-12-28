import sys,re,warnings;warnings.simplefilter('ignore');sys.path.insert(0,'D:/ApexOptions/research/books25dec');import bench as B,numpy as np,pandas as pd
R=pd.read_pickle('rec.pkl');R=R[R.day.isin(B.days())&R.t_out.notna()&~R.book.str.startswith(('conductor','trial_'))].copy()
def lim(r):
    s=str(r.reason)
    m=re.search(r'hard stop -(\d+)',s)
    if m: return float(m[1]),'last'
    if s.startswith('STOP (filler'): return 7.,'last'
    if s.startswith('STOP (premium)'): return 5.,'bid'
    if s.startswith('STOP (premium -'): return 10.,'last'
    if 'COUNCIL SL' in s: return (13. if 'rev_fb' in r.book else 10. if 'summit_turn' in r.book else 15.),'bid'
    if 'MEMORY BREAK stop' in s: return 10.,'bid'
    return None,None
x=[lim(r) for r in R.itertuples()];R['lim']=[a for a,_ in x];R['basis']=[b for _,b in x];S=R[R.lim.notna()].copy()
print('rows',len(S)); S['ti']=S.t_in.round();S['to']=S.t_out.round(); S=S.sort_values('book').drop_duplicates(['day','key','ti','to','lim']); print('distinct',len(S),'days',S.day.nunique())
S['fam']=np.where(S.book.isin(['apex_edge','edge_bracket_only']),'Pullback (last -10)',np.where(S.book.str.startswith('spot_orb'),'Opening range (last -10/-20)',np.where(S.lim==7,'fillers (last -7)',np.where(S.lim==5,'forecast books (bid -5)',np.where(S.basis=='bid','Leader and other council (bid -15)','t28/lvl_trail/breakout (last -10)')))))
o=[]
for d,g in S.groupby('day'):
    D=B.day(d)
    for r in g.itertuples():
        k=D.ix.get(r.key); i=D.sec(r.t_in); j=D.sec(r.t_out); dl=r.exit_fill_delay_s if r.exit_fill_delay_s==r.exit_fill_delay_s and r.exit_fill_delay_s else 0
        if k is None or j>=B.N-15: continue
        P=(D.bid if r.basis=='bid' else D.ltp)[k]; L=r.entry*(1-r.lim/100); z=np.flatnonzero(P[i+1:j+1]<=L); c=i+1+int(z[0]) if len(z) else np.nan
        pc=lambda p:(p/r.entry-1)*100
        q=dict(ix=r.Index,cross=c-j if c==c else np.nan,p_prev=pc(P[c-1]) if c==c else np.nan,p_cross=pc(P[c]) if c==c else np.nan,ltp_cross=pc(D.ltp[k][c]) if c==c else np.nan,trig=pc(r.exit_trigger_px) if r.exit_trigger_px else np.nan,fill=pc(r.exit),bid=pc(r.exit_bid) if r.exit_bid else np.nan,delay=dl,
            trig_s=(D.sec(r.t_out-dl)-c) if c==c else np.nan, sprd=(D.ask[k][j]/D.bid[k][j]-1)*100, age=D.age[k][i:j+1].max())
        for n in (1,2,3,5,10,30): q['aft%d'%n]=pc(np.nanmax(P[(c if c==c else j)+1:(c if c==c else j)+1+n])); 
        o.append(q)
Q=S.drop(columns='fill').join(pd.DataFrame(o).set_index('ix'),how='inner');Q['exp']=Q.dte_in==0;Q.to_pickle('stops.pkl')
Q['over']=-Q.fill-Q.lim;Q['over_bid']=-Q.bid-Q.lim
Q['gap']=-Q.p_cross-Q.lim; Q['lb']=np.where(Q.basis=='bid',Q.ltp_cross-Q.p_cross,0); Q['notice']=np.where(Q.basis=='bid',Q.ltp_cross,Q.p_cross)-Q.trig; Q['wait']=Q.trig-Q.fill; Q['paper']=Q.fill-Q.bid
c=['over','over_bid','gap','notice','wait','paper']
f=lambda g:pd.Series(dict(n=len(g),days=g.day.nunique(),**{k:g[k].mean() for k in c},over_med=g.over.median(),p90=g.over.quantile(.9),gt2=(g.over>2).sum(),delay=g.delay.median(),no_cross=g.cross.isna().sum(),trig_s=g.trig_s.median()))
pd.set_option('display.width',250)
print(Q.groupby('fam').apply(f).round(2).to_string());print(Q.groupby(['fam','exp']).apply(f).round(2).to_string());print(Q.groupby(pd.cut(Q.delay,[-1,.5,1,2,3,5,20])).apply(f).round(2).to_string());print(Q.groupby(pd.cut(Q.entry,[0,30,60,100,150,1000])).apply(f).round(2).to_string());print(f(Q).round(2).to_string())
w=Q.sort_values('over',ascending=False).head(25);print(w[['day','book','key','entry','t_out','lim','p_prev','p_cross','trig','fill','bid','delay','trig_s','cross','gap','notice','wait','paper','aft10','aft30']].round(2).to_string())
