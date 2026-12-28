from lib import *
import pickle,glob,csv
R1,C1=pickle.load(open('live1.pkl','rb')); R2,C2=pickle.load(open('live2.pkl','rb')); H={};HC={};hd=[]
for f in sorted(glob.glob('h_*.pkl')):
    a,b,c=pickle.load(open(f,'rb')); hd+=c
    for k,v in a.items(): H.setdefault(k,[]).extend(v)
    for k,v in b.items(): HC.setdefault(k,[]).extend(v)
df=lambda v:pd.DataFrame(v if v else [],columns=['day','t_in','cost','peak_bid']+(['tag'] if v and 'tag' in v[0] else []))
rows=[]; rng=np.random.default_rng(9)
def dayres(x,ds): return (Q.daily(x) if len(x) else pd.Series(dtype=float)).reindex(ds).fillna(0)
def J(o,n,ds):
    a,b=dayres(o,ds),dayres(n,ds); z=(b-a).values; m=np.array([z[rng.integers(0,len(z),len(z))].mean() for _ in range(3000)]); k=len(z)//2
    return dict(gain=z.mean(),lo=np.percentile(m,5),hi=np.percentile(m,95),odd=z[::2].mean(),even=z[1::2].mean(),h1=z[:k].mean(),h2=z[k:].mean(),nobest=(z.sum()-z.max())/(len(z)-1),up=int((z>1e-9).sum()),dn=int((z<-1e-9).sum()),lossd=(int((a<0).sum()),int((b<0).sum())))
def key(x): return set(zip(x.day,x.t_in.round(0),x.cost.round(3)))
def fmt(r): return ' '.join(f'{k} {v:+.2f}' if isinstance(v,float) else f'{k} {v}' for k,v in r.items())
def rule(idea,st,book,o,n,ctl=None,hist=None,note=''):
    o,n=df(o),df(n); chg=[(d,len(key(o[o.day==d])^key(n[n.day==d]))) for d in Q.L30]
    a,b=dayres(o,Q.L30),dayres(n,Q.L30)
    for d,c in chg: rows.append([idea,st,book,d,round(a[d],3),round(b[d],3),c])
    print(f'\n## {idea} {st} [{book}] {note}')
    for nm,ds in (('L30',Q.L30),('E16',Q.E16)):
        x,y=o[o.day.isin(ds)],n[n.day.isin(ds)]
        if not len(x): continue
        print(f"  {nm}: trades {len(x)}>{len(y)} lost {(x.cost<=0).sum()}>{(y.cost<=0).sum()} avg {x.cost.mean():+.2f}>{y.cost.mean():+.2f} | {fmt(J(x,y,ds))} | changed {len(key(x)^key(y))}")
        if 'tag' in y and (y.tag=='add').any(): z=y[y.tag=='add'].cost; print(f"     added {len(z)} lost {(z<=0).sum()} avg {z.mean():+.2f} without best {(z.sum()-z.max())/max(1,len(z)-1):+.2f}")
    if ctl: print(f'     control same day/side random second: {np.mean(ctl):+.2f} (n {len(ctl)})')
    if hist:
        x,y=df(H.get(hist[0])),df(H.get(hist[1])); print(f"  2yr: trades {len(x)}>{len(y)} lost {(x.cost<=0).sum()}>{(y.cost<=0).sum()} avg {x.cost.mean():+.2f}>{y.cost.mean():+.2f} | {fmt(J(x,y,hd))}")
        if 'tag' in y and (y.tag=='add').any(): z=y[y.tag=='add'].cost; print(f"     added {len(z)} lost {(z<=0).sum()} avg {z.mean():+.2f}; control {np.mean(HC[hist[1]]):+.2f}")
T=pd.concat([Q.early(),Q.t30()]); rec=T[T.book=='spot_orb45']
print('two-year days',len(hd))
for nm,x in (('recorded L30',rec[rec.day.isin(Q.L30)]),('recorded E16',rec[~rec.day.isin(Q.L30)])): print(nm,Q.card(x),'before costs(book price)',round(x.ret.mean(),2))
x=rec[rec.day.isin(Q.L30)]; bad=x[((x.day=='2026-11-25')&(x.rr=='PE'))|x.day.isin(['2026-12-01','2026-12-10','2026-12-14'])]; print('fault trades',bad[['day','rr','cost']].values.tolist())
print('L30 without the 3 false breaks',Q.card(x.drop(bad[bad.day!='2026-12-14'].index))); print('also without 8 Dec',Q.card(x.drop(bad[bad.day!='2026-12-14'].index)[lambda q:q.day!='2026-12-08']))
print('L30 without 8 Dec',Q.card(x[x.day!='2026-12-08'])); s=x.sort_values('cost').cost.values; print('best',s[-4:],'sum',s.sum(),'without best1,2,3',[round(s[:-k].mean(),2) for k in(1,2,3)])
for nm,ds in(('L30',Q.L30),('E16',Q.E16)):
    for k in('used','right'): q=df(R1[k]); q=q[q.day.isin(ds)]; print('rebuilt',nm,k,Q.card(q))
q=df(R1['used']); q=q[(q.day!='2026-12-08')]; print('used, no 8 Dec',Q.card(q[q.day.isin(Q.L30)]))
rule('I1','right','spot_orb45',R1['used'],R1['right'],note='old = range the engine used, new = 1-s tape range')
for k in(5,10): rule('I1',f'b{k}','spot_orb45',R1['right'],R1[f'b{k}'],hist=('right',f'b{k}'))
print('2yr base card',Q.card(df(H['right'])))
print('\nI2 every print, live to 13 Nov'); o,n=df(R1['right_to13nov']),df(R1['bar']); ds=sorted(set(Q.DAYS)&set(x for x in Q.DAYS if x<='2026-11-13')); print(' ',len(o),len(n),o.cost.mean(),n.cost.mean(),fmt(J(o,n,ds)),'days changed',[d for d in ds if key(o[o.day==d])!=key(n[n.day==d])])
for d in Q.L30:
    a,b=dayres(o,Q.L30)[d],dayres(n,Q.L30)[d]; rows.append(['I2','bar_to13nov_only','spot_orb45',d,round(a,3),round(b,3),len(key(o[o.day==d])^key(n[n.day==d]))])
x,y=df(H['second']),df(H['right']); print('  2yr second>every print',Q.card(x),Q.card(y),fmt(J(x,y,hd)))
m=np.array([[a,b] for _,a,b in HC['miss']]); print('  2yr edge missed by the smooth path: hi',np.percentile(m[:,0],[50,90,99]).round(1),'lo',np.percentile(m[:,1],[50,90,99]).round(1))
for ru in RULES: rule(ru[0],str(ru[1]),'spot_orb45',R1['right'],R1[ru],C1[ru],('right',ru))
ft=R2['ft']; ft0=df(ft)
for w in(1800,3600,30000):
    c=C2[('I6',w)]; res=[]
    for ds in(Q.L30,Q.E16):
        base=dayres(ft0[ft0.day.isin(ds)],ds).mean(); g=[]
        for _ in range(200):
            v=0; 
            for day,n,cost,ok in c:
                if day in ds and n: v+=((1+rng.choice(cost,n,replace=False)/100).prod()-1)*100
            g.append(v/len(ds)-base)
        res.append((round(np.mean(g),2),round(np.percentile(g,95),2)))
    y=df(R2[('I6',w)]); dr=ft0[~ft0.t_in.isin(y.t_in)]; print('dropped winners/losers L30',(dr[dr.day.isin(Q.L30)].cost>0).sum(),(dr[dr.day.isin(Q.L30)].cost<=0).sum(),'winners +10',(dr.cost>=9).sum())
    rule('I6',{1800:'30min',3600:'60min',30000:'day'}[w],'spot_ft_prem10',ft,R2[('I6',w)],hist=(('I6',720),('I6',w if w<30000 else 20000)),note=f'same number dropped at random gains (L30, E16; mean, 95%) {res}')
for w in(720,1800,3600,20000): print('2yr',w,'book',Q.card(df(H[('I6',w)])),'random side',round(df(H[('I6c',w)]).cost.mean(),2))
print()
for a in('10/10','20/10','20/20','40/20'):
    y,z=df(R2[('I8',a)]),df(R2[('I8rand',a)]); print('I8',a,'L30',Q.card(y[y.day.isin(Q.L30)]),'random_entry L30/E16',round(z[z.day.isin(Q.L30)].cost.mean(),2),round(z[z.day.isin(Q.E16)].cost.mean(),2))
    if a!='10/10': rule('I8',a,'spot_ft_prem10',R2[('I8','10/10')],R2[('I8',a)],hist=(('I6',720),('I8',a))); print('   2yr random side',round(df(H[('I8c',a)]).cost.mean(),2),'10/10',round(df(H[('I6c',720)]).cost.mean(),2))
of=R2['orbfade']; print()
for a in('mid','far','60min'):
    rule('I7',a,'orbfade',of,R2[('I7',a,'book')]); e=df(R2.get(('I7',a,'early'))); z=df(R2[('I7',a,'ctl')]); h=df(H[('I7',a)]); hc=df(H[('I7c',a)])
    print('   early rebuilt',Q.card(e)); print('   control random side/time live',round(z.cost.mean(),2),len(z),'| 2yr',Q.card(h),'control',round(hc.cost.mean(),2))
w=csv.writer(open('rules.csv','w',newline='')); w.writerow('idea,setting,book,day,old_day_pct,new_day_pct,changed_trades'.split(',')); w.writerows(rows); print(len(rows),'rows',len(rows)/30,'settings')
