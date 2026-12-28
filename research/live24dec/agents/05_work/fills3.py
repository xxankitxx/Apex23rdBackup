"""fill waits by day (all books), from the saved books"""
import json,sys
q=lambda a,p: sorted(a)[int(p*(len(a)-1))]
for day in sys.argv[1:]:
    d=json.load(open(f'D:/ApexOptions/data/paper/{day}.json',encoding='utf8')); E=[];X=[];S=0;ah=[]
    for b in d.values():
        if not isinstance(b,dict): continue
        for t in b.get('trades') or []:
            if t.get('fill_delay_s') is not None: E.append(t['fill_delay_s'])
            if t.get('trade_age_in') is not None: ah.append(t['trade_age_in'])
            if t.get('exit_fill_delay_s') is not None: X.append(t['exit_fill_delay_s'])
            S+=bool(t.get('stale_exit'))
    print(day,'entries',len(E),'wait p10/50/90 %.2f %.2f %.2f over1s %.0f%% over2s %.0f%%'%(q(E,.1),q(E,.5),q(E,.9),100*sum(e>1 for e in E)/len(E),100*sum(e>2 for e in E)/len(E)),'| print age at entry min %.2f p50 %.2f'%(min(ah),q(ah,.5)),'| exits',len(X),'p50 %.2f p90 %.2f'%(q(X,.5),q(X,.9)),'stale',S)
