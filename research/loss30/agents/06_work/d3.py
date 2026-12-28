import sys,json; sys.path[:0]=['D:/ApexOptions/research/loss30','D:/ApexOptions/research/shadow30/agents/06_work']; import tools as L
import numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore'); from simx import run,BASE,CUSH; import bench as B
W='D:/ApexOptions/research/loss30/agents/06_work/'; X=pd.read_pickle(W+'X.pkl'); F=L.facts()
FB=['t28_fill','t28_core_fill','t28_d46_fill']; RB=['t28_mh15','t28_ivfall','t28_fwd']; PB=['t28_mh15','t28_ts','t28_tt8','t28_ivfall']
rng=np.random.default_rng(6); RU=[]; SM=[]
def dayp(day,c,ds): return pd.Series(c.values,index=day.values).groupby(level=0).apply(lambda v:((1+v/100).prod()-1)*100).reindex(ds).fillna(0)
def rec(idea,st,book,x,new,filt=False,extra=None):
    """x: trades in time order, new: new result per trade (nan = refused). extra: added trades (day,cost)"""
    for per,ds in (('last30',L.L30),('early16',L.E16)):
        g=x[x.period==per]; n=new[g.index]; a=dayp(g.day,g.cost,ds); k=n.notna(); dd=g.day[k]; cc=n[k]
        if extra is not None and len(extra): e=extra[extra.day.isin(ds)]; dd=pd.concat([dd,e.day]); cc=pd.concat([cc,e.cost])
        b=dayp(dd,cc,ds); z=b-a; ch=((n-g.cost).abs()>.01)|n.isna(); cd=g.day[ch].value_counts().reindex(ds).fillna(0)
        RU.extend(dict(idea=idea,setting=st,book=book,day=d,old_day_pct=round(a[d],3),new_day_pct=round(b[d],3),changed_trades=int(cd[d])) for d in ds)
        m=z.values[rng.integers(0,len(z),(3000,len(z)))].mean(1); pct=np.nan
        if filt and ch.sum():
            ix=g.day.map({d:i for i,d in enumerate(ds)}).values; lg=np.log1p(g.cost.values/100); pr=[]
            for _ in range(1000):
                q=lg.copy(); q[rng.choice(len(g),int(ch.sum()),replace=False)]=0
                pr.append((100*np.expm1(np.bincount(ix,q,len(ds)))).mean()-a.mean())
            pct=(np.array(pr)<z.mean()).mean()*100
        SM.append(dict(idea=idea,set=st,book=book,per=per,chg=int(ch.sum()),chd=int((cd>0).sum()),old_of_chg=round(g.cost[ch].mean(),2),new_of_chg=round(n[ch].mean(),2),kept_avg=round(cc.mean(),2),old_avg=round(g.cost.mean(),2),day_gain=round(z.mean(),2),lo=round(np.percentile(m,5),2),hi=round(np.percentile(m,95),2),odd=round(z[::2].mean(),2),even=round(z[1::2].mean(),2),wo_best=round((z.sum()-z.max())/(len(z)-1),2),
            win_lost=int(((g.cost>0)&~(n>0)).sum()),los_saved=int(((g.cost<=0)&~(n<=0)).sum()),beats_rnd=pct))
get=lambda b:X[X.book==b].sort_values('t_in')
# refusals
def ref(idea,st,b,x,m): n=x.cost.copy(); n[m]=np.nan; rec(idea,st,b,x,n,True)
for b in FB+RB:
    x=get(b); kd='fill' if b in FB else 'ret'; k=x.kind==kd
    for v in ((6,9,12) if kd=='fill' else (15,20,30)): ref('1_stretch',f'{kd}>{v}%',b,x,k&(x.vs_avg10>v))
    for v in (0,1,3): ref('2_break_price',f'{kd}>{v}%',b,x,k&(x.brk>v))
    for v in (8,12,16): ref('8_real_run',f'{kd} run>={v}',b,x,k&(x.run<v))
    if kd=='fill':
        for v in (15,30,45): ref('6_chop',f'{v}min',b,x,k&(x.opp<v))
c=F[F.book=='random_entry'].sort_values('t_in')
for v in (6,9,12,15,20,30): ref('1_stretch_CONTROL',f'>{v}%','random_entry',c,c.vs_avg10>v)
# exits: walk each day once
fil=X[(X.kind=='fill')&X.book.isin(FB)]; pb=X[(X.kind=='pb')&X.book.isin(PB)]; new={}
def out(D,r,j): 
    k=D.ix[B.key(r)]; s=j+1
    while s<B.N-2 and not D.bid[k,s]>0: s+=1
    return (D.bid[k,s]/D.ask[k,D.sec(r.t_in)]-1)*100-B.FEES
for day in L.ALL:
    D=B.day(day); sp=pd.Series(D.spot).ffill().values
    for q,kind in ((fil[fil.day==day],'f'),(pb[pb.day==day],'p'),(c[c.day==day],'c')):
        for r in q.itertuples():
            i,z=D.sec(r.t_in),min(D.sec(r.t_out),B.N-5); d=1 if r.rr=='CE' else -1; s=sp[i+1:z]*d
            for v in (5,10,15):
                if kind=='p': continue
                lv=(r.lvl if kind=='f' else sp[i])*d
                h=np.where(s<=lv-v)[0]
                if len(h): new[(r.Index,'L',v)]=out(D,r,i+1+int(h[0]))
            for v in (8,12,16):
                if kind=='f': continue
                e=(r.ext_px if kind=='p' else sp[i]+d*12)*d
                if not np.isfinite(e) or not len(s): continue
                bm=np.maximum.accumulate(s); h=np.where((bm>=e-3)&(bm-s>=v))[0]
                if len(h): new[(r.Index,'E',v)]=out(D,r,i+1+int(h[0]))
def ap(x,t,v): return pd.Series([new.get((i,t,v),x.cost[i]) for i in x.index],index=x.index)
for b in FB:
    for v in (5,10,15): rec('3_level_lost',f'{v}pt',b,get(b),ap(get(b),'L',v))
for b in PB:
    for v in (8,12,16): rec('7_old_extreme',f'{v}pt',b,get(b),ap(get(b),'E',v))
for v in (5,10,15): rec('3_level_lost_CONTROL',f'{v}pt','random_entry',c,ap(c,'L',v))
for v in (8,12,16): rec('7_old_extreme_CONTROL',f'{v}pt','random_entry',c,ap(c,'E',v))
# 4 filler yields
for b,m in zip(FB,('t28_gap','t28_core','t28_d46')):
    g=F[(F.book==m)&F.ep_type.eq('SPOT-PULLBACK')]; x=get(b); n=x.cost.copy(); ex=[]
    for r in g.itertuples():
        q=x[(x.day==r.day)&(x.kind=='fill')&(x.t_in<r.t_in)&(x.t_out>r.t_in)]
        if len(q) and not len(x[(x.day==r.day)&(x.kind=='pb')&((x.t_in-r.t_in).abs()<90)&(x.rr==r.rr)]):
            f=q.iloc[0]; n[f.name]=out(B.day(r.day),f,B.day(r.day).sec(r.t_in)); ov=x[(x.day==r.day)&(x.t_in>=r.t_in)&(x.t_in<r.t_out)]; n[ov.index]=np.nan
            ex.append(dict(day=r.day,cost=r.cost,filler_old=f.cost,filler_new=n[f.name],t=r.t_in))
    ex=pd.DataFrame(ex); print(b,ex.round(2).to_string() if len(ex) else ''); rec('4_filler_yields','on',b,x,n,False,ex)
pd.DataFrame(RU).to_csv(W+'rules.csv',index=False); S=pd.DataFrame(SM); S.to_csv(W+'summary.csv',index=False)
pd.set_option('display.width',330); pd.set_option('display.max_columns',40); print(S.to_string(index=False))
