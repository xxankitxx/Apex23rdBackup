import pandas as pd,numpy as np
pd.set_option('display.width',260,'display.max_rows',400,'display.max_colwidth',70)
o=pd.read_pickle('spot.pkl')
n=o[o.cls=='sold with no rule on tape']; print(n.groupby(['typ','reason']).size().to_string())
l=o[o.cls=='LATE/MISSED'].sort_values('late'); d=l.drop_duplicates(['day','key','tin','kind','held'])
print(len(l),len(d)); print(d[['day','time','book','key','typ','entry','out','reason','held','s','kind','late','bestrec','besttape','maxage','ret','trig']].round(2).sort_values(['day','time']).to_string())
