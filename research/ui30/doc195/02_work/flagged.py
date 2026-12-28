import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
W='research/ui30/doc195/02_work/'; H=10
S=pd.read_pickle(W+'acct.pkl'); wi=np.load(W+'windows.npz')['win_in'][S.index]
last=np.round(wi[:,:,0].astype(float),2); bid=np.round(wi[:,:,1].astype(float),2); ask=np.round(wi[:,:,2].astype(float),2)
e=S.entry.values.astype(float); S['tf']=S.true_fill.astype(str)=='True'
g=lambda s:100*(last[:,H+s]/e-1)
S['l_m1']=g(-1); S['l_0']=g(0); S['frac']=S.t_in%1
S['same_any3']=[(np.abs(last[k,H-3:H+4]-e[k])<.005).any() for k in range(len(S))]
S['same_m1']=np.abs(last[:,H-1]-e)<.005; S['same_0']=np.abs(last[:,H]-e)<.005
S['near_rep']=np.where(np.abs(S.l_m1)<np.abs(S.l_0),S.l_m1,S.l_0)
old=S.trade_age_in.astype(float)>3600
def cause(r,o):
    if o: return 'old price'
    if r.tf and abs(r.near_rep)<=1: return 'basis (order-book price)'
    if abs(r.l_m1)<=.5 or r.same_any3: return 'bucket (price moved inside the second)'
    if abs(r.near_rep)<=1: return 'bucket, near only'
    return 'not explained'
S['cause']=[cause(r,o) for r,o in zip(S.itertuples(),old)]
F=S[S.f_price]
print('36 price flags by cause:'); print(F.cause.value_counts().to_string()); print('by month'); print(pd.crosstab(F.day.str[:7],F.cause).to_string())
pd.set_option('display.width',250)
print(F[['day','time_in','key','frac','entry','near','l_m1','l_0','same_m1','same_0','same_any3','trade_age_in','cause','outcome_rs']].round(3).to_string())
print('\nold prices (last trade more than an hour old) among all 334:',int(old.sum())); print(S[old][['day','time_in','entry','near','trade_age_in']])
print('true fills:',int(S.tf.sum())); x=S[S.tf]; print(x[['day','time_in','key','entry','entry_bid','entry_ask','fill_entry','near','l_m1','l_0','frac']].round(3).to_string())
S.to_pickle(W+'acct2.pkl')
