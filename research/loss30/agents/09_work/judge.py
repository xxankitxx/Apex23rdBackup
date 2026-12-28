import sys; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L, pandas as pd, numpy as np, pickle
Y=pd.read_pickle('D:/ApexOptions/research/loss30/agents/09_work/feat.pkl'); BK='adv_expand ch_break sq_expand rev_fbreak noise_brk ec_noise_brk itm_vw summit_turn random_entry'.split(); L30,E16=L.L30,L.E16; ROWS=[]
Y['cap']=(Y.ask/Y.trigger_ltp-1)*100
print('LOSS SPLIT, last 30: trades | nifty part, rest (decay, volatility, delta error), cost'); T=Y[Y.period=='last30']
for b in BK:
    t=T[T.book==b]
    for nm,q in (('all',t),('STRAIGHT',t[t.how=='STRAIGHT']),('other losers',t[(t.cost<=0)&(t.how!='STRAIGHT')]),('won',t[t.cost>0])):
        if len(q): print(f"{b:13}{nm:13}{len(q):4} cost {q.cost.mean():6.1f} nifty {q.part_nifty.mean():6.1f} rest {q.part_rest.mean():6.1f} | Nifty pts 60s before {q.nb60.mean():5.1f} 5m {q.nb300.mean():5.1f} 15m run {q.run15.mean():5.1f} | after 10s {q.na10.mean():5.1f} 30s {q.na30.mean():5.1f} 60s {q.na60.mean():5.1f} best {q.mfeN.mean():5.1f} at sale {q.nz.mean():6.1f} | not Nifty (rest<-half) {((q.part_rest<.5*q.cost)&(q.cost<0)).sum()} hold {q.hold_min.mean():4.1f} expl60 {q.expl60.mean():4.1f}")
def day(v,d,ds): return pd.Series(v).groupby(np.asarray(d)).apply(lambda x:((1+x/100).prod()-1)*100).reindex(ds).fillna(0)
rng=np.random.default_rng(3)
def test(idea,s,b,keep=None,new=None,lab=None):
    out=[]
    for per,ds in (('30',L30),('E16',E16)):
        t=Y[(Y.book==b)&Y.day.isin(ds)].sort_values('t_in')
        if len(t)<3: continue
        o=day(t.cost.values,t.day,ds); 
        if keep is not None:
            k=keep(t).values; w=np.where(k,t.cost,0.); ch=~k
        else: w=new(t).values; ch=(np.abs(w-t.cost.values)>1e-9)
        n=day(w,t.day,ds); z=(n-o).values; c=pd.Series(ch).groupby(t.day.values).sum().reindex(ds).fillna(0)
        rnd=''
        if keep is not None and ch.sum() and ch.sum()<len(t):
            v=t.cost.values/100; di=pd.Categorical(t.day,categories=ds).codes; base=np.log1p(v); G=[]
            for _ in range(1000):
                x=base.copy(); x[rng.choice(len(t),ch.sum(),replace=False)]=0; G.append((np.exp(np.bincount(di,x,minlength=len(ds)))-1).mean()*100)
            rnd=f"random drop {np.mean(G)-o.mean():+.2f}, as good {np.mean(np.array(G)>=n.mean()-1e-9)*100:.0f}%"
        L_s=((t.cost<=0).values&ch).sum(); W_s=((t.cost>0).values&ch).sum()
        res=f"[{per}] ch {ch.sum()} ({c.gt(0).sum()}d) losers {L_s} winners {W_s} avg-ch {t.cost.values[ch].mean() if ch.any() else 0:+.2f}>{w[ch].mean() if ch.any() else 0:+.2f} lost {(t.cost<=0).sum()}>{(w<0).sum()} day {o.mean():+.2f}>{n.mean():+.2f} odd {z[::2].mean():+.2f} even {z[1::2].mean():+.2f} nobest {(z.sum()-z.max())/(len(z)-1):+.2f} {rnd}"
        out.append(res)
        if b!='random_entry':
            for q in ds: 
                ROWS.append((idea,s,b,q,round(o[q],3),round(n[q],3),int(c[q])))
    print(f"{idea} {s:6}{b:13}",'\n      '.join(out))
for b in BK:
    print('\n===',b)
    for q in (1,2,3): test('1 PANIC',f'>{q}%',b,keep=lambda t:~(t.expl60>q))
    for q in (.3,.6,1.): test('2 PRICE CAP',f'>{q}%',b,keep=lambda t:~(t.cap>q))
    for q in (1,2,4):
        test('3 LIMIT',f'-{q}%',b,new=lambda t:t[f'lim{q}'].fillna(0))
    for q in (60,120,180): test('4 PROOF',f'{q}s',b,new=lambda t:t[f'prf{q}'])
A=Y[(Y.book=='adv_expand')]
print('\nadv: bn300',A.bn300.describe().round(3).to_dict())
for q in (1,.75,.5): test('8 ADV-LAG',f'<={q}','adv_expand',keep=lambda t:(t.bn300.isna()|t.mv300.isna()|((t.mv300/257.)<=q*t.bn300)))
# pooled filter table, distinct trades
P=Y[(Y.book!='random_entry')].drop_duplicates('trade'); 
for per in ('last30','early16'):
    p=P[P.period==per]; print('\nPOOLED',per,len(p),'avg',round(p.cost.mean(),2))
    for nm,m in [(f'panic>{q}',p.expl60>q) for q in (1,2,3)]+[(f'cap>{q}',p.cap>q) for q in (.3,.6,1.)]+[(f'limit{q} MISSED',p[f'lim{q}'].isna()) for q in (1,2,4)]+[('iv_rise>.05',p.iv_rise>.05),('spread top',p.spread_pct>.27),('prem60>8',p.prem60>8),('vs_avg10>10',p.vs_avg10>10),('run15>40',p.run15>40)]:
        q=p[m]; k=p[~m]; ds=sorted(p.day.unique()); od=set(ds[::2])
        print(f"  {nm:16} refused {len(q)} on {q.day.nunique()}d avg {q.cost.mean():+.2f} lost {(q.cost<=0).mean()*100:.0f}% sum {q.cost.sum():+.0f} winners>15 {(q.cost>15).sum()} | odd {q[q.day.isin(od)].cost.mean():+.2f} even {q[~q.day.isin(od)].cost.mean():+.2f} | kept {k.cost.mean():+.2f} lost {(k.cost<=0).mean()*100:.0f}%")
pickle.dump(ROWS,open('D:/ApexOptions/research/loss30/agents/09_work/rows1.pkl','wb'))
