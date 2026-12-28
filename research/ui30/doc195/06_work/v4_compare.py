"""Second look: sections 2 and 3 of 06.md counted again with new code from six.pkl, against the tables printed in docs/192 and docs/193."""
import hdr, re, numpy as np, pandas as pd
D=pd.read_pickle('six.pkl'); S={'apex_edge':'Pullback','spot_orb45':'Opening range','conductor':'Live account','noise_brk':'Breakout','ts_c20_9y':'Leader','random_entry':'Compare random'}
days=pd.read_pickle('days46.pkl') if False else sorted(D[D.book=='random_entry'].day.unique()); assert len(days)==46; last=set(days[-30:]); print('30 sessions',days[-30],'to',days[-1],'| 16 before',days[0],'to',days[15])
def tab(f,head):
    t=open('D:/ApexOptions/docs/'+f,encoding='utf-8').read(); out={}
    for l in t.splitlines():
        m=[x.strip() for x in l.strip('|').split('|')]
        if m and m[0] in S and re.match(r'^\d+ of \d+$',m[1]): out.setdefault(m[0],m)
    return out
A=tab('192_IMPROVING_THE_SHADOW_BOOKS_25DEC.md','Lost trades'); B=tab('193_WHY_EVERY_TRADE_LOST_25DEC.md','Lost')
D['pct']=100*D.res/(D.paid_per_unit*D.qty); D['in30']=D.day.isin(last); D['up5']=D.hi.round(5)>=5
print('\nbook | rows 46 = 30 + 16 | lost in 30: here, by 192 rule, printed 192, printed 193 | average: here, 192 rule, printed | 5 % up & lost in 30: here, 193 rule, printed 193 | straight 193 rule, printed | never above cost in 30 here')
for b,n in S.items():
    x=D[D.book==b]; y=x[x.in30]; o=x[~x.in30]
    print(f'{n:15}',len(x),'=',len(y),'+',len(o),'(lost',int((o.res<0).sum()),')','| lost',int((y.res<0).sum()),int((y.real<=0).sum()),A[b][1],B[b][1],'| avg',round(y.pct.mean(),2),round(y.real.mean(),2),A[b][3],'| gave back',int(((y.res<0)&y.up5).sum()),int(((y.real<=0)&(y.peak192>=5)).sum()),B[b][3],'| straight',int(((y.real<=0)&(y.peak192<1)).sum()),B[b][2],'| never above cost',int(((y.res<0)&(y.best_net<=0)).sum()))
print('\njudged differently in the 30 sessions:'); z=D[D.in30&((D.res<0)!=(D.real<=0))]
print(z[['book','day','time_in','pct','real']].round(2).to_string(index=False))
print('\nscreen: average result kept / left out'); 
for b,n in S.items():
    x=D[D.book==b]; k=x.ok.astype(bool); print(f'  {n:15} kept {int(k.sum())}: {x[k].pct.mean():+.2f} %, left out {int((~k).sum())}: {x[~k].pct.mean():+.2f} %, all {x.pct.mean():+.2f} % | middle hold {x.hold_s.median()/60:.1f} min')
print('\nlost after a 5 % rise: whole quantity could be sold above cost at some second')
for b in ('apex_edge','spot_orb45'):
    x=D[(D.book==b)&D.up5&(D.res<0)]; print('  ',S[b],len(x),int((x.best_net_full>0).sum()))
C=D[D.book=='conductor']; four=D[D.book.isin(['apex_edge','spot_orb45','noise_brk','ts_c20_9y'])]; k=set(zip(four.day,four.key,four.t_in)); print('account purchases also in the four named books',sum(q in k for q in zip(C.day,C.key,C.t_in)),'of',len(C))
g=np.random.default_rng(20261225); W=g.integers(0,46,(10000,46))
def sh(b):
    x=D[(D.book==b)&D.up5]; l=x.assign(l=x.res<0).groupby('day').l.agg(['sum','size']).reindex(days,fill_value=0).values; a=l[W].sum(1); return 100*a[:,0]/np.maximum(a[:,1],1),100*(x.res<0).mean(),len(x)
r,rp,rn=sh('random_entry'); print('\nafter a 5 % rise, still lost: random',rn,round(rp),'% (%.0f to %.0f)'%tuple(np.percentile(r,[2.5,97.5])))
for b in ('apex_edge','spot_orb45','conductor','noise_brk','ts_c20_9y'):
    a,p,n=sh(b); print('  ',S[b],n,round(p),'% (%.0f to %.0f)'%tuple(np.percentile(a,[2.5,97.5])),'minus random %+.0f (%+.0f to %+.0f)'%((p-rp,)+tuple(np.percentile(a-r,[2.5,97.5]))))
