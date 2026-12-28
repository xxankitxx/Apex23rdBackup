import warnings,joblib,sys,json,numpy as np
warnings.simplefilter("always"); sys.path.insert(0,"D:/ApexOptions")
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter("always")
    o=joblib.load("D:/ApexOptions/data/forecast_lab/brain.joblib")
print(sys.version.split()[0],type(o),list(o)[:12] if isinstance(o,dict) else "", {str(x.category.__name__)+": "+str(x.message)[:150] for x in w})
