"""Agent 25: two sentences of the document patch not yet checked: the 29 October purchase of t28_gap, and when the 9 November ledger was last saved."""
import hdr, sys, datetime as dt, pandas as pd
sys.stdout.reconfigure(encoding='utf-8'); C=pd.read_pickle('cols.pkl.gz'); C['session']=C.session.astype(str); C['key']=C.key.astype(str); C['book']=C.book.astype(str); C['end']=C.t_out.where(C.t_out.notna(),C.t_in+C.hold_s)
h=lambda t: dt.datetime.fromtimestamp(t,dt.timezone(dt.timedelta(hours=5,minutes=30))).strftime('%H:%M:%S')
for r in C[(C.session=='2026-10-29')&(C.book=='t28_gap')].sort_values('t_in').itertuples(): print('29 Oct t28_gap',r.key[-8:],'bought',h(r.t_in),'sold',h(r.end),'units',int(r.qty),r.entry,r.exit)
X=C[C.session=='2026-11-09']; print('9 Nov: trades',len(X),'last sale in the ledger',h(X.end.max()),'last purchase',h(X.t_in.max()))
