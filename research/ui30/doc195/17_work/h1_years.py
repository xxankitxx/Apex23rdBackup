"""Limit of use: does the same curve hold on NIFTY in other years? One-minute bars, 5, 10 and 20 minutes, every session to 16 Oct 2026. Nothing is fitted here."""
from f0 import *
import sqlite3,sys,csv; sys.dont_write_bytecode=True; sys.path.insert(0,"."); import chance_reached as C
ST,RE=np.array(C.STEPS,float),np.array(C.REACHED,float)/C.LOOKS; PR=np.arange(5,100,10); RC=np.interp(-PR/100,-RE,ST); NB=375
con=sqlite3.connect("file:D:/ClaudeCodeImproved/mythos/data/history/history.db?mode=ro&immutable=1",uri=True); A={}
for ts,o,h,l,c in con.execute("select ts,o,h,l,c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute'"):
    m=int(ts[11:13])*60+int(ts[14:16])-555
    if 0<=m<NB: A.setdefault(ts[:10],np.full((NB,4),np.nan))[m]=(o,h,l,c)
days=[d for d in sorted(A) if d<"2026-10-17" and np.isfinite(A[d][:360,3]).sum()>=300 and d!="2025-10-21"]; print("sessions",len(days),days[0],days[-1])
np.savez_compressed("spot_years.npz",days=np.array(days),a=np.stack([A[d] for d in days]).astype(np.float32))
