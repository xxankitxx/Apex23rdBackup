import pandas as pd,numpy as np
o=pd.concat([pd.read_csv('jit0.csv'),pd.read_csv('jit4.csv')]); D=o.sort_values('i').groupby(['idea','run','day']).cost.apply(lambda v:100*((1+v/100).prod()-1)).groupby(['idea','run']).mean().unstack('idea').round(1)
print('mean expiry-day result, 8 random re-looks'); print(D.to_string()); print(D.describe().round(1).to_string()); print('per trade'); print(o.groupby(['idea','run']).cost.mean().unstack('idea').round(2).to_string()); print(o.groupby('idea').size()/8)
for c in ('high','high4','lag'): d=D[c]-D.base; print(c,'minus base, same looks',d.mean().round(2),'sd',d.std().round(2),'better in',(d>0).sum(),'of 8')
