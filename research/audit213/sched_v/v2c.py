import sys,json,warnings,numpy as np; warnings.simplefilter("ignore"); sys.path.insert(0,"D:/ApexOptions")
from apex.forecast_lab.brain import Brain,FEATS
b=Brain("D:/ApexOptions/data/forecast_lab/brain.joblib"); r=np.random.default_rng(1)
X=[b.med+b.sd*r.normal(size=len(FEATS)) for _ in range(200)]
json.dump([[a.tolist() for a in b.drift(x)] for x in X],open(sys.argv[1],"w")); print(b.ok,b.why)
