from lib29 import *
import tools as L,re
F=L.facts(); r=pd.concat([pd.read_pickle(H+f'raw{i}.pkl') for i in range(3)]); r['k']=r.k; F=F.assign(k=F.t_in.round(2)).merge(r.drop_duplicates(['day','book','k']),on=['day','book','k'],how='left',suffixes=('','_r'))
for c in('ask_r','bid_r','ask','bid'):
    if c in F: F[c]=pd.to_numeric(F[c],errors='coerce')
a=F['ask_r'] if 'ask_r' in F else F['ask']; b=F['bid_r'] if 'bid_r' in F else F['bid']; F['raw']=(b/a-1)*100-.3; F['nor']=F.raw.isna(); print('no raw quote:',F.nor.mean().round(3),'| apex_edge',F.nor[F.book=='apex_edge'].sum(),'mean diff table-raw',(F.cost-F.raw).mean().round(3)); F['raw']=F.raw.fillna(F.cost)
F=F[~F.book.str.match(r'conductor|trial_')]; days=list(L.L30); n=30; rng=np.random.default_rng(1); W=rng.multinomial(n,[1/n]*n,40000)
g=[l.split()[1:] for l in open('D:/ApexOptions/research/shadow30/agents/16_work/corr.txt') if re.match(r'^  \d+ \S',l)]; gm={x:i for i,q in enumerate(g) for x in q}
keep=~np.isin(days,OUT)
def run(col,ds,W,tag,z0=0):
    T=F[F.day.isin(ds)]; S=T.pivot_table(index='book',columns='day',values=col,aggfunc='sum').reindex(columns=ds).fillna(0); N=T.pivot_table(index='book',columns='day',values=col,aggfunc='size').reindex(columns=ds).fillna(0); ok=(N.sum(1)>=20)&((N>0).sum(1)>=10); S,N=S[ok],N[ok]; s,m=S.values,N.values; k=len(ds); mu=s.sum(1)/m.sum(1); I=(s-mu[:,None]*m)/m.mean(1)[:,None]; se=I.std(1,ddof=1)/k**.5; G=(W@I.T)/k; t=(mu-z0)/se; mt=(G/se).max(1); ma=G.max(1)
    sg=np.random.default_rng(2).choice([-1,1],(40000,k)); X=s/np.sqrt((s**2).sum(1))[:,None]; ts=X.sum(1); ms=(sg@X.T).max(1); gsz=len({gm.get(b,b) for b in S.index})
    R=pd.DataFrame(dict(book=S.index,trades=m.sum(1).astype(int),avg=mu,score=t,alone=(G>=mu-z0).mean(0),best_of_all=[(mt>=x).mean() for x in t],sign=[(ms>=x-1e-9).mean() for x in ts],best_plain=[(ma>=x-z0).mean() for x in mu])).sort_values('score',ascending=False).reset_index(drop=True); R.index+=1
    print(f'\n[{tag}] books {len(R)}, different sets {gsz}; best score by luck mid {np.median(mt):.2f} 95% {np.percentile(mt,95):.2f}; best average by luck mid {np.median(ma):+.1f} 95% {np.percentile(ma,95):+.1f}'); print(R.head(6).round(3).to_string()); print(R[R.book.isin(['spot_orb45','c20_9y'])].round(3).to_string()); return R
run('cost',days,W,'table prices'); run('raw',days,W,'raw recorded prices'); W3=rng.multinomial(27,[1/27]*27,40000); run('raw',[d for d,q in zip(days,keep) if q],W3,'raw, without 17 Nov, 1 Dec, 8 Dec')
al=list(L.ALL); W4=rng.multinomial(len(al),[1/len(al)]*len(al),40000); run('raw',al,W4,'raw, all 46 sessions')
# fading of apex_edge
A=F[F.book=='apex_edge']
for col in('cost','raw'):
    print('\nFADING',col)
    s=A.groupby('day')[col].sum().reindex(al).fillna(0).values; m=A.groupby('day')[col].size().reindex(al).fillna(0).values; av=lambda i:s[i].sum()/max(1,m[i].sum()); base=len(al)-30
    blocks=[('early 16',np.arange(base))]+[(f'days {k*10+1}-{k*10+10}',np.arange(base+k*10,base+k*10+10)) for k in range(3)]
    for nm,i in blocks:
        q=i[rng.integers(0,len(i),(20000,len(i)))]; v=s[q].sum(1)/np.maximum(m[q].sum(1),1); print(f'   {nm:12} trades {m[i].sum():.0f} avg {av(i):+.2f} (90% {np.percentile(v,5):+.1f} to {np.percentile(v,95):+.1f})')
    def cmp(nm,i,j):
        u=np.r_[i,j]; d=av(j)-av(i); q=i[rng.integers(0,len(i),(20000,len(i)))]; w=j[rng.integers(0,len(j),(20000,len(j)))]; v=s[w].sum(1)/np.maximum(m[w].sum(1),1)-s[q].sum(1)/np.maximum(m[q].sum(1),1); P=np.argsort(rng.random((20000,len(u))),1); P=u[P]; a_,b_=P[:,:len(i)],P[:,len(i):]; pd_=s[b_].sum(1)/np.maximum(m[b_].sum(1),1)-s[a_].sum(1)/np.maximum(m[a_].sum(1),1); print(f'   {nm}: {av(i):+.2f} -> {av(j):+.2f}, change {d:+.2f} (90% {np.percentile(v,5):+.1f} to {np.percentile(v,95):+.1f}); shuffled days fall this much {(pd_<=d+1e-9).mean():.3f}')
    t=np.arange(base,base+30); cmp('first 10 to last 10',t[:10],t[20:]); cmp('first 15 to last 15',t[:15],t[15:]); cmp('early 16 to last 30',np.arange(base),t); cmp('first 23 to last 23 of 46',np.arange(23),np.arange(23,46))
    def slope(s_,m_,x): 
        mu=s_.sum(-1,keepdims=True)/m_.sum(-1,keepdims=True); xb=(m_*x).sum(-1,keepdims=True)/m_.sum(-1,keepdims=True); return ((x-xb)*(s_-mu*m_)).sum(-1)/((x-xb)**2*m_).sum(-1)
    for nm,i in(('30',t),('46',np.arange(len(al)))):
        x=np.arange(len(i)).astype(float); b0=slope(s[i],m[i],x); P=np.argsort(rng.random((20000,len(i))),1); pp=slope(s[i][P],m[i][P],x); bo=rng.integers(0,len(i),(20000,len(i))); bs=slope(s[i][bo],m[i][bo],x[bo]); print(f'   steady line over {nm} sessions: {b0*10:+.2f} % a trade per ten sessions (90% {np.percentile(bs,5)*10:+.2f} to {np.percentile(bs,95)*10:+.2f}); shuffled days fall this fast {(pp<=b0).mean():.3f}')
    last=t[15:]; q=last[rng.integers(0,15,(20000,15))]; v=s[q].sum(1)/m[q].sum(1); print('   last 15 above zero? chance by luck',np.mean(v-av(last)>=av(last)).round(3))
    # largest fall anywhere: any cut of 46 days
    def worst(S_,M_): c1=np.cumsum(S_,-1);n1=np.cumsum(M_,-1); f=c1/np.maximum(n1,1)-(c1[...,-1:]-c1)/np.maximum(n1[...,-1:]-n1,1); return f[...,9:-10].max(-1)
    i=np.arange(len(al)); P=np.argsort(rng.random((10000,len(i))),1); print('   largest before-minus-after gap at any date',worst(s[i],m[i]).round(2),'shuffled as large',(worst(s[P],m[P])>=worst(s[i],m[i])).mean().round(3))
    i=t; P=i[np.argsort(rng.random((10000,30)),1)]; print('   the same inside the 30',worst(s[i],m[i]).round(2),'shuffled as large',(worst(s[P],m[P])>=worst(s[i],m[i])).mean().round(3))
