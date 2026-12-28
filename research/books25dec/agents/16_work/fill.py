import pickle,pandas as pd,re
T=pd.DataFrame(pickle.load(open('tr.pkl','rb')))
f=T[T.book.str.contains('fill|t28_all')&(T.day>='2026-10-29')]
print(f.groupby(['book','ep_type',f.fill.fillna(False)]).size())
x=f[(f.fill==True)&(f.ep_type!='SPOT-RETEST-FILL')]
pd.set_option('display.width',250); pd.set_option('display.max_colwidth',90)
x=x.assign(time=pd.to_datetime(x.t_in+19800,unit='s').dt.strftime('%H:%M:%S'),hold=(x.t_out-x.t_in)/60)
print(x[['day','time','book','ep_type','rr','strike','entry','exit','ret_pct','hold','reason']].to_string())
