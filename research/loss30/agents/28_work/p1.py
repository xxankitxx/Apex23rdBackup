from lib import *
import pickle,sqlite3,json
R,C,ds=pickle.load(open('D:/ApexOptions/research/shadow30/agents/02_work/h_2025-11.pkl','rb')); print(list(R)[:20]); print(R['right'][:2]); print(R[('I7','mid')][:2]); print(list(C)[:3] if hasattr(C,'__iter__') else C)
X=load(); r=X[X.book=='random_entry']; print(r.z.describe(),(r.z>1.5).sum(),r[['zt','zf']].notna().sum(),r.minute.describe())
con=sqlite3.connect("file:D:/ClaudeCodeImproved/mythos/data/history/history.db?mode=ro&immutable=1",uri=True); print(con.execute("select sql from sqlite_master").fetchall()); 
import time; t=time.time(); print(len(con.execute("select ts,strike,right,o,h,l,c from bars where kind='opt' and expiry=(select expiry from expiries where day='2026-03-10') and interval='1minute' and ts between '2026-03-10 09:15' and '2026-03-10 15:30'").fetchall()),time.time()-t)
