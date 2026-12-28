import sys; sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B, numpy as np
for d,em in(('2026-12-24',195),('2026-11-23',219)):
    s=B.day(d).spot[900:]
    for i in range(3659,5400,120): print(d,f"{9+(900+i)//3600}:{(900+i)%3600//60:02d}",round(float(s[i]),1),'move60 %+.0f line %.0f'%(s[i]-s[i-3600],.7*em),end=' | ')
    print()
