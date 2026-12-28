import sys,pickle; sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B,numpy as np
for d,k,i in(('2026-12-15','NIFTY|OPT|2026-12-15|25950|PE',20437),('2026-11-03','NIFTY|OPT|2026-11-03|23550|CE',2916),('2026-11-26','NIFTY|OPT|2026-12-01|25900|CE',8024)):
    D=B.day(d); q=D.ix[k]; m=(D.bid[q]+D.ask[q])/2; print(d,k,'mid',[float(round(x,1)) for x in m[i-12:i+4]],'hi300',np.nanmax(m[i-300:i-1]),'at',i-300+int(np.nanargmax(m[i-300:i-1])),'spot',[float(round(x,1)) for x in D.spot[i-12:i+3]])
for t in pickle.load(open('tr.pkl','rb')):
    if t['book'] in('t28_nohigh','t28_gap') and (t['day'],int((t['trigger_t'] or 0)-B.day(t['day']).base)) in (('2026-12-15',20437),('2026-11-03',2916)): print(t['book'],t['why'],t['trigger_ltp'],t['entry'],t['entry_bid'],t['entry_ask'],t['fill_delay_s'],t['strike'])
