import sys, time; sys.path.insert(0, "D:/ApexOptions"); sys.path.insert(0, "D:/ApexOptions/tests")
import numpy as np
from apex.forecast_lab import core as C
import importlib.util
spec=importlib.util.spec_from_file_location("tfl","D:/ApexOptions/tests/test_forecast_lab.py"); T=importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
rows=T.tape(1300)
for n in (100,):
    lab=C.Lab(n_paths=n); t=time.time(); T.run(lab,rows); a=time.time()-t; t=time.time(); p=lab.panel(); print(n, round(a,2),'s for 1300 steps; panel', round(time.time()-t,3), sorted(p))
print({k:(p[k] if not isinstance(p[k],(dict,list)) else type(p[k]).__name__+str(len(p[k]))) for k in p})
print(p['path'][3])
