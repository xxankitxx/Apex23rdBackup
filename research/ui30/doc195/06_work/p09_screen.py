"""Is the document's quality screen the same test for every book? The ledger's `gap` mark against the archive's own evidence."""
import hdr, numpy as np, pandas as pd
D=pd.read_pickle('D.pkl.gz'); s=D.st=='seen'; D['g']=D.gap=='True'
arch=s&(D['align'].abs().round(5)<=1)&(D.share.round(5)>=.8)&(D.gapmax<=10)&(D.first_s.round(5)<=5); D['arch']=arch
b=D.groupby('book').agg(n=('g','size'),gap=('g','sum'),days=('day','nunique')); print('books that never carry the mark:',int((b.gap==0).sum()),'of',len(b),'| with 100+ trades and none:',list(b[(b.gap==0)&(b.n>=100)].index)[:60])
print('books with the mark, share of rows:',(b[(b.gap>0)&(b.n>=90)].assign(p=lambda x:(100*x.gap/x.n).round(1)).sort_values('p',ascending=False).p.head(12).to_dict()))
print('marked rows',int(D.g.sum()),'| of them the archive itself passes',int((D.g&arch).sum()),'| shortest look: longest hole in the archive for marked rows, middle',D[D.g&s].gapmax.median(),'for unmarked',D[~D.g&s].gapmax.median())
D['end']=D.t_out.fillna(D.hold_s); k=D.groupby(['day','key','t_in','end']); m=k.agg(n=('g','size'),g=('g','sum'),ok=('ok','sum'),cost=('res','first')); mix=m[(m.g>0)&(m.g<m.n)]; print('same purchase and sale in several books',int((m.n>1).sum()),'| marked in some books and not in others',len(mix),'| screened in for one book and out for another',int(((m.ok>0)&(m.ok<m.n)).sum()))
a=D[D.book=='conductor'].set_index(['day','key','t_in']); 
for q,nm in (('apex_edge','Pullback'),('spot_orb45','Opening range'),('noise_brk','Breakout'),('ts_c20_9y','Leader')):
    x=D[D.book==q].set_index(['day','key','t_in']).join(a[['ok','g','res','qty','paid_per_unit']],how='inner',rsuffix='_acc'); print(f'  {nm}: trades shared with the Live account {len(x)}, screen disagrees on {int((x.ok!=x.ok_acc).sum())}, of these marked only in the book {int((x.g&~x.g_acc).sum())}')
SIX={'apex_edge':'Pullback','spot_orb45':'Opening range','conductor':'Live account','noise_brk':'Breakout','ts_c20_9y':'Leader','random_entry':'Compare random'}
print('\ncorrected table, all 46 sessions'); r=[]
for q,nm in SIX.items():
    x=D[D.book==q]; y=x[x.st=='seen']; z=x[x.arch]; lose=lambda v:int((v.res<0).sum())
    r.append(dict(book=nm,trades=len(x),lost=lose(x),seen=len(y),never_above_cost=int(((y.res<0)&(y.best_net<=0)).sum()),was5_lost=int(((y.res<0)&(y.hi.round(5)>=5)).sum()),was5=int((y.hi.round(5)>=5).sum()),doc_screen=int(x.ok.sum()),doc_lost=lose(x[x.ok]),archive_only=len(z),arch_lost=lose(z),arch_never=int(((z.res<0)&(z.best_net<=0)).sum()),arch_was5=int(((z.res<0)&(z.hi.round(5)>=5)).sum()),only_mark=int((x.g&x.arch).sum()),days=x.day.nunique()))
print(pd.DataFrame(r).to_string(index=False))
U=D.drop_duplicates(['day','key','t_in','end']); U=U[U.st=='seen']; p=U.res/(U.paid_per_unit*U.qty)*100; print('\ndifferent trades: share left out by the screen, by result')
for lo,hi in ((-99,-20),(-20,-10),(-10,0),(0,10),(10,20),(20,999)): v=(p>=lo)&(p<hi); print(f'  {lo} to {hi} %: trades {int(v.sum())} left out {100*(~U[v].ok).mean():.1f} %')
print('  all',len(U),round(100*(~U.ok).mean(),1),'% | hold over 10 minutes left out',round(100*(~U[U.hold_s>600].ok).mean(),1),'% | under 1 minute',round(100*(~U[U.hold_s<60].ok).mean(),1),'%')
