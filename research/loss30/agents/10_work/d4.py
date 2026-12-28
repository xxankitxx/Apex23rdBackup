import pandas as pd,numpy as np,sys
sys.path.insert(0,'D:/ApexOptions/research/loss30/agents/10_work'); from ideas import *
U=pd.read_pickle(W+'U.pkl')
# was the option already priced? options' implied future minus the real future, against its own middle of the 5 minutes before the push, in points our way
for n,x in(('episode',U),('FO',T['FO']),('random',T['RE'])):
    R=[]
    for r in x.sort_values('day').itertuples():
        D=tape(r.day); i=int(r.t_in)-D['t0']; g=(D['w']-D['f'])*r.dir
        if i<400: continue
        b=np.nanmedian(g[i-320:i-20]); R.append([np.nanmean(g[i+a:i+a+k])-b for a,k in((-15,3),(-5,3),(-1,3),(5,5),(20,10),(60,10),(120,10))]+[r.cost>0])
    A=np.array(R,float); print(n,len(A),'gap 15s,5s before, at buy, +5,+20,+60,+120 s: mean',np.nanmean(A[:,:7],0).round(2),'se',(np.nanstd(A[:,:7],0)/np.sqrt(len(A))).round(2)); 
    for w in(0,1): print('   ','winners' if w else 'losers',np.nanmean(A[A[:,7]==w][:,:7],0).round(2))
    k=T if 0 else x; print('   mean cost split: futures',round((k.delta_in.abs().fillna(.65)*k.fend/k.ask*100).mean(),2),'options against futures',round((k.delta_in.abs().fillna(.65)*(k.fwend-k.fend)/k.ask*100).mean(),2),'total',round(k.cost.mean(),2))
B=F[(F.period=='last30')&~F.book.isin(['futures_only','random_entry'])]; g=B.groupby('book')
Z=pd.DataFrame(dict(trades=g.size(),lost=g.cost.apply(lambda v:(v<=0).sum()),straight=g.how.apply(lambda v:(v=='STRAIGHT').sum()),gave_back=g.how.apply(lambda v:v.isin(['UP_5','UP_10']).sum()),dear=g.dear.sum(),dear_lost=g.apply(lambda q:(q.dear&(q.cost<=0)).sum()),avg=g.cost.mean().round(2),losing_days=g.apply(lambda q:(q.groupby('day').cost.apply(lambda v:(1+v/100).prod())<=1).sum()),days=g.day.nunique()))
print(Z.to_string()); Z.to_csv(W+'z.csv')
