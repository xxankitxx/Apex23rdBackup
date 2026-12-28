# the last checks: money inside the same book and day; few-trade account; real trades
from lib import *; import pickle,glob,csv
bk=M.book.values; same=M.same.values; r=np.random.default_rng(4); F=lambda q:tuple(round(float(x),2) for x in q)
def resid(c):
    K=pd.DataFrame(dict(d=di,b=bk,c=c)); return (K.c-K.groupby(['d','b']).c.transform('mean')).values
rc,rs=resid(cost),resid(same); rows=[]
for f in ('WIN_WIDE_LR','SIZE_WIDE_LR','STRAIGHT_WIDE_LR','SAME_WIDE_LR','SIZE_BOOK_LR','WIN_WIDE_GB','SIZE_WIDE_GB','SAME_WIDE_GB','STRAIGHT_WIDE_GB'):
    try: s,q=pickle.load(open(f's_{f}.pkl','rb'))
    except Exception: print('missing',f); continue
    a,b=money(s),money(s,rc); u,z=money(s,same),money(s,rs); no=np.where(bk=='s03_recruit',np.nan,s); g=money(no)
    print(f,'top tenth less all: own exit',F(rng(a[:,0]-a[:,1])),'| less the same book that day',F(rng(b[:,0]-b[:,1])),'| same exit',F(rng(u[:,0]-u[:,1])),'less same book',F(rng(z[:,0]-z[:,1])),'| without s03_recruit',F(rng(g[:,0]-g[:,1])))
    ds=np.unique(di[np.isfinite(s)]); cut=np.full(len(DAYS),np.inf)
    for d in ds:
        p=(di<d)&np.isfinite(s)&~re
        if p.any(): cut[d]=np.percentile(s[p],98)
    ds=ds[np.isfinite(cut[ds])]; D,T=account(s,cut,ds); l=line(D,T); sh=[]
    for _ in range(200): e,t_=account(shuffled(s,r),cut,ds); sh.append((e.mean(),cost[t_].mean() if len(t_) else 0))
    sh=np.array(sh); print('   few trades (top 2 %)',l,'odd',round(D.values[::2].mean(),2),'even',round(D.values[1::2].mean(),2),'| shuffled day',round(sh[:,0].mean(),2),'as good',round(100*(sh[:,0]>=l['day']).mean()),'% | trade',round(sh[:,1].mean(),2),'as good',round(100*(sh[:,1]>=l['avg']).mean()),'%'); rows+=[(f,'top2%','model account',DAYS[d],'',round(D.iloc[k],2),int((di[T]==d).sum())) for k,d in enumerate(ds)]
csv.writer(open('rules_few.csv','w',newline='')).writerows(rows)
s,q=pickle.load(open('s_WIN_WIDE_LR.pkl','rb')); P=pd.Series(s).groupby(di).rank(pct=True).values; ap=M.books.str.split('|').map(lambda b:'apex_edge' in b).values&np.isfinite(s)
print('apex_edge trades: place in the day, winners',np.round(np.mean(P[ap&(cost>0)]),2),'losers',np.round(np.mean(P[ap&(cost<=0)]),2),'n',ap.sum())
Z=M.assign(place=P,time=pd.to_datetime(M.t_in+19800,unit='s').dt.strftime('%H:%M:%S'),hold=((M.t_out-M.t_in)/60).round(1),nb=M.books.str.count(r'\|')+1,ce=side,p60=X['t.prem60'].round(1),pos10=X['t.pos10'].round(2),dip=X['w.pos15'].round(2),wall=X['w.wall_room'].round(0)); C=['day','time','strike','rr','book','nb','place','cost','same','peak_bid','hold','how','p60','pos10','wall']; Z=Z[np.isfinite(s)&~re]
for t_,k in (('liked most, lost straight',Z[(Z.place>.97)&(Z.how=='STRAIGHT')].sort_values('cost').drop_duplicates(['day','rr','strike']).head(6)),('liked least, won most',Z[Z.place<.1].sort_values('cost',ascending=False).drop_duplicates(['day','rr','strike']).head(6)),('dear and liked',Z[(Z.place>.9)&(Z.p60>4)].sort_values('cost').drop_duplicates(['day','rr','strike']).head(6)),('liked, up 10 or more, given back',Z[(Z.place>.9)&(Z.how=='UP_10')].sort_values('cost').drop_duplicates(['day','rr','strike']).head(6))): print(t_); print(k[C].round(2).to_string(index=False))
# strongest weights of the final WIN model
A=X[WIDE].values; y=target('WIN'); tr=(di>=W0)&~re; lo,md,hi=np.nanpercentile(A[tr],[1,50,99],axis=0); B=np.where(np.isfinite(A[tr]),np.clip(A[tr],np.nan_to_num(lo),np.nan_to_num(hi)),np.nan_to_num(md)); mu,sd=B.mean(0),B.std(0); sd[~(sd>0)]=1; w=W[tr]/np.bincount(di[tr],W[tr],len(DAYS))[di[tr]]; m=LR(C=.01,max_iter=300).fit(np.nan_to_num((B-mu)/sd),y[tr],sample_weight=w/w.mean()); o=np.argsort(-abs(m.coef_[0]))[:16]; print('heaviest facts',[(WIDE[i],round(float(m.coef_[0][i]),2)) for i in o])
