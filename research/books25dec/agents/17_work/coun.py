import pickle,numpy as np,pandas as pd,sys
sys.path.insert(0,'../..'); import bench as B
T=pd.read_pickle('T.pkl'); C=T[T.book=='c20_9y']
def pair(bk):
    X=T[T.book==bk]; r=[]
    for x in X.itertuples():
        m=C[(C.day==x.day)&(C.strike==x.strike)&(C.rr==x.rr)&((C.t_in-x.t_in).abs()<=3)]
        r.append((x.day,x.time_in,x.strike,x.rr,x.dte_in,x.entry,x.time_out,x.exit,x.reason,x.fc_defer,x.re_leg,x.real_net)+((m.time_out.iloc[0],m.exit.iloc[0],m.reason.iloc[0],m.real_net.iloc[0],m.t_out.iloc[0]-x.t_out) if len(m) else (None,)*5))
    return pd.DataFrame(r,columns='day tin K rr dte entry tout exit why defer re rn c_tout c_exit c_why c_rn dt'.split())
pd.set_option('display.width',260)
f=pair('fr_c20_9y'); d=f[f.defer.fillna(0)>0]; print('fr trades',len(f),'deferred',len(d)); print(d.to_string()); 
m=d.dropna(subset=['c_rn']); print('fr held-back: fr',m.rn.sum().round(1),'twin',m.c_rn.sum().round(1),'days',m.day.nunique())
p=pair('pm_c20_9y'); x=p[p.dte==0]; print('pm expiry buys at/after 13:30:',(x.tin>='13:30').sum(),'of',len(x),'c20_9y',((C.dte_in==0)&(C.time_in>='13:30')).sum())
for b in('thr_hw','thr_sis','itm_vw','sq_expand','ch_break','adv_expand'):
    g=T[T.book==b]; print(b,len(g),'days',g.day.nunique(),'dte',g.dte_in.value_counts().to_dict(),'times',g.time_in.min(),g.time_in.max(),'exits',g.reason.str.replace(r'[\(\d].*','',regex=True).value_counts().to_dict(), 'mean',round(g.real_net.mean(),2))
x=pair('fx_c20_9y'); e=x[x.why.str.contains('FORECAST EXIT')]; print('fx forecast exits',len(e),'fx',e.rn.mean(),'paired',e.c_rn.notna().sum()); q=e.dropna(subset=['c_rn']); print(q.rn.sum(),q.c_rn.sum(),(q.rn>q.c_rn).sum(),q.day.nunique())
a=T[T.book=='adv_expand'].copy(); a['aei']=a.why.str.extract(r'AEI (\d+)')[0].astype(float); a['parts']=a.why.str.extract(r'Ignition, ([^)]*)')[0]
print(a.groupby('parts').agg(n=('aei','size'),d=('day','nunique'),rn=('real_net','mean'))); print(a.groupby('day').parts.apply(lambda s:s.str.contains('hw').mean()).round(2).to_dict())
# coil rebuilt from the Nifty spot
rows=[]
for day,g in a.groupby('day'):
    D=B.day(day); s=D.spot
    for r in g.itertuples():
        t=D.sec(r.trigger_t); lo=max(900,t-900)
        w=s[lo:t+1]; w5=s[max(900,t-300):t+1]; r15=np.nanmax(w)-np.nanmin(w); r5=np.nanmax(w5)-np.nanmin(w5); q=r5/r15 if r15>0 else 1
        c=(20 if r15<=35 else 12 if r15<=48 else 5 if r15<=60 else 0)+(10 if q<=.5 else 5 if q<=.65 else 0)
        rows.append((r.Index,r15,q,c,(np.nanmax(w5)-s[t]) if r.rr=='CE' else s[t]-np.nanmin(w5)))
z=pd.DataFrame(rows,columns='ix r15 q coil off'.split()).set_index('ix'); a=a.join(z)
a['tight']=(a.r15<=48)&(a.q<=.65); print('adv: rule in words (range<=48 and ratio<=.65) met',a.tight.sum(),'of',len(a)); print(a.groupby(pd.cut(a.coil,[-1,0,10,15,20,31])).agg(n=('aei','size'),days=('day','nunique'),rn=('real_net','mean'),r15=('r15','median')).round(2)); print(a.groupby('tight').agg(n=('aei','size'),days=('day','nunique'),rn=('real_net','mean')).round(2)); print('points off the 5-min extreme',a.off.describe().round(1).to_dict())
a.to_pickle('adv.pkl'); print(a[a.coil==0][['day','time_in','strike','rr','entry','exit','real_net','r15','q','why']].head(12).to_string())
