from simx import *
import warnings; warnings.filterwarnings('ignore')
J=pd.read_pickle('J.pkl').reset_index(); S=pd.read_pickle('s1.pkl'); V=pd.read_pickle('rv.pkl').set_index('n'); rng=np.random.default_rng(3)
SW=S.pivot(index='n',columns='set',values='s'); IW=S.pivot(index='n',columns='set',values='i'); BASE0=B.day(Q.L30[0]).base
J['i0']=[int(r.t_in)-pd.Timestamp(r.day+' 09:00',tz='Asia/Kolkata').timestamp() for r in J.itertuples()]; J['i1']=[int(r.t_out)-pd.Timestamp(r.day+' 09:00',tz='Asia/Kolkata').timestamp() for r in J.itertuples()]
def seq(x):  # x: day,i,s,net,n -> drop purchases made while still in a trade
    out=[]
    for _,g in x.sort_values(['day','i']).groupby('day'):
        e=-1
        for r in g.itertuples():
            if r.i>=e: out.append(r); e=r.s
    return pd.DataFrame(out)[['day','i','s','net','n']] if out else x.iloc[:0]
def day(x,ds): return x.sort_values(['day','i']).groupby('day').net.apply(lambda v:((1+v/100).prod()-1)*100).reindex(ds).fillna(0)
RU=[];SM=[]
def rec(idea,st,book,old,new,filt=False,per='T'):
    ds=Q.L30 if per=='T' else Q.E16; a,b=day(old,ds),day(new,ds); z=(b-a)
    mo=old.set_index('n').net; mn=new.set_index('n').net; 
    ch={d:0 for d in ds}
    for n in set(mo.index)|set(mn.index):
        if n not in mo or n not in mn or abs(mo[n]-mn[n])>.01: ch[(old if n in mo else new).set_index('n').day[n]]+=1
    if per=='T': RU.extend(dict(idea=idea,setting=st,book=book,day=d,old_day_pct=round(a[d],3),new_day_pct=round(b[d],3),changed_trades=ch[d]) for d in ds)
    pct=np.nan
    if filt:
        k=len(old)-len(new); r=[]
        for _ in range(200): r.append((day(old.drop(old.sample(k,random_state=int(rng.integers(1e9))).index),ds)-a).mean())
        pct=(np.array(r)<z.mean()).mean()*100; med=np.median(r)
    m=np.array([z.values[rng.integers(0,len(z),len(z))].mean() for _ in range(2000)])
    win=len([n for n in mo.index if mo[n]>0 and (n not in mn or mn[n]<=0)]); los=len([n for n in mo.index if mo[n]<=0 and (n not in mn or mn[n]>0)])
    SM.append(dict(idea=idea,set=st,book=book,per=per,old_tr=round(old.net.mean(),2),new_tr=round(new.net.mean(),2),n=len(new),day_gain=round(z.mean(),2),lo=round(np.percentile(m,5),2),hi=round(np.percentile(m,95),2),odd=round(z[::2].mean(),2),even=round(z[1::2].mean(),2),wo_best=round((z.sum()-z.max())/(len(z)-1),2),chg=sum(ch.values()),chd=sum(v>0 for v in ch.values()),winlost=win,lossaved=los,beats_rand=pct,rand_med=round(med,2) if filt else np.nan))
def base(b,p): x=J[(J.book==b)&(J.per==p)]; return pd.DataFrame(dict(day=x.day,i=x.i0,s=x.i1,net=x.cost,n=x.n))
def sims(b,p,st,kind=None,ob='base'):
    x=J[(J.book==b)&(J.per==p)]; q=x[st].copy(); s=x.n.map(SW[st]); i=x.n.map(IW[st]); 
    if kind=='fill': m=x.kind!='fill'; q[m]=x.cost[m]; s[m]=x.i1[m]; i[m]=x.i0[m]
    r=pd.DataFrame(dict(day=x.day,i=i,s=s,net=q,n=x.n)); return seq(r[r.net.notna()])
FB=['t28_fill','t28_core_fill','t28_d46_fill']
for p in 'TE':
    for st in ['ts','mh15','tt8','st20','cushion']: rec('1_exit_same_entries',st,'t28_gap',sims('t28_gap',p,'base'),sims('t28_gap',p,st),per=p)
    for st in ['tt8+mh15','tt8+ts','tt8+mh15+ts']: rec('6_two_exits',st,'t28_gap',sims('t28_gap',p,'base'),sims('t28_gap',p,st),per=p)
    for b in FB:
        o=base(b,p); x=J[(J.book==b)&(J.per==p)]; c='c' if b=='t28_fill' else ''
        rec('0_drop_all_fillers','none',b,o,o[~o.n.isin(x.n[x.kind=='fill'])],True,p)
        drop=[]
        for d,g in x.sort_values('i0').groupby('day'):
            sp=B.day(d).spot; last=None
            for r in g.itertuples():
                dr=1 if r.rr=='CE' else -1; i,j=int(r.i0),int(r.i1)
                if r.kind=='fill' and last and last[0]==dr:
                    w=sp[last[2]:i+1]*dr
                    if len(w)==0 or not np.nanmax(w)>last[1]*dr: drop.append(r.n); continue
                w=sp[i:j+1]*dr; last=(dr,np.nanmax(w)*dr,j)
        rec('2_swing_rule_fillers','on',b,o,o[~o.n.isin(drop)],True,p)
        fl=x[x.kind=='fill']
        for st,k in (('45min',fl.m45>0),('day',fl.mday>0),('both',(fl.m45>0)&(fl.mday>0))): rec('3_filler_with_trend',st,b,o,o[~o.n.isin(fl.n[~k])],True,p)
        ref=sims(b,p,'f10/7'+c,'fill')
        for st in ['f15/7'+c,'f20/10'+c,'ftrail']: rec('4_filler_bracket',st,b,ref,sims(b,p,st,'fill'),per=p)
        for st in ['w3','w5','w8']: rec('5_filler_waits',st,b,ref,sims(b,p,st,'fill'),per=p)
    for b in ['t28_gap','t28_tt8','t28_mh15']:
        o=base(b,p); x=J[(J.book==b)&(J.per==p)]; v=V[V.index.isin(x.n)&V.rev.notna()]
        for st,q in (('any_stop',v),('past_origin',v[v.orig])):
            a=pd.DataFrame(dict(day=q.index.map(J.set_index('n').day),i=q.ri,s=q.rs,net=q.rev,n=q.index+1e6)); rec('7_other_side_after_stop',st,b,o,seq(pd.concat([o,a])),per=p)
    o=base('t28_fwd',p); x=J[(J.book=='t28_fwd')&(J.per==p)&(J.kind=='pb')]; al=(x.same>0)
    for st,k in (('index>=45%',al&(x.gb>=.45)),('index>=50%',al&(x.gb>=.5)),('index 50-78%',al&x.gb.between(.5,.78))): rec('8_fwd_index_confirms',st,'t28_fwd',o,o[~o.n.isin(x.n[~k])],True,p)
pd.DataFrame(RU).to_csv('rules.csv',index=False); X=pd.DataFrame(SM); X.to_csv('summary.csv',index=False); pd.set_option('display.width',300); pd.set_option('display.max_columns',40); print(X.to_string())
print('=== facts')
for b in ['t28_fill','t28_fwd','t28_tt8']:
    x=J[(J.book==b)&(J.per=='T')]; c=J[(J.book==b)&J.reason.str.startswith('EARLY')]; print(b,'first cushion',c.day.min() if len(c) else None); 
    q=Q.daily(x); print(' day sum',q.sum().round(1),'best',q.max().round(1),q.idxmax(),'wo best',((q.sum()-q.max())/len(q)).round(2),'trade avg wo best2',((x.cost.sum()-x.cost.nlargest(2).sum())/(len(x)-2)).round(2))
x=J[(J.book=='t28_fill')]; print(x[x.cost>14][['day','kind','rr','strike','cost','reason']].to_string())
f=J[(J.book=='t28_fwd')&(J.per=='T')]; g=J[(J.book=='t28_gap')&(J.per=='T')]
near=[]
for r in f.itertuples():
    q=g[(g.day==r.day)&(g.rr==r.rr)&((g.t_in-r.t_in).abs()<=60)]; near.append(len(q)>0)
f['near']=near; f['w']=np.where(f.day<'2026-11-28','to 27 Nov','from 28 Nov'); print(f.groupby(['kind','near']).cost.agg(['size','mean']).round(2)); print(f.groupby(['kind','w'])[['ret','cost']].agg(['size','mean']).round(2)); print(f.groupby('day').cost.agg(['size','mean','sum']).round(1).sort_values('sum').head(8))
bad={'2026-11-25','2026-12-01','2026-12-10','2026-11-13','2026-12-03'}
for b in FB+['t28_fwd','t28_tt8','t28_mh15','t28_gap']:
    x=J[(J.book==b)&(J.per=='T')&~J.day.isin(bad)]; print(b,'without fault days',len(x),x.cost.mean().round(2),Q.daily(x).mean().round(2))
