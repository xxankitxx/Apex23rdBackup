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
# first, too loose version of idea 2 (kept only so that every setting tried is in rules.csv)
for b in ['t28_fill','t28_core_fill','t28_d46_fill']:
    o=base(b,'T'); x=J[(J.book==b)&(J.per=='T')]; drop=[]
    for d,g in x.sort_values('i0').groupby('day'):
        sp=B.day(d).spot; last=None
        for r in g.itertuples():
            dr=1 if r.rr=='CE' else -1; i,j=int(r.i0),int(r.i1)
            if r.kind=='fill' and last and last[0]==dr:
                w=sp[last[2]:i+1]*dr
                if len(w)==0 or not np.nanmax(w)>last[1]*dr: drop.append(r.n); continue
            w=sp[i:j+1]*dr; last=(dr,np.nanmax(w)*dr,j)
    rec('2_swing_rule_fillers','first_loose_version',b,o,o[~o.n.isin(drop)],True)
R=pd.read_csv('rules.csv'); R=R[R.setting!='first_loose_version']; pd.concat([R,pd.DataFrame(RU)]).to_csv('rules.csv',index=False); print(pd.DataFrame(SM)[['set','book','n','day_gain','odd','even']])
