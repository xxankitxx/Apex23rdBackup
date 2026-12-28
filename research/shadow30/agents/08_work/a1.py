import sys; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']
import bench30 as Q, bench as B, pandas as pd, numpy as np
pd.set_option('display.width',250,'display.max_columns',40,'display.max_rows',400)
T=pd.concat([Q.t30(),Q.early()]); L=set(Q.L30)
print(T.columns.tolist())
bk='c20_9y fx_c20_9y fr_c20_9y rx_c20_9y tp_c20_9y pgb_c20_9y pm_c20_9y st15_c20_9y lw_c20_9y ts_c20_9y'.split()
T=T[T.book.isin(bk+['thr_sis','thr_hw'])]
t=T[T.day.isin(L)]
print(t.pivot_table(index='day',columns='book',values='cost',aggfunc=lambda v:((1+v/100).prod()-1)*100).round(1).reindex(columns=bk+['thr_sis','thr_hw']))
print(t.pivot_table(index='day',columns='book',values='cost',aggfunc='count').reindex(columns=bk+['thr_sis','thr_hw']))
base=t[t.book=='c20_9y']
for b in bk[1:]:
    x=t[t.book==b]; days=sorted(x.day.unique()); d0=days[0]; y=base[base.day>=d0]
    # match entries by contract and buy time within 3 s
    same=ex=only=0; used=set(); diffs=[]
    for r in x.itertuples():
        c=y[(y.day==r.day)&(y.rr==r.rr)&(y.strike==r.strike)&((y.t_in-r.t_in).abs()<=3)&~y.index.isin(used)]
        if len(c):
            q=c.iloc[0]; used.add(c.index[0])
            if abs(q.t_out-r.t_out)<=2: same+=1
            else: ex+=1; diffs.append((r.day,r.rr,r.strike,round(r.cost-q.cost,1),round(q.cost,1),round(r.cost,1)))
        else: only+=1
    j=Q.judge(y,x)
    print(b,'from',d0,'trades',len(x),'parent',len(y),'identical',same,'same entry diff exit',ex,'own only',only,'parent only',len(y)-len(used))
    print('   net pts before costs',round((x.cost+.0).mean(),2), {k:j[k] for k in j if k not in('old','new')})
    print('   ',diffs[:14])
