from sim import *
T=B.trades(); y=T[T.book=='c20_9y']
for ex in(True,False):
    z=y[((y.dte==0)==ex)&(y.net<=0)]; print(ex,'5-10',z[(z.peak_bid>=5)&(z.peak_bid<10)].net.agg(['size','sum']).round(1).tolist(),'10+',z[z.peak_bid>=10].net.agg(['size','sum']).round(1).tolist())
