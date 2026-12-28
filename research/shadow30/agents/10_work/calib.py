from sim import *
M=pd.read_pickle(W+'M.pkl'); R=[]
for r in M[M.book.isin([S4,S5,NV,FO,'random_entry'])].sort_values('day').itertuples():
    D=day(r.day); i=int(r.t_in-D['t_open']); tv=int(r.t_out-D['t_open'])-1 if 'VOID' in r.reason else None
    if not 0<=i<22000: continue
    p=play(r.day,f"NIFTY|OPT|x|{r.strike}|{r.rr}",r.d,i,'12/12',tv,None,r.fut_in)
    if p: R.append((r.Index,r.book,r.per,r.reason[:8],r.cost,p[0],p[1]-(r.t_out-D['t_open']),p[2]))
R=pd.DataFrame(R,columns='ix book per reason cost sim dt why'.split()); R.to_pickle(W+'calib.pkl')
R['err']=R.sim-R.cost
print(R.groupby(['book','per']).agg(n=('err','size'),cost=('cost','mean'),sim=('sim','mean'),err=('err','mean'),med=('err','median'),sd=('err','std'),dtm=('dt','median')))
print(R.groupby('reason').agg(n=('err','size'),err=('err','mean'),abs=('err',lambda x:x.abs().median()),same=('dt',lambda x:(x.abs()<6).mean())))
print(R[R.book==S4].round(2).to_string())
