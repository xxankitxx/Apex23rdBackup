from lib import *
import json
x=pd.read_pickle('a1.pkl'); rng=np.random.default_rng(3); odd=set(sorted(x.day.unique())[::2])
def ci(v,d):
    s=pd.DataFrame(dict(v=v.values,d=d.values)).dropna().groupby('d').v.agg(['sum','count']).values
    if len(s)<4: return (np.nan,np.nan)
    i=rng.integers(0,len(s),(4000,len(s))); return tuple(np.percentile(s[i,0].sum(1)/s[i,1].sum(1),[2.5,97.5]))
n=0;hit=[];low=[]
for (f,w),g in x.groupby(['fam','why']):
    if len(g)<20 or g.day.nunique()<8: continue
    for m in(5,10,30):
        for nm,c in(('day','ce'),('from buy','de')):
            e=g[f'e{m}']-g[f'{c}{m}']; q=ci(e,g.day)
            if nm=='day': n+=1
            o=g.day.isin(odd); same=e[o].mean()*e[~o].mean()>0
            if q[0]>0: hit.append((f,w,m,nm,len(g),g.day.nunique(),round(g[f'e{m}'].mean(),1),round(e.mean(),1),np.round(q,1).tolist(),'both halves' if same else 'halves differ'))
            if q[1]<0 and nm=='from buy' : low.append((f,w,m,len(g),round(g[f'e{m}'].mean(),1),round(e.mean(),1),np.round(q,1).tolist(),same))
print('cells',n); print('SOLD TOO EARLY (range above zero)'); print(*hit,sep='\n'); print('SOLD WELL even against random from the buy on'); print(*low,sep='\n')
print('live pair, control = random seconds from the buy on')
for (f,w),g in x[x.fam.str.contains('live')].groupby(['fam','why']):
    print(f,w,len(g),*[f"{m}m {g[f'e{m}'].mean():+.1f} avg {g[f'a{m}'].mean():+.1f} median {g[f'e{m}'].median():+.1f} vs {g[f'de{m}'].mean():+.1f} diff {np.round(ci(g[f'e{m}']-g[f'de{m}'],g.day),1)}" for m in(5,10,30)],f"hi30 {g.hi30.mean():+.0f}")
hm=lambda t:pd.to_datetime(t+19800,unit='s').strftime('%H:%M:%S')
q=x[x.fam.str.contains('live')].copy(); 
for lab,z in(('early',q.nlargest(8,'e30')),('well',q.nsmallest(6,'e30'))):
    print(lab)
    for r in z.itertuples():
        D=B.day(r.day);b=D.bid[D.ix[f'NIFTY|OPT|{r.exp}|{int(r.strike)}|{r.rr}']];i,j=D.sec(r.t_in),D.sec(r.t_out);w=b[j+1:j+1802]
        print(r.day,r.book,r.dte,int(r.strike),r.rr,hm(r.t_in),r.entry,'best while held %.2f'%np.nanmax(b[i:j+1]),'sold',hm(r.t_out),'%.2f'%(r.entry*(1+r.ret/100)),r.ret,r.why,'| low after %.2f'%np.nanmin(w[:300]),'10m %.2f 30m %.2f'%(b[j+601],b[j+1801]))
R=pd.read_pickle('b1.pkl')
print('max day of two hist',max(json.loads(l)['day'] for l in open('two_hist.jsonl')))
