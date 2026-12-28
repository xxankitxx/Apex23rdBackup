import json,sys,importlib.metadata as m,hashlib
import numpy as np,pandas as pd
o={d.metadata["Name"].lower().replace("_","-"):d.version for d in m.distributions()}
rng=np.random.default_rng(77); x=pd.Series(24000+np.cumsum(rng.normal(0,3,3000)))
q={"polyfit1":[np.polyfit(np.arange(30.),x[i:i+30],1).tolist() for i in range(0,2900,10)],
"roll60corr_shift":x.diff().rolling(60,min_periods=60).corr(x.diff().shift(1)).dropna().tolist(),
"ewm":x.ewm(span=20,adjust=False).mean().tolist(),"std":x.rolling(20).std().dropna().tolist()}
json.dump([o,q],open(sys.argv[1],"w"))
