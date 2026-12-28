import sys,io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from luck2 import *
L=lab; L['s']=E.mean(1)/(E.std(1,ddof=1)/30**.5); print(L[(L.book=='n01_absorb')][K+['p','gain','drop_gain','excess','s','new_day']].round(2).to_string()); print(L[L.ag=='13'][L.book=='s03_recruit'][K+['gain','drop_gain','excess','s']].round(2).to_string())
