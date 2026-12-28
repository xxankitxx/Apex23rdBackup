from sim import *; import pickle
res={k:v.astype({'cost':float,'t_in':float,'t_out':float,'day':str,'key':str}) for k,v in pickle.load(open('res.pkl','rb')).items()}; t=pd.read_pickle('tall.pkl'); rng=np.random.default_rng(5); rows=[]
g=lambda b,n: (lambda j:f"day gain {j['day_gain']:+.2f} ({j['range90'][0]:+.2f} to {j['range90'][1]:+.2f}) odd {j['odd']:+.2f} even {j['even']:+.2f} no best {j['gain_without_best_day']:+.2f} better {j['days_better']} worse {j['days_worse']}")(Q.judge(b,n))
def add(idea,st,bk,b,n):
    a=Q.daily(b).reindex(Q.L30).fillna(0); c=Q.daily(n).reindex(Q.L30).fillna(0); kb=set(zip(b.day,b.key,b.t_in.round(),b.cost.round(2))); kn=set(zip(n.day,n.key,n.t_in.round(),n.cost.round(2)))
    for d in Q.L30: rows.append((idea,st,bk,d,round(a[d],4),round(c[d],4),len({z for z in kb^kn if z[0]==d})))
for w in('L30','E16'):
    ds=Q.L30 if w=='L30' else Q.E16
    for p in P:
        b=res[(w,p,'base',None,'pool')]; d=Q.daily(b) if len(b) else pd.Series(dtype=float); print(w,p,'base trades',len(b),'lost',(b.cost<=0).sum(),'avg %.2f'%b.cost.mean(),'days',len(d),'losing',(d<=0).sum(),'day avg %.2f'%d.reindex(ds).fillna(0).mean(),'without best day %.2f'%d.reindex(ds).fillna(0).sort_values()[:-1].mean())
    for k,n in res.items():
        if k[0]!=w or k[2]=='base': continue
        b=res[(w,k[1],'base',None,'pool')]; nw=n[n.kind.isin(['late','new','last','first'])]; cut=n[n.kind=='cut']
        print(w,k[1:], 'new/changed',len(nw),'on',nw.day.nunique(),'days lost',(nw.cost<=0).sum(),'avg %.2f'%nw.cost.mean() if len(nw) else '',('cut %d at %.2f, uncut same trades %.2f'%(len(cut),cut.cost.mean(),b.merge(cut[['day','key','t_in']],on=['day','key','t_in']).cost.mean())) if len(cut) else '',g(b,n) if len(b) else '')
        if w=='L30': add(f'N1_late_join' if k[2]=='late' else 'N2_switch' if k[2]=='switch' else 'N3_twin_out',f'{k[3] if k[3] else k[2]}'+('' if k[4]=='pool' else '_control_'+k[4]),'rebuilt_'+k[1],b,n)
# N3 control: random_entry held longer / shorter by the same minutes
re=t[(t.book=='random_entry')&t.day.isin(Q.L30)]
for m in('last','first'):
    b=res[('L30','C5','base',None,'pool')]; n=res[('L30','C5',m,None,'pool')]; x=n[n.kind==m].merge(b[['day','key','t_in','t_out','cost']],on=['day','key','t_in'],suffixes=('','_o')); dt=(x.t_out-x.t_out_o).values
    print(m,'changed',len(x),'old avg %.2f new %.2f'%(x.cost_o.mean(),x.cost.mean()),'losers saved',((x.cost_o<=0)&(x.cost>0)).sum(),'winners lost',((x.cost_o>0)&(x.cost<=0)).sum(),'minutes median %.1f'%np.median(dt/60)) if len(x) else None
    ch=[]
    for d,q in re.groupby('day'):
        if not len(dt): break
        D=B.day(d)
        for r in q.itertuples():
            v=rng.choice(dt); s=int(np.clip(r.t_out+v,r.t_in+5,D.base+B.N-60))-D.base
            if r.key in D.ix and r.ask>0: ch.append((px(D,D.ix[r.key],s,'b')[0]/r.ask-1)*100-B.FEES-r.cost)
    print('  control random_entry, same shift: change per trade %.2f, trades %d'%(np.mean(ch),len(ch)))
# N4 cost gate on the accounts
u=t[t.day.isin(Q.L30)]
for a in('conductor_m','conductor_d1','conductor_f4','conductor_f5','random_entry'):
    x=u[u.book==a]
    for th in(.3,.5,.8):
        k=x[x.spread_pct<=th]; r=x[~(x.spread_pct<=th)]; n=len(r); pr=np.mean([rng.choice(x.cost.values,n,False).mean()<=r.cost.mean() for _ in range(3000)]) if n else np.nan
        print('cost gate',a,th,'refused',n,'lost',(r.cost<=0).sum(),'winners lost',(r.cost>0).sum(),'avg %.2f'%r.cost.mean() if n else '','luck %.2f'%pr,g(x,k)); add('N4_cost_gate',str(th)+('_control' if a=='random_entry' else ''),a,x,k)
pd.concat([pd.read_csv('rules_audit.csv'),pd.DataFrame(rows,columns='idea setting book day old_day_pct new_day_pct changed_trades'.split())]).to_csv('rules.csv',index=False)
# fillers against random_entry: trades the filler accounts added
s=pd.read_pickle('sig.pkl'); e=s[s.event=='entry']; F={'conductor_d1':['thr_sis','thr_hw'],'conductor_fd':['fade20','fade60','orbfade'],'conductor_f1':['spot_dc12_t12'],'conductor_f2':['orbfade'],'conductor_f3':['t28_fill'],'conductor_f4':['n02_ctl_mr'],'conductor_f5':['p02_top1'],'conductor_f6':['n02_relax'],'conductor_rt':['c20_9t'],'conductor_candidate':['lvl_trail_re']}
rc=u[u.book=='random_entry'].cost.values
mk=set(zip(e[e.acct=='conductor_m'].day,e[e.acct=='conductor_m'].i))
print('random_entry %d avg %.2f'%(len(rc),rc.mean()))
for a,bk in F.items():
    f=e[(e.acct==a)&e.book.isin(bk)]; f=f[[(d,i) not in mk for d,i in zip(f.day,f.i)]]
    if not len(f): print(a,bk,'added none'); continue
    n=len(f); bs=[rng.choice(rc,n).mean() for _ in range(5000)]; o=u[(u.book==a)&(~u.index.isin([]))]
    print(a,bk,'added',n,'on',f.day.nunique(),'days, lost',(f.cost<=0).sum(),'avg %.2f'%f.cost.mean(),'without best two %.2f'%((f.cost.sum()-f.cost.nlargest(2).sum())/max(1,n-2)),'before costs %.2f'%f.net_before.mean(),'| random entries as good or better: %.2f'%np.mean(np.array(bs)>=f.cost.mean()))
