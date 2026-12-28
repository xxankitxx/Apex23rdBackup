from lib8 import *
res,rnd=pickle.load(open('s3.pkl','rb')); rows=[]
nm={'Q':'5 quick cut','O':'6 other side after stop','H':'7 buy again on new high','T':'8 small target ordinary days'}
def j(a,b):
    ds=sorted(set(a.day)|set(b.day)); x=Q.daily(a).reindex(ds).fillna(0); y=Q.daily(b).reindex(ds).fillna(0); return y-x
for R in list(res)[1:]:
    print('\n#',nm[R[0]],R[1])
    for lab,S,ds in (('30',res,L30),('early',res,set(Q.E16)),('random',rnd,None)):
        a,b=S[None],S[R]
        if ds: a,b=a[a.day.isin(ds)],b[b.day.isin(ds)]
        if R[0] in'QO': a,b=a[a.exp],b[b.exp]
        if R[0]=='T': a,b=a[~a.exp.astype(bool)],b[~b.exp.astype(bool)]
        z=Q.judge(a,b); m=a.merge(b[b.added==0],on=['day','t_in'],suffixes=('','_n'),how='left'); ch=m[(m.cost-m.cost_n).abs()>.01]
        ad=b[b.added==1]; gone=m[m.cost_n.isna()]
        print(' %-6s day gain %+.2f %s odd %+.2f even %+.2f better/worse %d/%d w/o best %+.2f | trades %d>%d lost %d>%d avg %+.2f>%+.2f lostdays %d>%d'%(lab,z['day_gain'],tuple(float(v) for v in z['range90']),z['odd'],z['even'],z['days_better'],z['days_worse'],z['gain_without_best_day'],len(a),len(b),(a.cost<=0).sum(),(b.cost<=0).sum(),a.cost.mean(),b.cost.mean(),z['old']['losing_days'],z['new']['losing_days']),'| changed',len(ch),'mean %+.2f'%(ch.cost_n-ch.cost).mean() if len(ch) else '','turned',int(((ch.cost<=0)&(ch.cost_n>0)).sum()),'winners lost',int(((ch.cost>0)&(ch.cost_n<=0)).sum()),'| added',len(ad),'days',ad.day.nunique(),'avg %+.2f lost %d'%(ad.cost.mean(),(ad.cost<=0).sum()) if len(ad) else '','| skipped',len(gone))
        if lab=='30':
            aa,bb=Q.daily(res[None]),Q.daily(res[R]); mm=res[None].merge(res[R],on=['day','t_in'],how='outer',suffixes=('','_n')); cc=mm[~((mm.cost-mm.cost_n).abs()<=.01)].groupby('day').size()
            for d in Q.L30: rows.append((nm[R[0]],str(R[1]),'c20_9y',d,round(aa.get(d,0),3),round(bb.get(d,0),3),int(cc.get(d,0))))
pickle.dump(rows,open('rows5.pkl','wb'))
