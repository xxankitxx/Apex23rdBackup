import sys,re,numpy as np,pandas as pd
F=pd.read_pickle('D:/ApexOptions/research/loss30/agents/17_work/x.pkl'); pd.set_option('display.width',230); pd.set_option('display.max_columns',30)
Lp=lambda x:x[x.period=='last30']; T=Lp(F); acct=T.book.str.startswith('conductor')|T.book.str.startswith('trial_')
print('delay>10',F[F.fill_delay>10][['day','book','t_in','fill_delay','maxgap','late','cost']].to_string()[:1800]); print('delay>3',(F.fill_delay>3).groupby(F.period).sum().to_dict(),'late flag',F.late.sum())
dom=F.book.str.match(r'^(m\d|gap\d|futures_only)')
x=F[dom]; print('DOMINO',len(x),'sig iv None',x.ivr_sig.isna().groupby(x.period).sum().to_dict(),'sig>1.5',x[x.ivr_sig>1.5].groupby(['book']).size().to_dict(),'fill>1.5',x[x.ivr_fill>1.5].groupby('book').size().to_dict(), x[x.ivr_fill>1.5][['day','cost','ivr_sig','ivr_fill']].drop_duplicates().to_string()[:900])
c9=['c20_9y','ts_c20_9y','tp_c20_9y','fx_c20_9y','fr_c20_9y','rx_c20_9y','lw_c20_9y','pgb_c20_9y','pm_c20_9y','st15_c20_9y']; der=['noise_brk','ec_noise_brk','itm_vw','thr_hw','thr_sis','ch_break','orbfade','fade20','fade60','fade60x','fade3x']; c9x=['c20_9x','c20_9t','c20_9v','c20_9e','c20_9h','c20_9s','c20_8x','c20_9x_r002','c20_9x_r004']
for n,bs in(('c20_9y own check',c9),('derived, bypass',der),('c20_9x no median check',c9x),('adv/sq/rev',['adv_expand','sq_expand','rev_fbreak','summit_turn']),('everything',list(F.book.unique()))):
    y=F[F.book.isin(bs)]; r=y[y.volup>3.5]; u=r.drop_duplicates('trade'); print('VOLRICH',n,'trades',len(y),'over3.5',len(r),'distinct',len(u),'days',u.day.nunique(),'lost',(u.cost<=0).sum(),'avg',u.cost.mean().round(2),'by book',r.groupby('book').size().to_dict() if len(bs)<30 else '')
c=F[F.book.isin(c9+der+c9x+['adv_expand','sq_expand','rev_fbreak','summit_turn'])]
for n,z in(('council',c),('all',F)): print('BAND',n,'<20',(z.entry2<20).sum(),z[z.entry2<20].drop_duplicates('trade')[['day','book','entry2','cost']].describe().T.to_string() if (z.entry2<20).any() else '','>600',(z.entry2>600).sum(), z[z.entry2<20].groupby('book').size().to_dict())
# nohigh
for b in('t28_nohigh','t28_cheap'):
    y=F[F.book==b]; m=(y.s_bid+y.s_ask)/2; r=m>=y.hi5*.98; print(b,len(y),'within 2 % of 5-min high at signal:',y[r].groupby('ep_type').size().to_dict(),'all',y.groupby('ep_type').size().to_dict(), 'paid within',(y.pay>=y.hi5*.98).sum())
# reentry
par='t28_d46 t28_gap t28_dur20 t28_core t28_all t28_nohigh t28_req t28_cheap t28_cheapK t28_ts t28_fill t28_core_fill t28_d46_fill t28_gap_ts t28_ivfall t28_bidpile t28_st20 t28_fwd t28_mh15 t28_tt8 lvl_trail_re lvl_trail_rx lvl_trail_rx_c10 lvl_trail_rx_be'.split()
def re_(bs):
    out=[]
    for (d,b),g in F[F.book.isin(bs)].sort_values('t_in').groupby(['day','book']):
        g=g.to_dict('records')
        for p,q in zip(g,g[1:]):
            if p['rr']==q['rr'] and q['trig_t']-p['t_out']<=1800 and re.search('TRAIL|LOCK',str(p['reason'])): out.append(dict(ix=0,day=d,book=b,same=p['strike']==q['strike'],cap=p['exit'],sig=q['trigger_ltp'],paid=q['pay'],ent=q['entry2'],cost=q['cost'],trade=q['trade'],dt=q['trig_t']-p['t_out'],delta=q['delta'],period=q['period']))
    return pd.DataFrame(out)
z=re_(par); print('REENTRY paper books',len(z),'signal>=cap',(z.sig>=z.cap).sum(),'filled print>=cap',(z.ent>=z.cap).sum(),'ask>=cap',(z.paid>=z.cap).sum()); v=z[(z.sig<z.cap)&(z.paid>=z.cap)].drop_duplicates('trade'); print(' slipped distinct',len(v),v.day.nunique(),v.cost.describe().round(2).to_dict()); print(z[z.sig>=z.cap].head(8).to_string())
print(' OTM fallback delta<.52',(z.delta.abs()<.52).groupby(z.book).sum().to_dict())
cc=re_(c9+c9x+der+['adv_expand','sq_expand']); w=cc[cc.paid>=cc.cap]; ww=w[w.same].drop_duplicates('trade'); print('REENTRY council (flag set, never read)',len(cc),'dearer than sale',len(w),'same strike distinct',len(ww),ww.cost.mean(),(ww.cost<=0).sum(),'cheaper same strike',cc[(cc.paid<cc.cap)&cc.same].drop_duplicates('trade').cost.agg(['size','mean']).round(2).to_dict())
print('AGE at signal',(F.w_age>5).groupby(F.period).sum().to_dict(),F[F.w_age>5].groupby('book').size().to_dict(),'cost',F[F.w_age>5].drop_duplicates('trade').cost.agg(['size','mean']).to_dict())
print('OTM delta<.5',F[(F.delta.abs()<.5)].groupby('book').size().sort_values(ascending=False).head(12).to_dict())
u=T.drop_duplicates('trade'); cut={k:u[k].quantile(.8) for k in('move','gap','spread_pct','prem60','vs_avg10','volup','size','iv_chg5')}; print('cuts',{k:round(v,2) for k,v in cut.items()})
for k in cut:
    q=u[k]; h=u[q>=cut[k]]; l=u[q<cut[k]]; t5=u[q>=q.quantile(.95)]; print(f"{k:11s} dear n {len(h)} lost {(h.cost<=0).mean():.2f} avg {h.cost.mean():+.2f} | rest avg {l.cost.mean():+.2f} lost {(l.cost<=0).mean():.2f} | top5% {q.quantile(.95):.2f} avg {t5.cost.mean():+.2f}")
print('signal to fill: move mean',u.move.mean().round(3),'share >1%',(u.move>1).mean().round(3),'>2%',(u.move>2).mean().round(3),'< -1%',(u.move<-1).mean().round(3)); print('by delay',u.groupby(pd.cut(u.fill_delay,[0,.5,1,2,3,11,200])).move.agg(['size','mean',lambda s:(s>2).mean()]).round(3).to_string())
print('iv_late warn',u.iv_late.eq(True).sum(),u[u.iv_late==True].cost.agg(['mean']).to_dict(),'not',u[u.iv_late==False].cost.mean(),'prem_veto',u[u.prem_veto==True].cost.agg(['size','mean']).to_dict())
print('order>shown',(u['size']>1).mean(),'top5 n/a')
