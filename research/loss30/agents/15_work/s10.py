from lib import *
A,B=load(); f=lambda t:pd.to_datetime(t+19800,unit='s').strftime('%H:%M:%S'); s=pd.read_pickle('sig.pkl'); e=pd.read_pickle('ev.pkl')
q=e[(e.acct=='conductor_sl')&e.why.str.contains('side lock')]; q=q.assign(w=q.why.str.extract(r'today (.*)')[0],tm=q.t.map(f)); g=q.groupby('day').first(); print(g[['tm','book','w']].to_string())
x=B[(B.day=='2026-12-22')&B.book.str.contains('c20_')&(B.rr=='CE')&(B.t_in<q[q.day=='2026-12-22'].t.min())]; print(x.assign(a=x.t_in.map(f),z=x.t_out.map(f))[['book','a','z','strike','cost','trade']].to_string())
z=A[A.book.isin(['conductor_candidate','conductor_m'])&(A.day=='2026-11-17')].sort_values(['book','t_in']); print(z.assign(tm=z.t_in.map(f))[['book','tm','src','rr','strike','cost']].to_string())
C=pd.read_csv('ruleeffect.csv'); print(C[['only_because_refused','lost']].sum())
