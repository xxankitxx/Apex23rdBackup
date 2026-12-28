"""Six-book table, 195H for all 170 books, the distinct counts, and the comparison with docs/192 and docs/193."""
import hdr, glob, numpy as np, pandas as pd
T=pd.read_pickle('T.pkl.gz'); 
for c in ('day','book','key'): T[c]=T[c].astype(str)
P=pd.concat([pd.read_pickle(f) for f in sorted(glob.glob('paths_*.pkl.gz'))]); assert P.index.is_unique and len(P)==len(T),(len(P),len(T))
D=T.join(P); D.to_pickle('D.pkl.gz',compression={'method':'gzip','compresslevel':1})
seen=D.st=='seen'; flag=D.gap=='True'
bad={'engine gap mark':flag,'price at buy off by over 1 %':~(D['align'].abs()<=1),'too few quotes':~(D.share>=.8),'a hole over 10 s':~(D.gapmax<=10),'first quote late':~(D.first_s<=5)}
ok=seen.copy()
for m in bad.values(): ok&=~m
D['ok']=ok; win=D.res>0; los=D.res<0
print('status',D.st.value_counts().to_dict()); print('rows',len(D),'books',D.book.nunique(),'days',D.day.nunique(),'screened',int(ok.sum()))
def col(x):
    w,l,o=x.res>0,x.res<0,x.ok; need=np.maximum(0,-x.res/x.qty); y=x.ask60.notna()
    return dict(n=len(x),positive=w.sum(),negative=l.sum(),observed=(x.st=='seen').sum(),quality=o.sum(),qual_win=(o&w).sum(),qual_loss=(o&l).sum(),first_red=(o&(x.first_net<0)).sum(),red_win=(o&w&(x.first_net<0)).sum(),
      no_green_loss=(o&l&(x.best_net<=0)).sum(),peak_ge5_loss=(o&l&(x.hi.round(5)>=5)).sum(),peak_ge10_loss=(o&l&(x.hi.round(5)>=10)).sum(),winner_below5=(o&w&(x.lo.round(5)<=-5)).sum(),any_size=(o&(x.nfull>0)).sum(),
      size_any_green_loss=(o&l&(x.best_net_full>0)).sum(),loss_sized_ask=(o&l&y).sum(),loss_sized_cheaper=(o&l&y&(x.ask60<x.paid_per_unit-.001)).sum(),loss_sized_offset=(o&l&y&((x.paid_per_unit-x.ask60)>=need-1e-5)).sum(),
      win_sized_ask=(o&w&y).sum(),win_sized_cheaper=(o&w&y&(x.ask60<x.paid_per_unit-.001)).sum())
H=pd.read_csv('D:/ApexOptions/docs/195H_BOOK_PATH_SUMMARY_25DEC.csv',encoding='utf-8-sig').set_index('book')
M=pd.DataFrame({b:col(g) for b,g in D.groupby('book')}).T.astype(int)
C=M.reindex(H.index)[H.columns]; df=(C!=H); print('\n195H: books',len(H),'cells',df.size,'cells that differ',int(df.values.sum())); 
for b,c in zip(*np.where(df.values)): print('   ',H.index[b],H.columns[c],'theirs',H.iat[b,c],'mine',C.iat[b,c])
SIX={'apex_edge':'Pullback','spot_orb45':'Opening range','conductor':'Live account','noise_brk':'Breakout','ts_c20_9y':'Leader','random_entry':'Compare random'}
print('\nsix books: rows screened W L nogreen ge5'); print(M.loc[list(SIX),['n','quality','qual_win','qual_loss','no_green_loss','peak_ge5_loss','positive','negative']].to_string())
key=['day','key','t_in',D.t_out.fillna(D.hold_s).rename('end'),'paid_per_unit','sold_per_unit','qty','basis']
U=D[~pd.concat([D[k] if isinstance(k,str) else k for k in key],axis=1).duplicated()]
u=col(U); print('\ndistinct tuples',len(U),'| screened',u['quality'],'won',u['qual_win'],'lost',u['qual_loss'],'never green',u['no_green_loss'],'ge5',u['peak_ge5_loss'],'| all: positive',u['positive'],'negative',u['negative'])
D['end']=D.t_out.fillna(D.hold_s)
for nm,ks in {'same purchase and sale, any units, any basis':['day','key','t_in','end'],'same purchase, any sale':['day','key','t_in'],'same second bought (whole second)':None}.items():
    if ks is None: x=D.assign(s=np.floor(D.t_in)).drop_duplicates(['day','key','s'])
    else: x=D.drop_duplicates(ks)
    c=col(x); print(f'   {nm}: {len(x)} | screened {c["quality"]} lost {c["qual_loss"]} never green {c["no_green_loss"]} ge5 {c["peak_ge5_loss"]}')
D.to_pickle('D.pkl.gz',compression={'method':'gzip','compresslevel':1})
