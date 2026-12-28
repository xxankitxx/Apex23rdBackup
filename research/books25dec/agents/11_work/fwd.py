import sys; sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B, numpy as np, pandas as pd
o=pd.read_pickle('council.pkl'); o=o.drop_duplicates(['day','key','tin','reason','held']).copy()
rows=[]
for day,g in o.groupby('day'):
    D=B.day(day); pairs={}
    for k in D.keys:
        if '|OPT|' in k and k.endswith('CE') and k[:-2]+'PE' in D.ix: pairs.setdefault(k.split('|')[2],[]).append(k[:-3])
    spk={}
    for r in g.itertuples():
        if r.held<3: continue
        full=[k for k in D.ix if k.endswith(r.key)][0]; ex=full.split('|')[2]
        sp0=D.spot[r.i]; c=[p for p in pairs.get(ex,[])]
        if not c or sp0!=sp0: continue
        p=min(c,key=lambda q:abs(float(q.split('|')[3])-sp0)); K=float(p.split('|')[3])
        if abs(K-sp0)>150: continue
        a=max(0,r.i-120); m=lambda k:(D.bid[D.ix[k],a:r.j+1]+D.ask[D.ix[k],a:r.j+1])/2
        f=K+m(p+'|CE')-m(p+'|PE'); fs=np.empty(len(f)); s=np.nan
        for n,v in enumerate(f):
            if v==v: s=v if s!=s else s+(v-s)/5
            fs[n]=s
        h=fs[r.i-a:]; sg=1 if r.key.endswith('CE') else -1; h=h*sg; bst=np.maximum.accumulate(np.where(np.isfinite(h),h,-1e9)); give=bst-h
        base=25. if r.expiry else 40.
        lim=np.flatnonzero(give>=base+1.5)
        rows.append((day,r.time,r.book,r.key,r.expiry,r.entry,r.out,r.reason,r.held,round(give[-1],1),round(np.nanmax(give),1),int(lim[0]) if len(lim) else None,r.ret,round((r.peak_tape/r.entry-1)*100,1)))
z=pd.DataFrame(rows,columns='day time book key exp entry out reason held give maxgive first ret peak'.split()); z.to_pickle('fwd.pkl')
print(len(z)); f=z[z.reason=='FWD_TRAIL']; print(f.groupby('exp').give.describe().round(1).to_string())
pd.set_option('display.width',220,'display.max_rows',200)
print('TRAIL sold too early (give < 0.78 x):'); print(f[f.give<np.where(f.exp,23,30.5)].to_string())
w=z[z['first'].notna()&(z.held-z['first']>5)]; print('trail passed >5 s earlier than the sale',len(w)); print(w.to_string())
