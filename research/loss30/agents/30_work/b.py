# all_books.csv: my counts, against the researchers' books.csv
import sys,re,numpy as np,pandas as pd,glob
sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L
R='D:/ApexOptions/research/'; W=R+'loss30/agents/30_work/'; F=L.facts(); f=F[F.period=='last30']
A={}
for m in re.finditer(r'^(\d\d)\. .*?\((\d+)\): *(.*)$',open(R+'shadow30/ASSIGN.md').read(),re.M):
    for b in m[3].split(): A[b]=m[1]
c=f.cost<=0; f=f.assign(l=c,st=c&(f.peak_bid<1),gb=c&(f.peak_bid>=5),g10=c&(f.peak_bid>=10),dl=c&f.dear)
g=f.groupby('book').agg(trades=('l','size'),lost=('l','sum'),straight=('st','sum'),gave_back=('gb','sum'),up10_lost=('g10','sum'),dear=('dear','sum'),dear_lost=('dl','sum'),avg=('cost','mean')).round(2)
g['losing_days']=f.groupby(['book','day']).cost.apply(lambda v:(1+v/100).prod()<=1).groupby('book').sum()
B=pd.concat([pd.read_csv(p).assign(src=p.replace('\\','/').split('/')[-2][:2]) for p in sorted(glob.glob(R+'loss30/agents/[0-9][0-9]_work/books.csv')) if p.replace('\\','/').split('/')[-2][:2]<='14'])
B['b0']=B.book.str.split(' ').str[0]; own=B[(B.src!='14')&~B.book.str.contains('yardstick')]
print('rows',len(B),'own-list rows',len(own),'dups',own.b0[own.b0.duplicated()].tolist()); print('assigned books missing from every books.csv',sorted(set(A)-set(own.b0)), 'extra',sorted(set(own.b0)-set(A)))
o=own.set_index('b0'); j=g.join(o[['trades','lost','straight','gave_back','dear_lost']].astype(float),rsuffix='_r',how='left')
for k in ('trades','lost','straight','gave_back','dear_lost'):
    x=j[j[k+'_r'].notna()&(j[k]!=j[k+'_r'])]; print(k,'differs for',len(x),x[[k,k+'_r']+(['up10_lost'] if k=='gave_back' else [])].T.to_string() if len(x) else '')
v=pd.read_csv(R+'shadow30/verdicts.csv').set_index('book'); rf=pd.read_csv(R+'loss30/agents/15_work/refused.csv').set_index('acct'); ac=pd.read_csv(R+'loss30/agents/15_work/accounts.csv').set_index('account')
x=ac.join(g,rsuffix='_m'); print('accounts table diffs',[(k,(x[k]!=x[k+'_m']).sum()) for k in('trades','lost','straight','dear','dear_lost')])
# source book of every account trade: same contract and buy second as a trade of a pattern book
S=f[~f.book.str.startswith(('conductor','trial_'))]; key=lambda d:list(zip(d.day,d.rr,d.strike,d.t_in.round())); src={}
for k,b in zip(key(S),S.book): src.setdefault(k,set()).add(b)
FAM=lambda b:{'07':'Leader','08':'Leader','01':'Pullback family','02':'Opening range family','03':'12-minute breakout','04':'dual/level-trail','05':'t28','06':'t28','09':'expansion/noise breakouts','10':'futures-led','11':'fades/comparison','12':'order-flow/breadth','13':'forecast/transmission'}[A[b]]
rows=[]
for b in A:
    if b not in g.index: rows.append(dict(book=b,agent=A[b],trades=0,lost=0,straight=0,gave_back=0,dear=0,dear_lost=0,main_reason_lost='no trade in the 30 sessions',best_change='none',result='-',verdict='KEEP (no record)' ,checker_note='nothing to judge')); continue
    r=dict(book=b,agent=A[b],**g.loc[b].to_dict())
    if int(A[b])<=13:
        q=o.loc[b]; r.update(main_reason_lost=q.why_straight,best_change=q.best_change,result=q.effect,verdict=q.verdict)
    else:
        x=f[(f.book==b)&f.l]; fam={}
        for k,cst in zip(key(x),x.cost):
            s=src.get(k)
            n='no matching book' if not s else ('Pullback' if 'apex_edge' in s else 'Opening range' if 'spot_orb45' in s else pd.Series([FAM(z) for z in s]).mode()[0]); fam.setdefault(n,[0,0.]); fam[n][0]+=1; fam[n][1]+=cst
        t=sorted(fam.items(),key=lambda z:z[1][1])[:2]; why='; '.join(f'{n}: {a} losers, {s:.0f} %' for n,(a,s) in t)
        rr=rf.loc[b] if b in rf.index else None
        r.update(main_reason_lost='losses copied from its books ('+why+')',best_change='none of its own; its refusals are the only account rule' if rr is not None and rr.refused>0 else 'none (it refuses nothing)',result=(f'refused {int(rr.refused)} trades, {int(rr.ref_lost)} lost, {int(rr.ref_won)} won, average {rr.ref_avg:+.1f} %' if rr is not None and rr.refused>0 else '-'),verdict=v.verdict[b]+' (docs/192)')
    rows.append(r)
Z=pd.DataFrame(rows); Z.to_csv(W+'all_books0.csv',index=False); print(len(Z),Z.book.is_unique); print(Z.verdict.str[:12].value_counts())
Z['v0']=[v.verdict.get(b) for b in Z.book]; print(Z[['book','v0','verdict']][Z.agent.astype(int)<=13].to_string()); print(Z[Z.agent.astype(int)>=14][['book','trades','lost','losing_days','main_reason_lost','result','verdict']].to_string())
