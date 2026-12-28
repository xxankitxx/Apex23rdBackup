from a2 import *
import csv
P46=P; Y=pd.concat([pd.read_pickle(f) for f in sorted(glob.glob(W+'y?.pkl'))]); Y=Y[(Y.day<'2026-10-17')&(Y.book=='apex_edge')].reset_index(drop=True); r=np.random.default_rng(77)
# B at the first moment of each half-back state (one per state), and by price/time band
R=pd.concat([pd.read_pickle(W+f'g2_{p}.pkl') for p in range(4)]); s=R[R.st&~R.exp&np.isfinite(R.dl)&np.isfinite(R.cost)].sort_values(['day','i']).reset_index(drop=True); s['new']=(s.i-s.groupby('day').i.shift()).fillna(999)>60; q=s[s.new].reset_index(drop=True)
for c in (0,1): m=(q.dl>c).to_numpy(); print(f'B, first moment of each state, dearer>{c}: in',m.sum(),q.cost[m].mean().round(2),'out',(~m).sum(),q.cost[~m].mean().round(2),gap(q,m))
s['band']=pd.cut(s.i,[0,4500,8100,11700,15300,30000],labels=False)*10+pd.cut(s.f,[0,.6,.7,1],labels=False); s['adj']=s.cost-s.groupby('band').cost.transform('mean')
for c in (0,1): m=(s.dl>c).to_numpy(); k=s.day.isin(L.L30).to_numpy(); od=s.day.str[-1].astype(int).to_numpy()%2==1; print(f'B, same time of day and same give-back, dearer>{c}:',s.adj[m].mean().round(2),s.adj[~m].mean().round(2),gap(s,m,'adj'),'odd/even dates',[round(s.adj[m&o].mean()-s.adj[~m&o].mean(),2) for o in (od,~od)],'30/16',[round(s.adj[m&o].mean()-s.adj[~m&o].mean(),2) for o in (k,~k)])
b=(P.dl>0)&~P.exp; print('dead zone: Pullback refused by B, day/ cost'); print(P[b][['day','t_in','rr','strike','cost','dl','z','how']].assign(t_in=pd.to_datetime(P.t_in,unit='s',utc=True).dt.tz_convert('Asia/Kolkata').dt.strftime('%H:%M:%S')).round(2).to_string())
a=P.z<-1.5; print('A refused'); print(P[a][['day','t_in','rr','strike','cost','dl','z','how']].assign(t_in=pd.to_datetime(P.t_in,unit='s',utc=True).dt.tz_convert('Asia/Kolkata').dt.strftime('%H:%M:%S')).round(2).to_string())
# pass mark: N refused; refused average below -1 %; kept minus refused at least G points; still above 0 without the rule's best (worst-losing) refused trade
def sim(pool,N,K,G,eff=None,n=20000):
    v=pool.to_numpy(float); ok=0
    for _ in range(n):
        x=r.choice(v,N) if eff is None else r.choice(eff,N); y=r.choice(v if eff is None else eff_k,K); ok+=x.mean()<-1 and y.mean()-x.mean()>=G and y.mean()-np.sort(x)[1:].mean()>0
    return round(100*ok/n,1)
ratio=dict(A=(99-19)/19,B=(99-22)/22)
for N in (20,30,40):
    for G in (3,4,5):
        for n_,rt,mk,ymk in (('A',ratio['A'],a,Y.z0<-1.5),('B',ratio['B'],b,(Y.dl>0)&~Y.exp)):
            K=int(N*rt); u=[sim(P.cost,N,K,G),sim(Y.cost,N,K,G)]; eff_k=P.cost[~mk].to_numpy(); w1=sim(P.cost,N,K,G,P.cost[mk].to_numpy()); eff_k=Y.cost[~ymk].to_numpy(); w2=sim(Y.cost,N,K,G,Y.cost[ymk].to_numpy()); print(f'{n_} N={N} gap>={G}: useless passes {u} %; passes if as good as recorded {w1} %, if as good as two years {w2} %')
# rules.csv
acc=X.book.str.startswith(('conductor','trial')); U=X[~acc]; out=[]
def emit(idea,setting,book,T,m):
    x=dday(T,L.ALL); y=dday(T[~m],L.ALL); n=T[m].groupby('day').size()
    for i,d in enumerate(L.ALL): out.append((idea,setting,book,d,round(x[i],2),round(y[i],2),int(n.get(d,0))))
for bk in ('apex_edge','edge_bracket_only','edge_gate_only','spot_pb45','spot_orb45','c20_9y','spot_dc12_t12','t28_gap','t28_all','random_entry','adv_expand','spot_ft_prem10'):
    t=U[U.book==bk].reset_index(drop=True); o=~t.exp
    for c in (-1,-1.25,-1.5,-1.75,-2): emit('A',f'z<{c}',bk,t,t.z<c)
    for c in (-3,-1,0,1,3): emit('B',f'dearer>{c}',bk,t,(t.dl>c)&o)
    emit('C','A or B',bk,t,(t.z<-1.5)|((t.dl>0)&o)); emit('C','A and B',bk,t,(t.z<-1.5)&(t.dl>0)&o)
    for c in (1,1.4,2,3): emit('D',f'ordinary over180>{c}',bk,t,(t.over180>c)&o)
    for c in (10,20,30): emit('F',f'expiry avg10>{c}',bk,t,(t.avg10>c)&t.exp)
    for c in (15,30): emit('F',f'expiry up300>{c}',bk,t,(t.up300>c)&t.exp)
    emit('G','refuse iv_rise>=-.06',bk,t,t.iv_rise>=-.06); emit('G','refuse own IV not falling',bk,t,~(t.div300<0))
base=pd.concat([P.assign(book='apex'),O]); _,x=acct(base,L.ALL)
def ep(idea,st,A2): 
    y=acct(A2,L.ALL)[1]
    for i,d in enumerate(L.ALL): out.append((idea,st,'pair',d,round(x[i],2),round(y[i],2),int(abs(x[i]-y[i])>1e-9)))
for n_,m in (('z<-1.5',a),('dearer>0',b),('A or B',a|b),('expiry avg10>20',(P.avg10>20)&P.exp),('refuse iv_rise>=-.06',P.iv_rise>=-.06)): ep('pair',n_,pd.concat([P[~m].assign(book='apex'),O]))
ep('E','add recorded orbfade',pd.concat([base,U[U.book=='orbfade'].assign(book='fade')]))
csv.writer(open(W+'rules.csv','w',newline='')).writerows([('idea','setting','book','day','old_day_pct','new_day_pct','changed_trades')]+out); print('rows',len(out))
