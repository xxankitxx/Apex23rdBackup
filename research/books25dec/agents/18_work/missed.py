# Q3: every trade of a pool book the account did not take, and why
import pickle,collections as C,sys,os,tempfile
os.environ['APEX_PORT']='9880'; sys.path.insert(0,'D:/ApexOptions'); sys.dont_write_bytecode=True
from apex import config
from apex.engine import conductor as K
X=pickle.load(open('ex.pkl','rb')); tmp=tempfile.mkdtemp()
R=[]; bad=C.Counter()
for d,D in X.items():
    B=D['books']; order=list(B)
    for n,b in B.items():
        if not n.startswith(('conductor','trial_')): continue
        try:
            c=K.live_conductor(d,order,log_dir=tmp) if n=='conductor' else K.comparison_conductor(d,order,n,config.VARIANTS[n])
        except Exception as e: bad[n,type(e).__name__+str(e)[:80]]+=1; continue
        ev=C.defaultdict(list)
        for e in D['ev'].get(n,[]): ev[e.get('book'),round(e.get('t') or 0,3)].append(e)
        taken={(t.get('src'),round(t['t_in'],3)) for t in b['trades']}
        srcs={t.get('src') for t in b['trades']}; mem=[m['book'] for m in c.members]
        if srcs-set(mem): bad['members lack src',d,n,str(srcs-set(mem))]+=1
        for m in mem:
            for t in B.get(m,{}).get('trades',[]):
                if (m,round(t['t_in'],3)) in taken: continue
                tr=t.get('trigger_t',t['t_in']); E=[e for e in ev[m,round(tr,3)] if e['event'] in('occupied','pending','lost_priority','rule_block','release','unaffordable','takeover_skipped','takeover_wait','handover','owner')]
                hold=[a for a in b['trades'] if a['t_in']<=tr<=a['t_out']]
                why=E[-1]['event'] if E else 'SILENT'
                R.append(dict(day=d,acct=n,book=m,tr=tr,t=t,why=why,txt=(E[-1].get('why') or E[-1].get('by') or E[-1].get('to') or '') if E else '',hold=[(a['src'],round(tr-a['t_in'],1),round(a['t_out']-tr,1),a['ret_pct']) for a in hold]))
pickle.dump(R,open('missed.pkl','wb')); print(bad)
L=[r for r in R if r['acct']=='conductor']
print('live missed',len(L),C.Counter(r['why'] for r in L)); print('shadow missed',C.Counter(r['why'] for r in R if r['acct']!='conductor'))
print('SILENT live'); [print(r['day'],r['book'],r['t']['time_in'],r['t']['key'][-8:],r['t']['ret_pct'],r['hold'],r['t']['why'][:60]) for r in L if r['why']=='SILENT']
print('SILENT shadows'); S=[r for r in R if r['acct']!='conductor' and r['why']=='SILENT']; print(C.Counter((r['acct'],r['day']) for r in S).most_common(30)); print(C.Counter(bool(r['hold']) for r in S))
