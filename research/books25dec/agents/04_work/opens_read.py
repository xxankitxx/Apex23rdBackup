import pickle,sys,json; sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B,re,numpy as np
R=pickle.load(open('opens.pkl','rb')); T=B.trades(); print(len(R),'days')
t=lambda x:(x['t_in'],x['side'],int(x['K']),round(x['ret'],1)) if isinstance(x,dict) else x
for d in sorted(R):
    r=R[d]; print('\n',d,'EXPIRY' if r['dte0'] else '','first true row',r['first'],'index',round(r['spot0'],1),'forward',round(r['F'],1),'gap',round(r['F']-r['spot0'],1),'first-min median',round(r['F60'],1),'clean 15m range %.0f-%.0f'%(r['lo15'],r['hi15']))
    w=T[(T.day==d)]
    o=w[w.book=='orbfade']; 
    if len(o): print('   live orbfade:',o.why.iloc[0][8:], '-> live range shows the index:',str(round(r['spot0'])) in o.why.iloc[0])
    if r['dte0']: continue
    for b in('noise_brk','orbfade','rev_fbreak','sq_expand','ch_break','c20_9y'):
        a,c=r['LIVE',b],r['CLEAN',b]
        if b in('noise_brk','ch_break','c20_9y') and isinstance(a,list): a,c=[t(x) for x in a],[t(x) for x in c]
        if b=='sq_expand': a,c=a[0][:6],c[0][:6]
        if a!=c: print('   DIFF',b,'LIVE',[x for x in a if x not in c] if isinstance(a,list) else a,'CLEAN',[x for x in c if x not in a] if isinstance(c,list) else c)
    if ('LIVE+RE','noise_brk') in r: print('   RESTART noise: live',[t(x) for x in r['LIVE+RE','noise_brk']],'| no restart, clean',[t(x) for x in r['CLEAN','noise_brk']])
    if isinstance(r['LIVE','noise_brk'],list) and d>='2026-12-02': print('   noise live-sim',[t(x) for x in r['LIVE','noise_brk']])
    g=w[(w.book=='ch_break')&(w.t_in<w.t_in.min()+1e9)]
    for q in g.itertuples():
        i=int(q.t_in-(B.Day(d).base+900))
        if i<=1035 and True: m=re.search(r'rent ([\d.]+)',q.why); print('   ch_break early buy row',i,q.rr,q.why[8:],'ret',round(q.ret,1),'60s variance LIVE/CLEAN full 15m',round(r['LIVE','dy60'],1),round(r['CLEAN','dy60'],1))
