import sys; sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B, pandas as pd, numpy as np
o=pd.read_pickle('spot.pkl'); x=pd.read_pickle('raw.pkl'); x=x[['day','book','t_in','key','best_spot','spot_in','lv_ahead','pb','orb','dir']].drop_duplicates(['day','book','t_in'])
n=o[o.cls.eq('sold with no rule on tape')&~o.book.eq('t28_fwd')].merge(x.rename(columns={'t_in':'tin','key':'k'}),on=['day','book','tin','k'],how='left')
res=[]
for r in n.itertuples():
    D=B.day(r.day); w=D.spot[max(0,r.j-2):r.j+2]; w=w[np.isfinite(w)]; d=r.dir; m=100*(r.trig/r.entry-1); f=r.full; ok=None; val=None
    q=(w.min() if d>0 else w.max()) if len(w) else np.nan          # worst index print round the request
    if 'premium' in f: val=m; ok=(m>=9.95 or m<=-6.95)
    elif 'futures' in f: ok='fut'
    elif r.reason=='TRAIL' and 'kept' in f or r.reason=='EARLY_CUSHION' or r.reason=='STALL_LOCK': ok='avg'
    elif r.reason in('TRAIL','STOP') and r.typ=='retest': val=(r.best_spot-q)*d; ok=val>=(19.5 if r.book=='t28_st20' else 11.5)
    elif r.reason=='LOCK':
        a=float(f.split('fell ')[1].split(' %')[0]); val=a; ok=a>=9.95
    elif r.reason=='BOOK' and r.typ!='orb':
        val=(r.best_spot-q)*d; ok=val>=9.5
    elif r.reason=='BOOK': 
        lv=float(f.split('(locked')[0].split('BOOK at')[1].split()[-1]); g=(w.max() if d>0 else w.min()); val=(g-lv)*d; ok=val>=-.6
    elif r.typ=='pb' and r.reason=='STOP': val=(q-r.pb['origin'])*d; ok=val<=.6
    elif r.typ=='orb' and r.reason=='STOP': val=(q-r.orb['stop'])*d; ok=val<=.6
    res.append((ok,val))
n['ok'],n['val']=zip(*res); print(n.groupby(['typ','reason']).ok.value_counts(dropna=False).to_string())

f=n[n.ok==False].copy()
def gap(r):
    if r.reason in('TRAIL','STOP') and r.typ=='retest' and 'premium' not in r.full: return (20 if r.book=='t28_st20' else 12)-r.val
    if r.reason=='BOOK' and r.typ!='orb': return 10-r.val
    if r.reason=='LOCK': return 10-r.val
    return r.val
f['gap']=f.apply(gap,axis=1); print(len(n),len(f)); print(f.groupby(['typ','reason']).gap.describe().round(2).to_string()); g=f[f.gap.abs()>2]; print(len(g),len(g.drop_duplicates(['day','k','tin']))); print(g[['day','time','book','reason','full','gap']].to_string()[:3500])
