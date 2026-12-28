from sim import *
import time
hm=lambda t:time.strftime('%H:%M:%S',time.gmtime(t+19800)); T=B.trades()
for n in('c20_9y','ts_c20_9y'):
    x=T[T.book==n].copy(); x['why']=x.reason.str.replace('COUNCIL ',''); x['exp']=x.dte==0; rows=[]
    for r in x.itertuples():
        D=B.day(r.day); k=D.ix[B.key(r)]; i,j=D.sec(r.t_in),D.sec(r.t_out); seg=D.bid[k,i:j+1]; p=int(np.nanargmax(seg)); fs=smooth(D); sg=1 if r.rr=='CE' else -1; q=fs[i:j+1]*sg
        rows.append((p,j-i-p,q[p]-q[0],q.max()-q[p],q[-1]-q[p],q[-1]-q[0]))
    x[['s_peak','s_after','nif_at_peak','nif_more','nif_peak_to_sale','nif_total']]=rows
    for ex in(True,False):
        z=x[x.exp==ex]; print('\n',n,'EXPIRY' if ex else 'OTHER',len(z),'net sum %.0f'%z.net.sum())
        for a in(5,10,15):
            u=z[z.peak_bid>=a]; l=u[u.net<=0]; print('  was +%d: %d lost %d (days %d), won %d sum %.0f; losers sum %.0f; handed back best to sale: median %.1f pts of %% '%(a,len(u),len(l),l.day.nunique(),len(u)-len(l),u.net.sum(),l.net.sum(),(l.peak_bid-l.net).median()))
        l=z[(z.peak_bid>=5)&(z.net<=0)]; print(l.groupby('why').agg(n=('net','size'),days=('day','nunique'),peak=('peak_bid','median'),net=('net','median'),sum=('net','sum'),s_peak=('s_peak','median'),s_after=('s_after','median'),nif_at_peak=('nif_at_peak','median'),nif_more=('nif_more','median'),nif_back=('nif_peak_to_sale','median'),nif_total=('nif_total','median')).round(1).to_string())
        print('  winners that were +5:',z[(z.peak_bid>=5)&(z.net>0)].groupby('why').agg(n=('net','size'),peak=('peak_bid','median'),net=('net','median'),sum=('net','sum')).round(1).to_string().replace('\n','\n  '))
        if n=='c20_9y':
            l=l.sort_values('peak_bid',ascending=False).head(9); l['in']=l.t_in.map(hm); l['out']=l.t_out.map(hm); l['best']=(l.entry*(1+l.peak_bid/100)).round(2); print(l[['day','in','rr','strike','entry','best','s_peak','exit','out','s_after','peak_bid','net','why','after10','nif_at_peak','nif_peak_to_sale']].round(1).to_string(index=False))
